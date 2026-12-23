"""Claude grades sixty answers, and we grade Claude: python tests/judge.py vague

`vague` and `sharp` are the two sets of rules in tests/rules. `--fresh` takes thirty
answers that nobody looked at while the rules were written. `--saved` costs nothing.
"""
import argparse
import asyncio
import json
import sys
from datetime import date
from pathlib import Path

from anthropic import AsyncAnthropic

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

import prices  # noqa: E402
from tests import agreement  # noqa: E402

MODEL = "claude-haiku-5-5"  # the exact version: another judge is another ruler
VERDICT = {"type": "object", "additionalProperties": False,
           "properties": {"why": {"type": "string"},
                          "verdict": {"enum": ["good", "bad"]}},
           "required": ["why", "verdict"]}
claude = AsyncAnthropic(max_retries=4)
door = asyncio.Semaphore(20)


def question(one, rules):
    """What the judge gets to see. The sharp rules speak of facts, so it gets them."""
    parts = [f"<message>\n{one['message']}\n</message>",
             f"<answer>\n{one['answer']}\n</answer>"]
    if rules != "vague":
        parts.append(f"<facts>\n{one['facts']}\n</facts>")
    return "\n".join(parts)


async def grade(one, rules, model):
    """One verdict. The reason comes first, so that the verdict follows from it."""
    system = (HERE / "rules" / f"{rules}.md").read_text(encoding="utf-8")
    async with door:
        reply = await claude.messages.create(
            model=model, max_tokens=4_000, system=system, thinking={"type": "adaptive"},
            messages=[{"role": "user", "content": question(one, rules)}],
            output_config={"format": {"type": "json_schema", "schema": VERDICT}})
    words = next(block.text for block in reply.content if block.type == "text")
    return json.loads(words) | {"cents": prices.cents(model, reply.usage.to_dict())}


async def grade_all(answers, rules, model):
    found = await asyncio.gather(*(grade(one, rules, model) for one in answers))
    return {"day": str(date.today()), "judge": model, "rules": rules,
            "verdicts": dict(zip([one["id"] for one in answers], found))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("rules", choices=("vague", "sharp", "people"))
    parser.add_argument("--fresh", action="store_true", help="the thirty new answers")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--saved", action="store_true", help="show the kept verdicts")
    parser.add_argument("--show", metavar="A-38", help="one answer and its verdicts")
    asked = parser.parse_args()
    if asked.rules == "people":
        return agreement.show_people()
    fresh = "fresh-" if asked.fresh else ""
    name = f"judge-{fresh}{asked.rules}"
    name += "" if asked.model == MODEL else f"-{asked.model}"
    if not (asked.saved or asked.show):
        answers = agreement.read("labels", f"{fresh}answers")
        agreement.keep(name, asyncio.run(grade_all(answers, asked.rules, asked.model)))
    result = agreement.read("results", name)
    if asked.show:
        return agreement.show_one(result, fresh, asked.show)
    agreement.show(result, agreement.read("labels", f"{fresh}agreed"), asked.saved)


if __name__ == "__main__":
    main()
