"""200 small requests that all succeed, and what the guests got: python two_hundred.py

Real Claude (Haiku), about 2 cents. `--saved` shows the last run again.
"""
import asyncio
import json
import sys
from collections import Counter
from datetime import date

from anthropic import AsyncAnthropic

import clock
import prices
import promise
import settings

FILE = settings.FOLDER / "saved" / "two_hundred.json"
MODEL = "claude-haiku-5-5"
ROOM = 160       # somebody lowered it from 1,000 to save money
AT_ONCE = 20
ORDER = ("You are the Night Desk of a company that rents out vacation homes. Answer "
         "the guest kindly in two to four sentences. Tell them what to do first.")


def questions():
    """The first 200 messages that guests wrote in the storm."""
    with open(settings.FOLDER / "storm" / "friday.jsonl", encoding="utf-8") as file:
        storm = [json.loads(line) for line in file]
    guests = [one["text"] for one in storm if one["sender"] == "guest"]
    return guests[:200]


async def ask(claude, places, text):
    """One request, and the few numbers that the promise needs."""
    async with places:
        start = clock.now()
        raw = await claude.messages.with_raw_response.create(
            model=MODEL, max_tokens=ROOM, system=ORDER, thinking={"type": "disabled"},
            messages=[{"role": "user", "content": text}])
        reply = await raw.parse()
        return {"status": raw.status_code, "stop": reply.stop_reason,
                "seconds": round(clock.now() - start, 2),
                "cents": prices.cents(MODEL, reply.usage.to_dict()),
                "end": reply.content[0].text[-60:] if reply.content else ""}


async def ask_all():
    claude, places = AsyncAnthropic(), asyncio.Semaphore(AT_ONCE)
    return await asyncio.gather(*(ask(claude, places, text) for text in questions()))


def show(run):
    answers = run["answers"]
    good = sum(promise.kept(one) for one in answers)
    print(f"{run['about']}: {len(answers)} requests to {MODEL}, "
          f"{sum(one['cents'] for one in answers):.1f} cents")
    print(f"HTTP status:   {dict(Counter(one['status'] for one in answers))}")
    print(f"stop reason:   {dict(Counter(one['stop'] for one in answers))}")
    print(f"calls that succeeded:   "
          f"{sum(one['status'] == 200 for one in answers) / len(answers):.1%}")
    print(f"answers that helped:    {good / len(answers):.1%}")
    cut = [one["end"] for one in answers if not promise.kept(one)]
    for end in cut[:3]:
        print(f"  cut:  ... {' '.join(end.split())}")


def main():
    if "--saved" not in sys.argv:
        FILE.parent.mkdir(exist_ok=True)
        run = {"about": f"run of {date.today()}", "answers": asyncio.run(ask_all())}
        FILE.write_text(json.dumps(run, indent=1), encoding="utf-8")
        return show(run)
    run = json.loads(FILE.read_text(encoding="utf-8"))
    show(run | {"about": f"saved {run['about']}"})


if __name__ == "__main__":
    main()
