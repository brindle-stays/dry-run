"""The record outside the process. We only add to it, one line for each event."""
import json

import clock
from rebooking import night

FILE = night.RUN / "events.jsonl"


def add(what, **facts):
    """Write the line and close the file: after this, a crash can't take it back."""
    line = json.dumps({"second": round(clock.now()), "what": what} | facts)
    with open(FILE, "a", encoding="utf-8") as file:
        file.write(line + "\n")


def read():
    if not FILE.exists():
        return []
    lines = FILE.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def last(what):
    """The newest event of this kind, or None."""
    found = [event for event in read() if event["what"] == what]
    return found[-1] if found else None


def is_done(step):
    """The record knows only what somebody had the time to write down."""
    return any(event["what"] == "done" and event["step"] == step for event in read())


def show():
    start = read()[0]["second"]
    for event in read():
        facts = " ".join(str(value) for name, value in event.items()
                         if name not in ("second", "what", "session"))
        print(f"{event['second'] - start:>5} s  {event['what']:<9} {facts[:68]}")
