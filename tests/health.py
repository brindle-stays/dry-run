"""Does the test set still tell us anything? python tests/health.py

Three illnesses: the answer stands in the prompt, everybody passes, and a kind of
guest that nobody wrote a case for. It reads kept runs and calls nobody.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

from tests import gate, report  # noqa: E402

RUNS = ("baseline", "warmer", "sonnet-5-6")
CASES = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
MONTH = HERE.parent / "making" / "month.json"  # our own estimate of a normal month
COPIED = 20  # so many words in a row are no accident


def words(text):
    return re.findall(r"[a-z0-9$']+", text.lower())


def longest_copy(answer, prompt):
    """The longest run of words that the answer and the prompt have in common."""
    said, best = words(answer), []
    for start in range(len(said)):
        while (longer := said[start:start + len(best) + 1]) and \
                len(longer) > len(best) and f" {' '.join(longer)} " in prompt:
            best = longer
    return best


def leaked(runs):
    text = (HERE.parent / "handbook.md").read_text(encoding="utf-8")
    prompt = f" {' '.join(words(text))} "
    found = {}
    for one in (one for run in runs for one in run["tries"]):
        copy = longest_copy(one["answer"], prompt)
        if len(copy) >= COPIED:
            found[one["case"]] = max(found.get(one["case"], []), copy, key=len)
    print(f"1 leaked: {len(found)} of {len(CASES)} answers stand in the handbook")
    for case, copy in found.items():
        print(f"    {case}, {len(copy)} words in a row: ...{' '.join(copy[-11:])}")


def saturated(runs):
    always = [set(name for name, tries in gate.by_case(run).items()
                  if gate.share(tries) == 1) for run in runs]
    print(f"2 everybody passes: {len(set.intersection(*always))} of {len(CASES)} cases "
          f"were right in every try of {len(runs)} versions")
    print(f"    the newest version: {gate.share(runs[-1]['tries']):.0%} of all tries")


def gaps():
    month = json.loads(MONTH.read_text(encoding="utf-8"))["kinds"]
    ours = Counter(case["kind"] for case in CASES)
    thin = sorted(month, key=lambda kind: ours[kind] / len(CASES) - month[kind]["share"])
    print("3 missing guests: a kind is common, and we have few cases")
    for kind in thin[:2]:
        print(f"    {kind}: {month[kind]['share']:.0%} of a month, "
              f"{ours[kind]} of our {len(CASES)} cases")


if __name__ == "__main__":
    kept = [report.load(name) for name in RUNS]
    leaked(kept)
    saturated(kept)
    gaps()
