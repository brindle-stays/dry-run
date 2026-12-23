"""From Sonnet 5.5 to Sonnet 5.6: python move_model.py loud

loud    three requests that the old model takes, and what the new one says
quiet   what the desk did in the kept runs of both models, side by side
drain   a night on which cases are open while the model changes
"""
import asyncio
import sys
import textwrap

import anthropic

import settings
import versions
from tool_list import TOOL_LIST

OLD, NEW = versions.OLD["MODEL"], versions.NEW["MODEL"]
QUESTION = "Two cars drive to Orchard Lodge at 30 miles an hour. One is 9 miles away "
STOPS = "and stops for 12 minutes, one is 14 miles away and doesn't. Who is first?"


def only_the_name():
    """The request of the desk, with nothing changed but the name of the model."""
    return settings.for_claude("Answer in one line.", TOOL_LIST, [
        {"role": "user", "content": "Is BR-4471 a booking for tonight?"}])


def may_be_empty():
    """A strict tool, with a word that is no JSON Schema but was let through."""
    booking = {"type": ["string"], "nullable": True}
    tool = TOOL_LIST[0] | {"strict": True, "input_schema": TOOL_LIST[0]["input_schema"]
                           | {"properties": {"booking": booking}}}
    return {"max_tokens": 1000, "tools": [tool], "messages": [
        {"role": "user", "content": "Is BR-4471 a booking for tonight?"}]}


async def edited(claude, model):
    """A talk goes on, but somebody has corrected the first message in it."""
    first = {"role": "user", "content": QUESTION + STOPS}
    reply = await claude.messages.create(model=model, max_tokens=4000, messages=[first],
                                         output_config={"effort": "high"})
    return {"max_tokens": 1000, "messages": [
        {"role": "user", "content": QUESTION + STOPS.replace("12", "10")},
        {"role": "assistant", "content": reply.content},
        {"role": "user", "content": "And without any stop?"}]}


async def loud():
    claude = anthropic.AsyncAnthropic()
    for name in ("only the name is new", "a strict tool with nullable",
                 "an edited talk"):
        for model in (OLD, NEW):
            request = (only_the_name() if name[0] == "o" else may_be_empty()
                       if "strict" in name else await edited(claude, model))
            try:
                await claude.messages.create(**request | {"model": model})
                print(f"{name:<28} {model}  200")
            except anthropic.BadRequestError as error:
                print(f"{name:<28} {model}  400")
                words = error.body["error"]["message"]
                print(textwrap.fill(words, 84, initial_indent="   ", max_lines=2,
                                    subsequent_indent="   "))


if __name__ == "__main__":
    asyncio.run(loud())
