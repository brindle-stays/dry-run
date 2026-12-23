"""Twenty answers of tonight go to the judge, as one batch.

python nights/grade_tonight.py
Drawn at random, so that nobody picks. A batch costs half and may take an hour, and
here nobody waits for it. `--saved` shows the last one.
"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

from anthropic import Anthropic  # noqa: E402

import prices  # noqa: E402
from tests import judge  # noqa: E402

TONIGHT = HERE.parent / "tests" / "labels" / "fresh-answers.json"  # thirty real ones
SAVED = HERE / "tonight.json"
SAMPLE = 20


def request(one):
    """The same question, rules and judge as in lesson 06-04. Else it is a new ruler."""
    rules = (HERE.parent / "tests" / "rules" / "sharp.md").read_text(encoding="utf-8")
    form = {"type": "json_schema", "schema": judge.VERDICT}
    return {"custom_id": one["id"], "params": {
        "model": judge.MODEL, "max_tokens": 4_000, "system": rules,
        "thinking": {"type": "adaptive"}, "output_config": {"format": form},
        "messages": [{"role": "user", "content": judge.question(one, "sharp")}]}}


def grade(answers):
    claude = Anthropic()
    batch = claude.messages.batches.create(requests=[request(one) for one in answers])
    while batch.processing_status != "ended":
        time.sleep(5)
        batch = claude.messages.batches.retrieve(batch.id)
    found = {}
    for one in claude.messages.batches.results(batch.id):
        if one.result.type == "succeeded":
            reply = one.result.message
            words = next(b.text for b in reply.content if b.type == "text")
            found[one.custom_id] = json.loads(words) | {
                "cents": prices.cents(reply.model, reply.usage.to_dict()) / 2}
    return {"batch": batch.id, "verdicts": found}


def main():
    if "--saved" not in sys.argv:
        answers = json.loads(TONIGHT.read_text(encoding="utf-8"))
        found = grade(random.sample(answers, SAMPLE))
        SAVED.write_text(json.dumps(found, indent=1), encoding="utf-8")
    found = json.loads(SAVED.read_text(encoding="utf-8"))["verdicts"]
    bad = {name: one for name, one in found.items() if one["verdict"] == "bad"}
    print(f"{len(found)} answers graded, {len(found) - len(bad)} good, "
          f"{sum(one['cents'] for one in found.values()):.2f} cents")
    for name, one in sorted(bad.items())[:6]:
        print(f"  {name}  {one['why'][:78]}")


if __name__ == "__main__":
    main()
