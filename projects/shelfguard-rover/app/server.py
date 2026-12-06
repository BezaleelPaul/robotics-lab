"""ShelfGuard Rover live telemetry HTTP server (zero external dependencies)."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "simulation"))

from rover_sim import RoverSimulator  # noqa: E402

SIM = RoverSimulator()
STATIC_HTML = Path(__file__).resolve().parent / "static" / "index.html"
GLB_MODEL = ROOT / "cad" / "shelfguard_rover.glb"


class TelemetryHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/telemetry":
            SIM.step(0.05)
            payload = json.dumps(SIM.to_dict()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        if self.path == "/model.glb" and GLB_MODEL.exists():
            data = GLB_MODEL.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "model/gltf-binary")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if self.path in ("/", "/index.html"):
            html = STATIC_HTML.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *args):
        return


def main():
    server = HTTPServer(("127.0.0.1", 8080), TelemetryHandler)
    print("ShelfGuard Telemetry Dashboard running at http://127.0.0.1:8080")
    server.serve_forever()


if __name__ == "__main__":
    main()
