"""XYN Living Academy HTTP Application Server.

Provides RESTful endpoints for 2.5D visual campus, Observatory event stream,
social chat, and read-only Mission Room operational telemetry.
"""
from __future__ import annotations

import http.server
import json
import logging
import mimetypes
import socketserver
import threading
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import parse_qs, urlparse

try:
    from .bridge import AcademyBridge
except (ImportError, ValueError):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from apps.academy.bridge import AcademyBridge

logger = logging.getLogger("xyn.academy.server")
STATIC_DIR = Path(__file__).parent / "static"


class AcademyHTTPHandler(http.server.BaseHTTPRequestHandler):
    """HTTP Request Handler for Living Academy and Mission Room."""

    bridge: AcademyBridge

    def _send_json(self, status_code: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        # 1. API: World State
        if path == "/api/world/state":
            self._send_json(200, self.bridge.get_world_state())
            return

        # 1b. API: World Simulation Step
        if path == "/api/world/step":
            self._send_json(200, self.bridge.step_world())
            return

        # 2. API: World Events
        if path == "/api/world/events":
            since = int(qs.get("since", ["0"])[0])
            limit = int(qs.get("limit", ["100"])[0])
            self._send_json(200, {"events": self.bridge.get_world_events(since_version=since, limit=limit)})
            return

        # 3. API: Characters Catalog
        if path == "/api/characters":
            self._send_json(200, {"characters": self.bridge.get_characters_catalog()})
            return

        # 4. API: Social Relationships
        if path == "/api/social/relationships":
            self._send_json(200, {"relationships": self.bridge.rel_graph.to_dict()})
            return

        # 5. API: Mission Room Tasks (Wave 6 - Read-Only)
        if path == "/api/mission/tasks":
            self._send_json(200, {
                "tasks": self.bridge.get_mission_tasks(),
                "read_only": True,
                "dispatch_privilege": "DISALLOWED",
            })
            return

        # 6. API: Mission Room Reports (Wave 6 - Read-Only)
        if path == "/api/mission/reports":
            self._send_json(200, {
                "reports": self.bridge.get_mission_reports(),
                "read_only": True,
            })
            return

        # 7. Static Files
        if path == "/" or path == "/index.html":
            file_path = STATIC_DIR / "index.html"
        else:
            rel = path.lstrip("/")
            file_path = STATIC_DIR / rel

        # Security check: prevent directory traversal
        try:
            file_path = file_path.resolve()
            if not str(file_path).startswith(str(STATIC_DIR.resolve())):
                self.send_error(403, "Access Denied")
                return
        except Exception:
            self.send_error(404, "File Not Found")
            return

        if not file_path.exists() or not file_path.is_file():
            self.send_error(404, "File Not Found")
            return

        mime_type, _ = mimetypes.guess_type(str(file_path))
        mime_type = mime_type or "application/octet-stream"
        content = file_path.read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", mime_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        # Wave 6: Strict Prohibition of Task Mutation / Dispatch from Web App
        if path.startswith("/api/mission/"):
            self._send_json(405, {
                "error": "Method Not Allowed",
                "message": "Mission Room is strictly read-only. Task write/dispatch actions are forbidden from Academy web plane.",
            })
            return

        # Simulation Step Plane
        if path == "/api/world/step":
            res = self.bridge.step_world()
            self._send_json(200, res)
            return

        # Social Chat Plane
        if path == "/api/social/chat":
            content_len = int(self.headers.get("Content-Length", 0))
            if content_len == 0:
                self._send_json(400, {"error": "Empty body"})
                return

            try:
                body = json.loads(self.rfile.read(content_len).decode("utf-8"))
            except Exception:
                self._send_json(400, {"error": "Invalid JSON"})
                return

            speaker = body.get("speaker", "owner")
            listener = body.get("listener", "01_xyn_ritsuka-orchestrator")
            room = body.get("room", "shared_lounge")
            message = body.get("message", "")

            if not message:
                self._send_json(400, {"error": "Message text required"})
                return

            res = self.bridge.send_social_message(
                speaker=speaker,
                listener=listener,
                room=room,
                message=message,
            )

            if res["status"] != "SUCCESS":
                self._send_json(403, {
                    "status": "BLOCKED",
                    "reason": res.get("reason", "Privacy filter blocked outbound payload"),
                })
                return

            self._send_json(200, res)
            return

        self.send_error(404, "Not Found")

    def do_PUT(self) -> None:
        self._send_json(405, {"error": "PUT method not supported"})

    def do_DELETE(self) -> None:
        self._send_json(405, {"error": "DELETE method not supported"})

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress noisy HTTP stdout logging during tests
        return


class ThreadingAcademyServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    """Multi-threaded TCP server to handle parallel browser resource fetches."""
    allow_reuse_address = True
    daemon_threads = True


class AcademyServer:
    """Threaded HTTP Server for Academy UI."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8080, bridge: Optional[AcademyBridge] = None):
        self.host = host
        self.port = port
        self.bridge = bridge or AcademyBridge()
        self.httpd: Optional[socketserver.TCPServer] = None
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        handler_class = AcademyHTTPHandler
        handler_class.bridge = self.bridge

        # Bind to port with multi-threaded handler
        self.httpd = ThreadingAcademyServer((self.host, self.port), handler_class)
        self.port = self.httpd.server_address[1]

        self._thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
        if self.bridge:
            self.bridge.close()


class MockSocket:
    """In-memory mock socket for headless in-process testing."""
    def __init__(self, req_bytes: bytes):
        import io
        self.rfile = io.BytesIO(req_bytes)
        self.wfile = io.BytesIO()

    def makefile(self, mode: str, *args: Any, **kwargs: Any) -> Any:
        return self.rfile if "r" in mode else self.wfile

    def sendall(self, data: bytes) -> None:
        self.wfile.write(data)


def execute_in_process_request(
    bridge: AcademyBridge,
    method: str,
    path: str,
    body: bytes = b"",
    headers: Optional[Dict[str, str]] = None,
) -> tuple[int, Dict[str, str], bytes]:
    """Execute an HTTP request in-memory against AcademyHTTPHandler without network sockets."""
    AcademyHTTPHandler.bridge = bridge

    hdrs = dict(headers or {})
    if body and "Content-Length" not in hdrs:
        hdrs["Content-Length"] = str(len(body))
    if "Host" not in hdrs:
        hdrs["Host"] = "localhost"

    header_lines = "".join(f"{k}: {v}\r\n" for k, v in hdrs.items())
    req_bytes = f"{method} {path} HTTP/1.1\r\n{header_lines}\r\n".encode("utf-8") + body

    sock = MockSocket(req_bytes)

    class DummyServer:
        pass

    AcademyHTTPHandler(sock, ("127.0.0.1", 12345), DummyServer())
    raw_response = sock.wfile.getvalue()

    parts = raw_response.split(b"\r\n\r\n", 1)
    header_block = parts[0].decode("utf-8", errors="replace")
    resp_body = parts[1] if len(parts) > 1 else b""

    lines = header_block.split("\r\n")
    status_line = lines[0]
    status_code = int(status_line.split(" ")[1])

    resp_headers = {}
    for line in lines[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            resp_headers[k.strip().lower()] = v.strip()

    return status_code, resp_headers, resp_body


if __name__ == "__main__":
    import argparse
    import time

    parser = argparse.ArgumentParser(description="XYN Living Academy Local Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port (default: 8000)")
    args = parser.parse_args()

    server = AcademyServer(host=args.host, port=args.port)
    server.start()
    print(f"XYN Living Academy running at http://{server.host}:{server.port}/")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping Academy Server...")
        server.stop()


