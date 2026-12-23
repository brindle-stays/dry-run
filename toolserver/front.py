"""One address for all copies: each call goes to the next copy that is there."""
import itertools

import httpx2
from starlette.applications import Starlette
from starlette.responses import Response
from starlette.routing import Route

COPIES = ("http://localhost:8501", "http://localhost:8502")
turns = itertools.count()  # every tool call goes to the other copy
network = httpx2.AsyncClient(timeout=30)


async def pass_on(request):
    """A copy that isn't there is left out. A copy that dies while it works is a 502."""
    is_call = request.headers.get("mcp-method") == "tools/call"
    body, start = await request.body(), next(turns) if is_call else 0
    headers = {name: value for name, value in request.headers.items()
               if name not in ("host", "content-length")}
    for number in range(len(COPIES)):
        copy = COPIES[(start + number) % len(COPIES)]
        try:
            reply = await network.request(request.method, copy + request.url.path,
                                          content=body, headers=headers)
        except httpx2.ConnectError:
            continue  # nobody has seen the call yet: the next copy may have it
        except httpx2.TransportError:
            return Response("The copy died while it worked on this.", 502)
        passed = {name: reply.headers[name] for name in
                  ("content-type", "www-authenticate") if name in reply.headers}
        return Response(reply.content, reply.status_code,
                        passed | {"x-copy": copy[-4:]})
    return Response("No copy is there.", 503)


app = Starlette(routes=[
    Route("/{path:path}", pass_on, methods=["GET", "POST", "DELETE"])])
