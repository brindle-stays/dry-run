"""Make three times eight weeks of nightly grades. Made up, with a fixed seed.

slide   quality goes down a little every night from week five on
step    something breaks on night 45
model   a new model answers from night 43 on, and its usual level is another one
"""
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

NIGHTS, GRADED, USUAL = 56, 60, 0.94  # the judge reads 60 answers a night
FIRST = date(2027, 1, 18)
OLD, NEW = "claude-sonnet-5-5", "claude-sonnet-5-6"


def true_share(kind, night):
    """How many of the answers are really good. In real life nobody knows this."""
    if kind == "slide":
        return USUAL - 0.002 * max(0, night - 28)
    if kind == "step":
        return USUAL if night < 45 else 0.80
    return USUAL if night < 43 else 0.98


def make(kind, seed=13):
    dice = random.Random(f"{kind} {seed}")
    nights = []
    for night in range(1, NIGHTS + 1):
        share = true_share(kind, night)
        good = sum(dice.random() < share for _ in range(GRADED))
        nights.append({
            "night": night, "date": str(FIRST + timedelta(days=night - 1)),
            "graded": GRADED, "good": good, "judge": "claude-haiku-5-5",
            "model": NEW if kind == "model" and night >= 43 else OLD})
    return nights


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 13
    for kind in ("slide", "step", "model"):
        lines = "".join(json.dumps(one) + "\n" for one in make(kind, seed))
        (Path(__file__).parent / f"{kind}.jsonl").write_text(lines, encoding="utf-8")
    print(f"made up: three files with {NIGHTS} nights each, seed {seed}")
