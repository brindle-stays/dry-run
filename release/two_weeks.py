"""Read two weeks of a comparison: python release/two_weeks.py

The cases are made up, see make_weeks.py. `--by owner` looks behind the average.
"""
import json
import sys
from pathlib import Path

FILE = Path(__file__).parent / "weeks.jsonl"


def load():
    with open(FILE, encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def compare(cases):
    """The share helped in A and in B, and from where to where the difference may be."""
    groups = [[one["helped"] for one in cases if one["group"] == name] for name in "AB"]
    a, b = (sum(group) / len(group) for group in groups)
    spread = sum(p * (1 - p) / len(group) for p, group in zip((a, b), groups)) ** 0.5
    return a, b, (b - a - 1.96 * spread) * 100, (b - a + 1.96 * spread) * 100


def line(name, cases):
    a, b, low, high = compare(cases)
    verdict = "B is better" if low > 0 else "B is WORSE" if high < 0 else "nobody knows"
    print(f"{name:<17} {len(cases):>6,} {a:>6.0%} {b:>5.0%}   "
          f"{low:+5.1f} to {high:+5.1f}   {verdict}")


def main():
    cases = load()
    print(f"{'':<17} {'cases':>6} {'A':>6} {'B':>5}   B against A, points")
    if "--by" in sys.argv:
        for owner in dict.fromkeys(one["owner"] for one in cases):
            line(owner, [one for one in cases if one["owner"] == owner])
        return
    for week in (1, 2):
        line(f"week {week}", [one for one in cases if one["week"] == week])
    line("both weeks", cases)


if __name__ == "__main__":
    main()
