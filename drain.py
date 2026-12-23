"""Change the model while cases are open: python drain.py

A made-up normal night with a fixed seed, on the virtual clock. No call to Claude.
A case begins with one message, and the guest may write again up to 40 minutes later.
"""
import dice
from release import traffic
from release.traffic import clock_time

SWITCH = 90 * 60           # half past eleven: from here on, new cases get the new model
PATIENCE = 60 * 60         # an old case that is still open then starts again


def night(seed=5):
    """Cases as (begin, end, messages): the guests write again after 2 to 40 minutes."""
    dice.seed(seed)
    now, cases = 0.0, []
    while now < 5 * 3600:
        now += traffic.pause(now) * 2  # half of all messages begin a new case
        times = [now]
        while dice.happens(0.5):
            times.append(times[-1] + dice.between(2 * 60, 40 * 60))
        cases.append(times)
    return cases


def model_for(times, moment):
    """The model stands in the case from its first message, and stays there."""
    if times[0] >= SWITCH or moment >= SWITCH + PATIENCE:
        return "5.6"
    return "5.5"


def main():
    cases = night()
    print("time   open on 5.5  open on 5.6  5.5 answered since the last line")
    for moment in range(SWITCH - 15 * 60, SWITCH + PATIENCE + 1, 15 * 60):
        still = [times for times in cases if times[0] <= moment < times[-1]]
        old = sum(model_for(times, moment) == "5.5" for times in still)
        done = sum(moment - 15 * 60 < at <= moment and model_for(times, at) == "5.5"
                   for times in cases for at in times)
        print(f"{clock_time(moment)} {old:>12} {len(still) - old:>12} {done:>12}")
    end = SWITCH + PATIENCE
    again = [times for times in cases if times[0] < SWITCH and times[-1] >= end]
    print(f"{len(again)} cases were still open an hour after the change. "
          "They began again from their record")


if __name__ == "__main__":
    main()
