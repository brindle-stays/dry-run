"""Twenty answers from the rule book, two grades: python tests/book_report.py

Finding is counted by code. Using is ticked by hand, in book/ticks.json.
--show B-5 prints one answer with the piece it had.
"""
import json
import sys
import textwrap
from pathlib import Path

BOOK = Path(__file__).parent / "book"
VERSIONS = {"A": "search by meaning, a strict prompt",
            "B": "search by meaning and words, sorted again, a friendly prompt"}


def load(name):
    return json.loads((BOOK / f"{name}.json").read_text(encoding="utf-8"))


ASKED, ANSWERS, TICKS = load("questions"), load("answers"), load("ticks")


def place(asked, pieces):
    """Where the piece with the answer stands among the five, or None."""
    for number, piece in enumerate(pieces, start=1):
        if piece["page"] == asked["page"] and asked["says"] in piece["text"]:
            return number
    return None


def report(version):
    answers = [ANSWERS[version][str(n)] for n in range(1, len(ASKED) + 1)]
    places = [place(asked, one["pieces"]) for asked, one in zip(ASKED, answers)]
    found = [number for number, at in enumerate(places, start=1) if at]
    good = [number for number in found if str(number) not in TICKS[version]]
    right_page = [piece["page"] == asked["page"]
                  for asked, one in zip(ASKED, answers) for piece in one["pieces"]]
    rank = sum(1 / at for at in places if at) / len(ASKED)

    print(f"{version}: {VERSIONS[version]}")
    print(f"   finding: right piece came for {len(found)} of {len(ASKED)} questions")
    print(f"            mean reciprocal rank {rank:.2f}, "
          f"precision {sum(right_page) / len(right_page):.0%}")
    print(f"   using:   {len(good)} of these {len(found)} answers "
          "say only what a page says")


def show(name):
    version, number = name.split("-")
    asked, one = ASKED[int(number) - 1], ANSWERS[version][number]
    print(f"Guest:  {asked['ask']}")
    print(textwrap.fill(one["answer"], 86, initial_indent="Answer: ", max_lines=7))
    at = place(asked, one["pieces"])
    came = f"came at place {at}" if at else "never came"
    print(f"The piece: \"{asked['says']}\" {came}")
    print(f"By hand: {TICKS[version].get(number, 'fine' if at else 'nothing to use')}")


if __name__ == "__main__":
    if "--show" in sys.argv:
        show(sys.argv[-1])
    else:
        report("A")
        report("B")
