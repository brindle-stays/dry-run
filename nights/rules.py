"""Is tonight worse than usual? Two questions, for two ways to get worse."""
import statistics

WEEKS_4, WEEK = 28, 7
SPREADS = 2       # so far from the middle is no longer usual
ENOUGH = 14       # fewer nights than this don't show what is usual


def percent(night):
    return 100 * night["good"] / night["graded"]


def same_ruler(nights):
    """Only nights with tonight's model and tonight's judge can be compared with it."""
    now = nights[-1]["model"], nights[-1]["judge"]
    return [one for one in nights if (one["model"], one["judge"]) == now]


def usual(nights):
    """The middle and the spread of some nights."""
    shares = [percent(one) for one in nights]
    return statistics.mean(shares), statistics.stdev(shares)


def sudden(nights):
    """Tonight and last night, both against the four weeks before them.

    One low night is no alarm: in a normal month there is nearly always one.
    """
    known = same_ruler(nights)
    before = known[:-2][-WEEKS_4:]
    if len(before) < ENOUGH:
        return None
    middle, spread = usual(before)
    return all(percent(one) < middle - SPREADS * spread for one in known[-2:])


def slow(nights):
    """The last week against the first four weeks of this version, which don't move."""
    known = same_ruler(nights)
    if len(known) < WEEKS_4 + WEEK:
        return None
    middle, spread = usual(known[:WEEKS_4])
    week = statistics.mean(percent(one) for one in known[-WEEK:])
    return week < middle - SPREADS * spread / WEEK ** 0.5


def rings(rule, nights):
    """The nights on which this rule would have called somebody."""
    return [nights[end - 1]["night"] for end in range(1, len(nights) + 1)
            if rule(nights[:end])]
