"""One small program between our services and Claude: python gateway.py

It keeps the real key, a budget for each owner, and a log. A program that wants to use
it sets ANTHROPIC_BASE_URL=http://localhost:8650 and gets a key of its own.
`--pass-all` is the repaired version: what it doesn't know, it hands on.
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx2

from gateway_books import Books

PORT = 8650
CLAUDE = os.environ.get("CLAUDE_ADDRESS", "https://api.anthropic.com")
PROGRAMS = {"night-desk-key": "night desk", "day-desk-key": "day desk"}
KNOWN = ("content-type", "accept", "anthropic-version", "user-agent")
OURS = ("host", "x-api-key", "authorization", "x-owner", "content-length",
        "connection", "accept-encoding")
network = httpx2.Client(timeout=600)
books = Books({"Longshore Homes": 40.00, "Ruth Keller": 0.01})  # dollars this month


class Gateway(BaseHTTPRequestHandler):
    pass_all = "--pass-all" in sys.argv

    def do_POST(self):
        body = self.rfile.read(int(self.headers["content-length"]))
        key = self.headers["x-api-key"] or self.headers["authorization"] or ""
        program = PROGRAMS.get(key.removeprefix("Bearer "))
        owner = self.headers["x-owner"] or "no owner"
        if not program:
            return self.say_no(401, "authentication_error", "There is no such key.")
        if books.is_empty(owner):
            return self.say_no(402, "billing_error", f"{owner} has used up the budget.")
        with network.stream("POST", CLAUDE + self.path, content=body,
                            headers=self.headers_for_claude()) as reply:
            self.hand_back(reply)
        model = json.loads(body)["model"]
        print(books.note(program, owner, model, self.sent), flush=True)

    def headers_for_claude(self):
        """The first version knows four headers. The fifth is lost, and nobody hears."""
        headers = {name.lower(): value for name, value in self.headers.items()
                   if (name.lower() not in OURS if self.pass_all
                       else name.lower() in KNOWN)}
        return headers | {"x-api-key": os.environ["ANTHROPIC_API_KEY"]}

    def hand_back(self, reply):
        """Piece by piece, so that a stream stays a stream."""
        self.send_response(reply.status_code)
        for name, value in reply.headers.items():
            if name.startswith(("content-type", "request-id", "anthropic-", "retry-")):
                self.send_header(name, value)
        self.end_headers()
        self.sent = b""
        for piece in reply.iter_bytes():
            self.sent += piece
            self.wfile.write(piece)
            self.wfile.flush()

    def say_no(self, status, kind, words):
        """In the shape of the Claude API, so that the SDK understands it."""
        error = {"type": "error", "error": {"type": kind, "message": words}}
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(error).encode("utf-8"))

    def log_message(self, *_):
        """The line of the books is enough."""


if __name__ == "__main__":
    print(f"gateway: http://localhost:{PORT}", flush=True)
    ThreadingHTTPServer(("localhost", PORT), Gateway).serve_forever()
