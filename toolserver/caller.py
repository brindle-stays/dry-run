"""A caller of the tool server: a program with a name and a token of its own."""
import json

import httpx2
from mcp import Client
from mcp.shared.exceptions import MCPError

from toolserver import issuer


class NotDone(Exception):
    """No answer came. The tool may have run, or may not: nobody can know."""


class Bearer(httpx2.Auth):
    def __init__(self, token):
        self.token = token

    def auth_flow(self, request):
        request.headers["authorization"] = f"Bearer {self.token}"
        yield request


class Caller:
    def __init__(self, name):
        self.client = Client(issuer.TOOLS, auth=Bearer(issuer.token(name)),
                             keep_open_on_network_error=True)

    async def __aenter__(self):
        await self.client.__aenter__()
        return self

    async def __aexit__(self, *error):
        await self.client.__aexit__(*error)

    async def call(self, tool, values):
        """What the tool gave back, as our own code reads it."""
        try:
            result = await self.client.call_tool(tool, values)
        except MCPError as error:
            raise NotDone(str(error)) from error
        text = result.content[0].text
        return json.loads(text) if text.startswith("{") else text
