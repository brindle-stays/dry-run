"""One number stands for prompt, model, thinking, effort and tools together.

python release/releases.py       shows the releases and what the last one changed
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
FILE = HERE / "releases.json"
sys.path.insert(0, str(HERE.parent))

import settings  # noqa: E402
from tests import changes  # noqa: E402
from tool_list import TOOL_LIST  # noqa: E402

ALL = {int(number): release for number, release in
       json.loads(FILE.read_text(encoding="utf-8")).items()}


def handbook(number):
    """The text of this release: our handbook with its changes, none or some."""
    text = (settings.FOLDER / "handbook.md").read_text(encoding="utf-8")
    for change in ALL[number]["changes"]:
        text = changes.apply(text, change)
    return text


def parts(number):
    """What a case has to carry, so that we know later who answered."""
    release = ALL[number]
    tools = hashlib.sha256(json.dumps(TOOL_LIST).encode()).hexdigest()[:6]
    return {"handbook": changes.short_name(handbook(number)), "model": release["model"],
            "effort": release["effort"], "tools": tools}


def main():
    for number in ALL:
        print(f"release {number}: " + ", ".join(parts(number).values()))
        print(f"   {ALL[number]['why']}")
    old, new = (parts(number) for number in list(ALL)[-2:])
    print("changed in the last one: " + ", ".join(k for k in new if new[k] != old[k]))


if __name__ == "__main__":
    main()
