"""Sort old messages overnight, at half the price: python sort_batch.py

20 messages of the storm go out as one batch, one of them empty: a bad request.
`--collect` goes back to the last batch, if this program was closed meanwhile.
"""
import asyncio
import json
import sys
from collections import Counter

import anthropic

import clock
import prices
import settings

MODEL = "claude-haiku-5-5"
KINDS = ["road closed", "door code", "heating or power", "refund",
         "late arrival", "status question", "other"]
ONE_KIND = {"type": "object", "properties": {"kind": {"enum": KINDS}},
            "required": ["kind"], "additionalProperties": False}
NOTE = settings.FOLDER / "cases" / "batch.txt"  # the ID, before we wait for anything


def choose():
    """Every 150th message of the storm, and an empty one in place of the 13th."""
    with open(settings.FOLDER / "storm" / "friday.jsonl", encoding="utf-8") as file:
        chosen = [json.loads(line) for line in file][::150]
    chosen[12]["text"] = ""
    return {one["id"]: one["text"] for one in chosen}


def request(name, text):
    """Our own ID goes along: the answers come back in any order."""
    return {"custom_id": name, "params": {
        "model": MODEL, "max_tokens": 200, "thinking": {"type": "disabled"},
        "system": "Sort this message of a guest of a vacation home.",
        "messages": [{"role": "user", "content": text}],
        "output_config": {"format": {"type": "json_schema", "schema": ONE_KIND}},
    }}


def read(result):
    """The kind of one message. "Succeeded" only means that a reply came back."""
    if result.type != "succeeded":
        return result.type  # errored or expired
    if result.message.stop_reason != "end_turn":
        return result.message.stop_reason  # a refusal, or a cut answer
    return json.loads(result.message.content[0].text)["kind"]


async def collect(claude, name):
    """Wait for the end. Then every answer can be found by its ID."""
    while (await claude.messages.batches.retrieve(name)).processing_status != "ended":
        await clock.pause(10)
    results = await claude.messages.batches.results(name)
    return {one.custom_id: one.result async for one in results}


async def main():
    collect_only = "--collect" in sys.argv
    texts, start = choose(), clock.now()
    async with anthropic.AsyncAnthropic() as claude:
        if not collect_only:
            sent = await claude.messages.batches.create(
                requests=[request(*one) for one in texts.items()])
            NOTE.write_text(sent.id, encoding="utf-8")
            print(f"sent {len(texts)} messages as {sent.id}")
        results = await collect(claude, NOTE.read_text(encoding="utf-8"))
    kinds = {name: read(results[name]) for name in texts}
    cost = sum(prices.cents(MODEL, one.message.usage.to_dict()) / 2
               for one in results.values() if one.type == "succeeded")
    print(f"ended after {clock.now() - start:.0f} seconds, {cost:.3f} cents")
    for kind, count in Counter(kinds.values()).most_common():
        print(f"{count:>3}  {kind}")
    print("not sorted:", *(name for name in kinds if kinds[name] not in KINDS))


if __name__ == "__main__":
    asyncio.run(main())
