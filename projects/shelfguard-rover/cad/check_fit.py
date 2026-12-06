"""Pre-CAD Component Envelope, Clearance & Fit Checker for ShelfGuard Rover v2."""

from dataclasses import dataclass
import sys


@dataclass
class ComponentBox:
    name: str
    cx: float
    cy: float
    cz: float
    lx: float
    ly: float
    lz: float

    def bounds(self):
        return (
            (self.cx - self.lx / 2, self.cx + self.lx / 2),
            (self.cy - self.ly / 2, self.cy + self.ly / 2),
            (self.cz - self.lz / 2, self.cz + self.lz / 2),
        )


def gap_1d(a: tuple[float, float], b: tuple[float, float]) -> float:
    if a[1] < b[0]:
        return b[0] - a[1]
    if b[1] < a[0]:
        return a[0] - b[1]
    return -min(a[1] - b[0], b[1] - a[0])


def check_fit() -> int:
    # Real-world component envelopes (mm) + FDM tolerance margin
    # Plate top surface at z=28.0 mm (plate z=24..28), inner bay X:[-72..+72], Y:[-52..+52]
    components = [
        ComponentBox("Battery_2S_18650", -12.0, 0.0, 37.5, 38.0, 66.0, 19.0),
        ComponentBox("ESP32_Flight_PCB", 34.0, 0.0, 37.0, 44.0, 34.0, 6.0),
        ComponentBox("TB6612_Driver", 48.0, 32.0, 33.0, 20.0, 20.0, 4.0),
        ComponentBox("HCSR04_Bumper", 75.0, 0.0, 37.0, 10.0, 48.0, 20.0),
        ComponentBox("Motor_N20_L", -18.0, 46.0, 27.0, 26.0, 12.0, 10.0),
        ComponentBox("Motor_N20_R", -18.0, -46.0, 27.0, 26.0, 12.0, 10.0),
    ]

    errors = []
    for i in range(len(components)):
        a = components[i]
        ax, ay, az = a.bounds()
        # Check chassis footprint containment (except front bumper at x<=80)
        if ax[0] < -76.0 or ax[1] > 80.0 or ay[0] < -56.0 or ay[1] > 56.0:
            errors.append(f"{a.name} exceeds chassis envelope: X={ax}, Y={ay}")

        for j in range(i + 1, len(components)):
            b = components[j]
            bx, by, bz = b.bounds()
            gx, gy, gz = gap_1d(ax, bx), gap_1d(ay, by), gap_1d(az, bz)
            # Overlap occurs only if all 3 axes overlap (gap < 0 on all 3)
            if gx < 1.5 and gy < 1.5 and gz < 1.5:
                errors.append(
                    f"CLEARANCE < 1.5mm between {a.name} and {b.name}: gaps=(x={gx:.1f}, y={gy:.1f}, z={gz:.1f})"
                )

    print(f"Checked {len(components)} components:")
    for c in components:
        print(f"  - {c.name:20s}: {c.lx}x{c.ly}x{c.lz} mm @ ({c.cx}, {c.cy}, {c.cz})")

    if errors:
        print("FIT ERRORS:")
        for e in errors:
            print("  !", e)
        return 1

    print("FIT CHECK PASSED: Zero collisions, all clearances >= 1.5 mm.")
    return 0


if __name__ == "__main__":
    sys.exit(check_fit())
