"""Two made-up weeks of cases, always the same ones: python release/make_weeks.py

Nobody lived in them. A is release 39, B is a draft that answers shorter.
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from release.router import place  # noqa: E402

FILE = Path(__file__).parent / "weeks.jsonl"
OWNERS = {"Longshore Homes": 420, "Oakley Homes": 90, "Thorley Homes": 80,
          "Ruth Keller": 45, "all others": 765}  # cases a week
HELPED = {"A": 0.86, "B": 0.90}
RUTH = {"A": 0.88, "B": 0.62}  # her rules need the second sentence that B leaves out


def main():
    dice = random.Random(738)
    with open(FILE, "w", encoding="utf-8", newline="\n") as file:
        for week in (1, 2):
            for owner, count in OWNERS.items():
                for _ in range(count):
                    booking = f"BR-{dice.randint(1000, 99999)}"
                    group = "A" if place(booking + " shorter") < 50 else "B"
                    good = (RUTH if owner == "Ruth Keller" else HELPED)[group]
                    file.write(json.dumps({
                        "week": week, "booking": booking, "owner": owner,
                        "group": group, "helped": dice.random() < good}) + "\n")
    print(f"{FILE.name}: {2 * sum(OWNERS.values()):,} made-up cases")


if __name__ == "__main__":
    main()
