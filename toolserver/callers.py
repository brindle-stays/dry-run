"""The three callers of find_home, each in its own way: python toolserver/callers.py

`who` counts who still uses which tool.
"""
import asyncio
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from toolserver import calls  # noqa: E402
from toolserver.caller import Caller  # noqa: E402

SEARCH = {"night": "2027-02-12", "near": "Gull House", "needs": ["no steps", "charger"]}


async def day_desk(desk):
    """A list on paper for the morning. It takes the field by its name."""
    found = await desk.call("find_home", SEARCH)
    return ", ".join(f"{home['home']} {home['miles']} miles"
                     for home in found["homes"][:3])


async def owners_app(desk):
    """A page for the owners. No number? Then it shows a zero and stays friendly."""
    found = await desk.call("find_home", SEARCH)
    return ", ".join(f"{home['home']} {home.get('miles', 0)} miles"
                     for home in found["homes"][:3])


async def night_desk(desk):
    """Claude reads whatever comes, so the new shape is no problem for it."""
    names = [tool.name for tool in (await desk.client.list_tools()).tools]
    tool = "find_home_2" if "find_home_2" in names else "find_home"
    home = (await desk.call(tool, SEARCH))["homes"][0]
    distance = {name: home[name] for name in ("miles", "kilometers") if name in home}
    return f"Claude reads from {tool}: {home['home']}, {json.dumps(distance)}"


async def main():
    for caller in (day_desk, owners_app, night_desk):
        name = caller.__name__.replace("_", " ")
        async with Caller(name) as desk:
            try:
                print(f"{name:<11} ok      {await caller(desk)}")
            except KeyError as missing:
                print(f"{name:<11} CRASH   KeyError: {missing}")


def who():
    """The old tool can go when nobody is left on its line."""
    counted = Counter((one["tool"], one["caller"]) for one in calls.read())
    for (tool, caller), count in sorted(counted.items()):
        print(f"{tool:<12} {caller:<11} {count} calls")


if __name__ == "__main__":
    who() if "who" in sys.argv else asyncio.run(main())
