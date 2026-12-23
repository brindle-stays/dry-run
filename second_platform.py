"""A stand-in for Claude on a second platform: python second_platform.py

It isn't Claude and it isn't that platform. Its name for the model and what it doesn't
have are taken from the official page of Claude in Amazon Bedrock, 23 December 2026.
"""
import itertools
import json
from http.server import ThreadingHTTPServer

import standin_replies as says
from standin import StandIn
from standin_play import events, play

PORT = 8660
PREFIX = "anthropic."
numbers = itertools.count(1)
seen = set()


class SecondPlatform(StandIn):
    def do_GET(self):
        """Batches and files aren't there. The address is simply unknown."""
        self.request_id = f"req_second_{next(numbers):06}"
        self.send_error_reply(404, "not_found_error", "Not found", None, None)

    def do_POST(self):
        self.request_id = f"req_second_{next(numbers):06}"
        asked = json.loads(self.rfile.read(int(self.headers["content-length"])))
        no = self.reason_against(asked)
        if no:
            self.send_error_reply(*no, None, None)
        elif asked.get("stream"):
            self.send_stream(events(asked, "fine"))
        else:
            self.send_json(200, self.reply(asked), {})

    def reason_against(self, asked):
        if not asked["model"].startswith(PREFIX):
            return 404, "not_found_error", f"model: {asked['model']}"
        for tool in asked.get("tools", []):
            if tool.get("type", "custom") != "custom":
                words = f"tools: {tool['type']} isn't supported on this platform"
                return 400, "invalid_request_error", words
        return None

    def reply(self, asked):
        """A tool call if there is a tool, else the letter. The cache works as usual."""
        body = play(asked, "fine")
        system = json.dumps(asked.get("system", ""))
        if system in seen:
            body["usage"] = says.usage(20, 0, 6_800, 60)
        seen.add(system)
        if asked.get("tools"):
            body |= {"content": [says.TOOL], "stop_reason": "tool_use"}
        return body


if __name__ == "__main__":
    print(f"stand-in for a second platform: http://localhost:{PORT}", flush=True)
    ThreadingHTTPServer(("localhost", PORT), SecondPlatform).serve_forever()
