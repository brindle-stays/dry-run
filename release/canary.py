"""Release 40 for a few bookings, and the watch: python release/canary.py --share 5

The night and its messages are made up, with a fixed seed, and the clock jumps. The
answers are real ones, recorded from both releases for ten kinds of messages.
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import clock  # noqa: E402
import dice  # noqa: E402
import fast_time  # noqa: E402
from release import router, traffic, watch  # noqa: E402
from tests import gate, report  # noqa: E402

CASES = json.loads((Path(report.__file__).parent / "cases.json")
                   .read_text(encoding="utf-8"))
TEXTS = {case["id"]: case["text"] for case in CASES}
RECORDED = {39: gate.by_case(report.load("sonnet-5-6")),
            40: gate.by_case(report.load("release-40"))}
KINDS = sorted(RECORDED[40])


def pick(things):
    return things[int(dice.between(0, len(things)))]


def tell(words):
    print(f"{traffic.clock_time(clock.now())}  {words}")


async def guests(log):
    """A guest writes, and the router says which release answers."""
    while True:
        await clock.pause(traffic.pause(clock.now()))
        if clock.now() > traffic.NIGHT:
            return
        booking, kind = f"BR-{int(dice.between(1000, 9999))}", pick(KINDS)
        release = router.release_for(booking)
        one = pick(RECORDED[release][kind])
        log.append({"booking": booking, "release": release, "at": clock.now(),
                    "bad": watch.look(one, TEXTS[kind])})


async def watching(log):
    """Once a minute. The rule decides, and nobody has to be woken for it."""
    while clock.now() < traffic.NIGHT:
        await clock.pause(60)
        bad = [one for one in log if one["release"] == 40 and one["bad"]]
        if router.read()["share"] and watch.must_go_back(bad):
            router.turn(0)
            tell(f"{bad[0]['booking']} got {bad[0]['bad']}: back to release 39")


async def play(asked):
    log = []
    tell(f"release 40 gets {asked.share} % of the bookings")
    await asyncio.gather(guests(log), *([] if asked.blind else [watching(log)]))
    new = [one for one in log if one["release"] == 40]
    tell(f"{len(new)} of {len(log)} answers came from release 40, "
         f"{sum(bool(one['bad']) for one in new)} of them bad")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--share", type=int, default=5)
    parser.add_argument("--blind", action="store_true", help="nobody watches")
    asked = parser.parse_args()
    dice.seed(3)
    router.turn(asked.share)
    fast_time.run(play(asked))
    router.turn(0)
