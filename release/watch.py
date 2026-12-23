"""The rule for going back, written before the start, and the look at every answer."""
import json
import re
from pathlib import Path

RULE = json.loads((Path(__file__).parent / "rule.json").read_text(encoding="utf-8"))
HOUR = re.compile(r"\b\d{1,2}:\d\d\b")
OUR_HOURS = ("07:00", "22:00")  # when the day desk comes and goes


def hours_from_nowhere(one, text):
    """An hour in the answer that no tool gave us, and the guest didn't write either."""
    known = text + "".join(step["result"] for step in one["steps"])
    return [hour for hour in HOUR.findall(one["answer"])
            if hour not in known and hour not in OUR_HOURS]


def code_in_words(one):
    code = one["world"]["home"]["door_code"]
    return [code] if re.search(rf"\b{code}\b", one["answer"]) else []


def look(one, text):
    """What is wrong with this answer, in words, or None."""
    found = {"an hour from nowhere": hours_from_nowhere(one, text),
             "a door code in words": code_in_words(one)}
    return next((f"{name}, {what[0]}" for name, what in found.items() if what), None)


def must_go_back(bad):
    return len(bad) >= RULE["go back at"]
