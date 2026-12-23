"""The page of live quality: what nightly.py prints, as a chart on localhost:8720."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8720
HERE = Path(__file__).parent
FILES = {"": (HERE / "index.html", "text/html"),
         "chart.js": (HERE / "chart.js", "text/javascript"),
         "board.css": (HERE.parent / "board" / "board.css", "text/css")}


class Page(BaseHTTPRequestHandler):
    """Three small files, and the nights of one kind as JSON."""

    find = None  # nightly.py puts its function here

    def do_GET(self):
        path = self.path.partition("?")[0].strip("/")
        if path in ("slide", "step", "model"):
            return self.reply(200, "application/json", json.dumps(Page.find(path)))
        if path in FILES:
            file, kind = FILES[path]
            return self.reply(200, kind, file.read_text(encoding="utf-8"))
        self.reply(404, "text/plain", "not here")

    def reply(self, status, kind, text):
        self.send_response(status)
        self.send_header("content-type", f"{kind}; charset=utf-8")
        self.end_headers()
        self.wfile.write(text.encode("utf-8"))

    def log_message(self, *_):
        """The terminal stays quiet."""


def serve(find):
    Page.find = staticmethod(find)
    print(f"Live quality: http://localhost:{PORT}/?show=slide  (Ctrl+C ends it)")
    ThreadingHTTPServer(("localhost", PORT), Page).serve_forever()
