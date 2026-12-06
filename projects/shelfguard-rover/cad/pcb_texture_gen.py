"""Pure-Python KiCad-grade PCB texture generator (albedo + copper bump + roughness PNGs)."""

from pathlib import Path
import struct
import zlib


def write_png(path: Path, width: int, height: int, rgb_bytes: bytearray):
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride : (y + 1) * stride])

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    path.write_bytes(png)


class Canvas:
    def __init__(self, w: int, h: int, bg: tuple[int, int, int]):
        self.w = w
        self.h = h
        self.buf = bytearray(bg * (w * h))

    def set_px(self, x: int, y: int, col: tuple[int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = col[0]
            self.buf[i + 1] = col[1]
            self.buf[i + 2] = col[2]

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int]):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set_px(x, y, col)

    def circle(self, cx: int, cy: int, r: int, col: tuple[int, int, int]):
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.set_px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, thick: int, col: tuple[int, int, int]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = max(1, thick // 2)
        for s in range(steps + 1):
            t = s / steps
            x = int(x0 + (x1 - x0) * t)
            y = int(y0 + (y1 - y0) * t)
            self.circle(x, y, r, col)


def generate_pcb_maps(out_dir: Path, prefix: str, mask_rgb: tuple[int, int, int], trace_rgb: tuple[int, int, int]):
    W, H = 512, 384
    albedo = Canvas(W, H, mask_rgb)
    bump = Canvas(W, H, (90, 90, 90))

    gold = (224, 182, 64)
    silk = (238, 240, 242)
    hole = (24, 26, 28)

    # White silkscreen border & IC outline
    for t in (10, H - 12):
        albedo.rect(10, t, W - 10, t + 3, silk)
    for t in (10, W - 13):
        albedo.rect(t, 10, t + 3, H - 10, silk)
    albedo.rect(190, 125, 322, 128, silk)
    albedo.rect(190, 256, 322, 259, silk)
    albedo.rect(190, 125, 193, 259, silk)
    albedo.rect(319, 125, 322, 259, silk)

    # Copper traces radiating from central QFP MCU to edge connectors
    for i in range(10):
        y_ic = 142 + i * 11
        y_edge = 52 + i * 28
        # Left bus
        albedo.line(200, y_ic, 120, y_ic, 4, trace_rgb)
        albedo.line(120, y_ic, 65, y_edge, 4, trace_rgb)
        bump.line(200, y_ic, 120, y_ic, 4, (200, 200, 200))
        bump.line(120, y_ic, 65, y_edge, 4, (200, 200, 200))
        # Right bus
        albedo.line(312, y_ic, 392, y_ic, 4, trace_rgb)
        albedo.line(392, y_ic, 447, y_edge, 4, trace_rgb)
        bump.line(312, y_ic, 392, y_ic, 4, (200, 200, 200))
        bump.line(392, y_ic, 447, y_edge, 4, (200, 200, 200))

    # Top & bottom differential pairs
    for i in range(8):
        x_ic = 212 + i * 12
        albedo.line(x_ic, 132, x_ic, 42, 3, trace_rgb)
        albedo.line(x_ic, 252, x_ic, 342, 3, trace_rgb)
        bump.line(x_ic, 132, x_ic, 42, 3, (200, 200, 200))
        bump.line(x_ic, 252, x_ic, 342, 3, (200, 200, 200))

    # Gold ENIG pads & vias
    for i in range(10):
        y_edge = 52 + i * 28
        for px in (46, 65, 447, 466):
            albedo.circle(px, y_edge, 6, gold)
            albedo.circle(px, y_edge, 2, hole)
            bump.circle(px, y_edge, 6, (235, 235, 235))

    for vx, vy in [(140, 90), (140, 290), (372, 90), (372, 290), (165, 192), (347, 192)]:
        albedo.circle(vx, vy, 5, gold)
        albedo.circle(vx, vy, 2, hole)
        bump.circle(vx, vy, 5, (235, 235, 235))

    # 4 Corner M3 mounting pads
    for mx, my in [(24, 24), (W - 24, 24), (24, H - 24), (W - 24, H - 24)]:
        albedo.circle(mx, my, 12, gold)
        albedo.circle(mx, my, 6, hole)

    write_png(out_dir / f"{prefix}_albedo.png", W, H, albedo.buf)
    write_png(out_dir / f"{prefix}_bump.png", W, H, bump.buf)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent
    generate_pcb_maps(out, "pcb_flight", (10, 82, 42), (28, 136, 72))
    generate_pcb_maps(out, "pcb_pdb", (128, 16, 18), (188, 42, 36))
    print("Generated KiCad-style PCB maps in", out)
