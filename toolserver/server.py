"""One copy of the tool server: python toolserver/server.py 8501

The seven tools are those of tools.py. New is only the door in front of them.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp.server.auth.middleware.auth_context import get_access_token  # noqa: E402
from mcp.server.mcpserver import MCPServer  # noqa: E402

import booking_system  # noqa: E402
import database  # noqa: E402
import settings  # noqa: E402
import tools  # noqa: E402
from tool_list import TOOL_LIST  # noqa: E402
from toolserver import calls, door, finders, issuer, lists  # noqa: E402

ABOUT = {tool["name"]: tool["description"] for tool in TOOL_LIST}
SAFE_TWICE = ("move_guest", "refund", "send_door_code")  # each has a key or a state
server = MCPServer("night-desk-tools", version="6.0", token_verifier=door.Door(),
                   auth=door.RULES, log_level=None)


def caller():
    return get_access_token().client_id


def add_tools(finder):
    """Every tool as it is. Only find_home gets a list with a label, or a new shape."""
    for name, tool in tools.TOOLS.items():
        if name not in ("find_home", "search_rules"):  # the rules stay with the desk
            server.add_tool(calls.noted(tool, caller), description=ABOUT[name])
    for tool, about in finders.chosen(finder, caller):
        server.add_tool(calls.noted(tool, caller), description=about)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("port", type=int)
    parser.add_argument("--forget", action="store_true",
                        help="keep the lists in this process only")
    parser.add_argument("--late", action="store_true",
                        help="the booking system answers its first payment late")
    parser.add_argument("--finder", choices=finders.NAMES, default="old")
    asked = parser.parse_args()
    settings.TODAY = "2027-02-12"
    database.FILE = issuer.MADE / "night.db"
    lists.forget = asked.forget
    booking_system.late_next = 1 if asked.late else 0
    calls.port = asked.port
    add_tools(asked.finder)
    server.run("streamable-http", port=asked.port, json_response=True,
               stateless_http=True)


if __name__ == "__main__":
    main()
