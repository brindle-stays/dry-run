"""A background run: the next release gets every message too, and no guest sees it.

python release/shadow.py              its writing tools are switched off
python release/shadow.py --writing    the same with them left on, on a copy of the data
Release 38 is live and release 39 runs behind it. Both play their recorded tool calls.
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import tools  # noqa: E402
from tests import gate, nights, report  # noqa: E402

WRITES = ("move_guest", "refund", "send_door_code", "send_email")
CASES = json.loads((Path(report.__file__).parent / "cases.json")
                   .read_text(encoding="utf-8"))
LIVE, BEHIND = (gate.by_case(report.load(name)) for name in ("baseline", "sonnet-5-6"))
DEED = {"move_guest": "home", "refund": "paid", "send_door_code": "code_sent",
        "send_email": "mails"}


async def act(one, may_write):
    """Play the tool calls of one try. Without the right to write, only note them."""
    noted = []
    for step in one["steps"]:
        if may_write or step["tool"] not in WRITES:
            await tools.run(step["tool"], step["input"])
        else:
            noted.append(step["tool"])
    return noted


async def both(case, writing):
    """The world after the live release, and again after the one behind it."""
    nights.set_date(case["night"])
    nights.begin(case)
    await act(LIVE[case["id"]][0], may_write=True)
    before = nights.world(case)
    noted = await act(BEHIND[case["id"]][0], may_write=writing)
    after = nights.world(case)
    return noted, [name for name in DEED.values() if before[name] != after[name]]


def line(words, cases):
    print(f"{words:<44} {len(cases):>2}  {', '.join(cases)[:38]}")


async def main():
    writing = "--writing" in sys.argv
    changed, noted = {name: [] for name in DEED.values()}, 0
    for case in CASES:
        only_noted, differs = await both(case, writing)
        noted += len(only_noted)
        for name in differs:
            changed[name].append(case["id"])
    print("30 messages, writing tools of the background run: "
          f"{'ON' if writing else 'off'}")
    line("guests in another home than they were told", changed["home"])
    line("door codes that the background run sent", changed["code_sent"])
    line("lost nights paid again", changed["paid"])
    line("mails to owners sent again", changed["mails"])
    print(f"writing calls that were only noted: {noted}")


if __name__ == "__main__":
    asyncio.run(main())
