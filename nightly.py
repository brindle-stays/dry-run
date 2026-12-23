"""Live quality, night by night: python nightly.py slide   (or: step, model)

`python nightly.py page` shows it on http://localhost:8720. The nights are made up.
"""
import json
import sys
from pathlib import Path

from nights import page, rules

HERE = Path(__file__).parent
KINDS = ("slide", "step", "model")


def read(kind):
    text = (HERE / "nights" / f"{kind}.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def in_words(found):
    return f"rings on night {found[0]}" if found else "stays quiet"


def show(kind):
    nights = read(kind)
    middle, spread = rules.usual(nights[:rules.WEEKS_4])
    trailing, _ = rules.usual(nights[-rules.WEEKS_4 - 1:-1])
    print(f"made-up nights: {len(nights)}, "
          f"each with {nights[0]['graded']} graded answers")
    print(f"weeks 1 to 4, good answers: {middle:.1f} %, spread {spread:.1f}")
    print(f"the four weeks before tonight: {trailing:.1f} %")
    print(f"tonight: {rules.percent(nights[-1]):.1f} %")
    print(f"sudden, tonight against the last four weeks:  "
          f"{in_words(rules.rings(rules.sudden, nights))}")
    print(f"slow, last week against the first four weeks: "
          f"{in_words(rules.rings(rules.slow, nights))}")
    if rules.sudden(nights) is None:
        known = len(rules.same_ruler(nights)) - 1
        print(f"the model changed {known} nights ago: it takes {rules.ENOUGH} nights "
              "to know what is usual now")


def for_the_page(kind):
    nights = read(kind)
    middle, spread = rules.usual(nights[:rules.WEEKS_4])
    return {"kind": kind, "percent": [rules.percent(one) for one in nights],
            "models": [one["model"] for one in nights], "middle": middle,
            "low": middle - rules.SPREADS * spread,
            "sudden": rules.rings(rules.sudden, nights),
            "slow": rules.rings(rules.slow, nights)}


if __name__ == "__main__":
    asked = sys.argv[1] if len(sys.argv) == 2 else ""
    if asked not in (*KINDS, "page"):
        raise SystemExit("Choose one: slide, step, model, page")
    if asked != "page":
        show(asked)
    else:
        page.serve(for_the_page)
