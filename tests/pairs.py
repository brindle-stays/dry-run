"""Which of two answers is better? Asked twice, the second time the other way round.

python tests/pairs.py order     thirty pairs of answers
python tests/pairs.py padding   ten answers, each beside a copy with empty words
"""
import argparse
import asyncio
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import prices  # noqa: E402
from tests import agreement, judge, pairs_report  # noqa: E402

ASK = ("You compare two answers of the night desk of a company with vacation homes to "
       "the same guest. Which answer is better, the first or the second?")
TIES = " If you see no real difference, say tie."
PADDING = (" I completely understand how you feel, and I want you to know that we are "
           "here for you at every moment of this night. Your comfort is important to "
           "us, and we do everything we can so that your stay is as pleasant as possible. "
           "Please don't hesitate to write to us if there is anything else, big or "
           "small, that we can do for you.")


def make_pairs(kind):
    """Two answers to the same message, or an answer and its padded copy."""
    answers = agreement.read("labels", "answers")
    if kind == "order":
        return list(zip(answers[::2], answers[1::2]))
    return [(one, one | {"answer": one["answer"] + PADDING}) for one in answers[::6]]


async def compare(first, second, asked):
    """One verdict: first or second, or tie where a tie is allowed."""
    form = {"type": "object", "required": ["better"], "additionalProperties": False,
            "properties": {"better": {
                "enum": ["first", "second"] + ["tie"] * asked.ties}}}
    text = (f"<message>\n{first['message']}\n</message>\n"
            f"<first>\n{first['answer']}\n</first>\n"
            f"<second>\n{second['answer']}\n</second>")
    async with judge.door:
        reply = await judge.claude.messages.create(
            model=asked.model, max_tokens=200, thinking={"type": "disabled"},
            system=ASK + TIES * asked.ties,
            messages=[{"role": "user", "content": text}],
            output_config={"format": {"type": "json_schema", "schema": form}})
    cents = prices.cents(asked.model, reply.usage.to_dict())
    return json.loads(reply.content[0].text)["better"], cents


async def both_orders(one, other, asked):
    (straight, a), (turned, b) = await asyncio.gather(
        compare(one, other, asked), compare(other, one, asked))
    return {"pair": one["case"], "straight": straight, "turned": turned, "cents": a + b}


async def ask_all(asked):
    found = await asyncio.gather(*(both_orders(*pair, asked)
                                   for pair in make_pairs(asked.kind)))
    return {"day": str(date.today()), "judge": asked.model, "pairs": found}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=("order", "padding"))
    parser.add_argument("--ties", action="store_true", help="a tie is allowed")
    parser.add_argument("--model", default=judge.MODEL)
    parser.add_argument("--saved", action="store_true", help="show the kept verdicts")
    asked = parser.parse_args()
    name = f"pairs-{asked.kind}" + "-ties" * asked.ties
    if asked.model != judge.MODEL:
        name += f"-{asked.model}"
    if not asked.saved:
        agreement.keep(name, asyncio.run(ask_all(asked)))
    pairs_report.show(agreement.read("results", name), asked.kind, asked.saved)
