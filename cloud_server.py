"""
Minimal mock cloud storage server (standard library only).
Run:  python cloud_server.py
Stores files in memory and exposes a simple REST API:
  GET    /files            -> list file names (JSON)
  GET    /files/<name>     -> download file
  PUT    /files/<name>     -> upload file (raw body)
  DELETE /files/<name>     -> delete file
Requests must include the header:  Authorization: Bearer demo-token
"""
import argparse
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

API_TOKEN = "demo-token"
STORAGE = {}  # name -> bytes
WEB_ROOT = Path(__file__).resolve().parent / "web"
WEB_ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/files.css": ("files.css", "text/css; charset=utf-8"),
    "/files.js": ("files.js", "text/javascript; charset=utf-8"),
}


class CloudHandler(BaseHTTPRequestHandler):
    def _authorized(self):
        if self.headers.get("Authorization") != f"Bearer {API_TOKEN}":
            self._send(401, {"error": "unauthorized"})
            return False
        return True

    def _send(self, status, payload=None, raw=None, content_type="application/json"):
        body = raw if raw is not None else json.dumps(payload or {}).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _name(self):
        parts = self.path.strip("/").split("/", 1)
        return unquote(parts[1]) if len(parts) == 2 and parts[0] == "files" else None

    def do_GET(self):
        asset = WEB_ASSETS.get(self.path)
        if asset:
            filename, content_type = asset
            return self._send(200, raw=(WEB_ROOT / filename).read_bytes(),
                              content_type=content_type)
        if not self._authorized():
            return
        if self.path.rstrip("/") == "/files":
            files = [{"name": n, "size": len(d)} for n, d in STORAGE.items()]
            return self._send(200, {"files": files})
        name = self._name()
        if name in STORAGE:
            return self._send(200, raw=STORAGE[name], content_type="application/octet-stream")
        self._send(404, {"error": "not found"})

    def do_PUT(self):
        if not self._authorized():
            return
        name = self._name()
        if not name:
            return self._send(400, {"error": "missing file name"})
        length = int(self.headers.get("Content-Length", 0))
        STORAGE[name] = self.rfile.read(length)
        self._send(201, {"uploaded": name, "size": length})

    def do_DELETE(self):
        if not self._authorized():
            return
        name = self._name()
        if STORAGE.pop(name, None) is None:
            return self._send(404, {"error": "not found"})
        self._send(200, {"deleted": name})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the local file storage server.")
    parser.add_argument("--open-browser", action="store_true", help="Open the file manager.")
    args = parser.parse_args()

    url = "http://localhost:8000/"
    with ThreadingHTTPServer(("localhost", 8000), CloudHandler) as server:
        print(f"Local File Storage is ready at {url}", flush=True)
        if args.open_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass