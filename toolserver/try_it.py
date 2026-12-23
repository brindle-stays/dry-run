"""Call the tool server as its callers do: python toolserver/try_it.py door

door   nobody, a token for another server, and the right token
more   a long list in two calls, which two copies answer
kill   a refund, and the copy that works on it dies in the middle
"""
import asyncio
import json
import os
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import httpx2  # noqa: E402

import database  # noqa: E402
from toolserver import calls, issuer  # noqa: E402
from toolserver.caller import Caller, NotDone  # noqa: E402

ASK = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
ACCEPT = {"accept": "application/json, text/event-stream"}
REFUND = {"booking": "BR-1455", "dollars": 180, "reason": "Lost night"}


async def door():
    tokens = {"no token": None,
              "a token for the mail service": issuer.token("night-desk", issuer.MAIL),
              "a token for this server": issuer.token("night-desk")}
    async with httpx2.AsyncClient() as network:
        for name, token in tokens.items():
            more = {"authorization": f"Bearer {token}"} if token else {}
            reply = await network.post(issuer.TOOLS, json=ASK, headers=ACCEPT | more)
            print(f"{name:<30} {reply.status_code}")
            print(f"    {reply.headers['www-authenticate'][:80]}" if reply.is_error
                  else f"    {len(reply.json()['result']['tools'])} tools")


async def more():
    async with Caller("night-desk") as desk:
        search = {"night": "2027-02-12", "near": "Gull House", "needs": ["no steps"]}
        first = await desk.call("find_home", search)
        show_homes("first six", first)
        again = await desk.call("find_home", {
            "list": first["list"], "shown": first["shown"]})
        show_homes("next six ", again)


def show_homes(name, found):
    copy = calls.read()[-1]["copy"]
    words = found.get("error") or ", ".join(home["home"] for home in found["homes"][:3])
    print(f"{name}, copy {copy}: {words}")
    if "list" in found:
        print(f"    list {found['list']}, shown {found['shown']}")


async def kill():
    async with Caller("night-desk") as desk:
        waiting = asyncio.create_task(desk.call("refund", REFUND))
        await asyncio.sleep(1.5)
        copy = calls.read()[-1]["copy"]
        pids = json.loads((issuer.MADE / "copies.json").read_text(encoding="utf-8"))
        os.kill(pids[str(copy)], signal.SIGTERM if os.name == "nt" else signal.SIGKILL)
        print(f"copy {copy} works on the refund, and is killed")
        try:
            await waiting
        except NotDone as lost:
            print(f"the desk gets no answer: {lost}")
        print("the desk sends the same call again")
        result = await desk.call("refund", REFUND)
        print(f"copy {calls.read()[-1]['copy']} answers: {json.dumps(result)}")
    database.FILE = issuer.MADE / "night.db"
    paid = database.rows("SELECT dollars FROM payments WHERE booking = 'BR-1455'")
    print(f"payments in the database: {len(paid)}, ${sum(p['dollars'] for p in paid)}")


if __name__ == "__main__":
    asyncio.run({"door": door, "more": more, "kill": kill}[sys.argv[1]]())
