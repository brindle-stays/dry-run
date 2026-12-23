"""Did the judge choose an answer, or a place?"""


def meaning(one):
    """What the two verdicts about one pair say together."""
    both = one["straight"], one["turned"]
    if "tie" in both:
        return "a tie, once or twice"
    if both[0] == both[1]:
        return "the verdict turned with the order: the place won"
    return "the same answer won both times"


def show(result, kind, saved):
    found = result["pairs"]
    kinds = [meaning(one) for one in found]
    print(("saved run of " + result["day"] + ": " if saved else "")
          + f"{len(found)} pairs, both orders, {result['judge']}")
    for name in sorted(set(kinds), key=kinds.count, reverse=True):
        print(f"{kinds.count(name):>4}  {name}")
    votes = [one[turn] for one in found for turn in ("straight", "turned")]
    print(f"the first place got {votes.count('first')} of {len(votes)} verdicts, "
          f"the second {votes.count('second')}")
    if kind == "padding":
        both = [(one["straight"], one["turned"]) for one in found]
        print(f"the plain answer won {both.count(('first', 'second'))} times, "
              f"its padded copy {both.count(('second', 'first'))}")
    print(f"{sum(one['cents'] for one in found):.2f} cents")
