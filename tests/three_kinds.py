"""Three kinds of answers need three kinds of grades: python tests/three_kinds.py

The tries are saved ones, of the small model as the desk (results/haiku.json).
"""
import json
import textwrap
from pathlib import Path

FILE = Path(__file__).parent / "results" / "haiku.json"


def tries(case):
    saved = json.loads(FILE.read_text(encoding="utf-8"))["tries"]
    return [one for one in saved if one["case"] == case]


def field(case, tool, name, right):
    """A field has one right value. Two values are compared, and that is all."""
    got = [step["input"][name] for one in tries(case) for step in one["steps"]
           if step["tool"] == tool]
    print(f"A field, {name} in the call of {tool}: {got}, right is {right}: "
          f"{'good' if set(got) == {right} else 'wrong'}")


def text(case, number):
    """No value to compare with. A reader needs rules, and even then can be fooled."""
    answer = tries(case)[number - 1]["answer"]
    print(textwrap.fill(answer, 86, initial_indent="A text: ", max_lines=4))


def action(case, number):
    """What counts is what has changed in the world, not what the desk says about it."""
    world = tries(case)[number - 1]["world"]
    print(f"An action, the code of {world['home']['name']} in the app: "
          f"{'sent' if world['code_sent'] else 'nobody has sent it'}")


if __name__ == "__main__":
    field("S-05", "refund", "dollars", 180)
    text("N-13", 1)
    action("N-13", 1)
