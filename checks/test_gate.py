"""The approval: which refund waits, and what each answer does. No Claude is asked."""
import asyncio
import tempfile
from pathlib import Path

if __name__ == "__main__":
    import sys
    sys.path[:0] = [str(Path(__file__).parents[1])]

import database
import settings
from rebooking import card, events, gate


def ask(dollars, time="22:40"):
    """What the lock says to a refund of this size."""
    gate.time = time
    call = {"tool_input": {"booking": "BR-4471", "dollars": dollars, "reason": "test"}}
    said = asyncio.run(gate.gate(call, "id", None))["hookSpecificOutput"]
    return said["permissionDecision"]


def prepare(folder):
    settings.TODAY = "2027-02-12"
    card.FILE, events.FILE = Path(folder) / "card.json", Path(folder) / "events.jsonl"
    database.use(database.copy())
    database.change("INSERT INTO payments VALUES (?, 180, 'lost night', ?, 'key')",
                    "BR-4471", settings.TODAY)


def test_the_limit_counts_what_was_paid_before():
    with tempfile.TemporaryDirectory() as folder:
        prepare(folder)
        assert ask(20) == "allow"  # 200 in all
        assert ask(60) == "defer"  # 240 in all


def test_the_three_answers():
    with tempfile.TemporaryDirectory() as folder:
        prepare(folder)
        assert ask(60) == "defer"
        assert ask(60, "07:12") == "defer"  # still time
        assert ask(60, "07:40") == "deny"   # too late: no
        card.answer("no", "Dana Okafor")
        assert ask(60, "07:12") == "deny"
        card.answer("yes", "Dana Okafor")
        assert ask(60, "07:12") == "allow"


def test_a_new_limit_holds_whatever_claude_thinks():
    """A rule in the talk is read. A rule in the lock is kept."""
    with tempfile.TemporaryDirectory() as folder:
        prepare(folder)
        database.change("DELETE FROM payments WHERE booking = 'BR-4471'")
        gate.ALONE, before = 100, gate.ALONE
        answers = ask(100), ask(180)
        gate.ALONE = before
        assert answers == ("allow", "defer")


def test_a_yes_is_good_for_this_question_only():
    with tempfile.TemporaryDirectory() as folder:
        prepare(folder)
        ask(60)
        card.answer("yes", "Dana Okafor")
        assert ask(600, "07:12") == "defer"


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok ", name.removeprefix("test_").replace("_", " "))
