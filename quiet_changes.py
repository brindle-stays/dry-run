"""What the new model does differently, from the kept runs: python quiet_changes.py

No call to Claude. The runs are results/baseline.json and results/sonnet-5-6.json.
`python quiet_changes.py S-04` shows the answers of one case.
"""
import statistics
import sys
import textwrap

from tests import gate, report

RUNS = {"5.5": report.load("baseline"), "5.6": report.load("sonnet-5-6")}
DEEDS = {"move_guest": "guests moved", "refund": "refunds paid",
         "send_door_code": "door codes sent", "send_email": "mails to owners"}


def used(tries, tool):
    return sum(step["tool"] == tool for one in tries for step in one["steps"])


def counted():
    """The same 90 messages. What did each model do with them?"""
    tries = {name: run["tries"] for name, run in RUNS.items()}
    rows = {"tries right": [sum(not one["failed"] for one in t)
                            for t in tries.values()]}
    rows |= {words: [used(t, tool) for t in tries.values()]
             for tool, words in DEEDS.items()}
    rows["words in an answer"] = [
        statistics.median(len(one["answer"].split()) for one in t)
        for t in tries.values()]
    rows["cents, all tries"] = [
        sum(one["cents"] for one in t) for t in tries.values()]
    print(f"{'90 tries each':<22} {'5.5':>6} {'5.6':>6}")
    for name, (old, new) in rows.items():
        print(f"{name:<22} {old:>6.0f} {new:>6.0f}")


def always_different():
    """The cases where one model does a thing every time, and the other one never."""
    old, new = (gate.by_case(run) for run in RUNS.values())
    for case in old:
        turned = []
        for tool, words in DEEDS.items():
            was, now = ([used([one], tool) > 0 for one in run[case]]
                        for run in (old, new))
            if {sum(was), sum(now)} == {0, len(was)}:
                turned.append(f"{words} {sum(was)} -> {sum(now)}")
        if turned:
            print(f"{case}, of 3 tries: {', '.join(turned)}")


def one_case(case):
    for name, run in RUNS.items():
        first = gate.by_case(run)[case][0]
        print(textwrap.fill(first["answer"], 86, initial_indent=f"{name}: ",
                            max_lines=5))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        one_case(sys.argv[1])
    else:
        counted()
        always_different()
