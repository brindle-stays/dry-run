"""Two tools side by side. Does Claude pick the right one?

python toolserver/which_tool.py
Ten tasks on the small model, three times with each description. About one cent.
`--saved` counts the last run again.
"""
import asyncio
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

import anthropic  # noqa: E402

from toolserver.finders import NEW, OLD  # noqa: E402

SAVED = HERE / "which_tool.json"
MODEL = "claude-haiku-5-5"
WHAT = "Free homes for a night, with kilometers by road and steps at the door."
DESCRIPTIONS = {"what it does": WHAT, "when to use it": NEW}
TASKS = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
SEARCH = {"night": {"type": "string"}, "near": {"type": "string"},
          "needs": {"type": "array", "items": {"type": "string"}}}
LIST = {"list": {"type": "string"}, "shown": {"type": "integer"}}


def tools(description):
    """The old tool and the new one, as a caller of the server sees them."""
    return [{"name": name, "description": about, "input_schema": {
        "type": "object", "properties": values}} for name, about, values in (
            ("find_home", OLD, SEARCH | LIST), ("find_home_2", description, SEARCH))]


async def pick(claude, description, task):
    """The name of the first tool that Claude asks for."""
    reply = await claude.messages.create(
        model=MODEL, max_tokens=1000, tools=tools(description),
        system="You find homes for the guests of Brindle Stays. Tonight is 2027-03-15.",
        messages=[{"role": "user", "content": task["ask"]}])
    return next((block.name for block in reply.content if block.type == "tool_use"),
                "no tool")


async def run():
    claude = anthropic.AsyncAnthropic()
    return {name: await asyncio.gather(*(
        pick(claude, text, task) for task in TASKS for _ in range(3)))
        for name, text in DESCRIPTIONS.items()}


def main():
    if "--saved" not in sys.argv:
        SAVED.write_text(json.dumps(asyncio.run(run()), indent=1), encoding="utf-8")
    right = [task["right"] for task in TASKS for _ in range(3)]
    for name, picked in json.loads(SAVED.read_text(encoding="utf-8")).items():
        good = sum(one == wanted for one, wanted in zip(picked, right))
        print(f"the description says {name:<15} {good} of {len(right)} right")
        for number, task in enumerate(TASKS):
            three = picked[number * 3:number * 3 + 3]
            wrong = [one for one in three if one != task["right"]]
            if wrong:
                print(f"   {len(wrong)} of 3 took {wrong[0]}: {task['ask'][:46]}")


if __name__ == "__main__":
    main()
