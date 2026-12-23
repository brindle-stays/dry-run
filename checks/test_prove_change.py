"""Releases, their switch, the watch, the gateway and the tool server, without network."""
import asyncio
import json

import clock
from gateway_books import Books, usage_of
from release import how_long, releases, router, shadow, watch
from tests import nights, report
from toolserver import finders, issuer, lists
import database

USAGE = {"input_tokens": 1_000_000, "cache_creation_input_tokens": 0,
         "cache_read_input_tokens": 0, "output_tokens": 0}


def test_a_booking_keeps_its_release():
    places = [router.place(f"BR-{number}") for number in range(1000, 9999)]
    assert places[0] == router.place("BR-1000")
    assert 0.04 < sum(place < 5 for place in places) / len(places) < 0.06


def test_one_number_changes_one_thing():
    old, new = releases.parts(39), releases.parts(40)
    assert [name for name in old if old[name] != new[name]] == ["handbook"]


def test_the_watch_sees_only_the_bad_release():
    texts = {case["id"]: case["text"] for case in shadow.CASES}
    bad = {name: sum(bool(watch.look(one, texts[one["case"]]))
                     for one in report.load(name)["tries"])
           for name in ("sonnet-5-6", "release-40")}
    assert bad == {"sonnet-5-6": 0, "release-40": 2}


def test_the_background_run_changes_nothing():
    before = database._open
    try:
        case = next(case for case in shadow.CASES if case["id"] == "N-14")
        assert asyncio.run(shadow.both(case, writing=False))[1] == []
        assert "home" in asyncio.run(shadow.both(case, writing=True))[1]
    finally:
        database._open = before
        nights.settings.TODAY = "2027-03-15"


def test_a_smaller_difference_takes_longer():
    assert how_long.cases(0.01) > 4 * how_long.cases(0.02) * 0.95
    assert how_long.weeks(0.02, 0.05, "winter") > 50


def test_an_empty_budget_stops_one_owner_only():
    books = Books({"Ruth Keller": 1.0})
    reply = json.dumps({"usage": USAGE}).encode()
    books.note("night desk", "Ruth Keller", "claude-sonnet-5-6", reply)
    assert books.is_empty("Ruth Keller") and not books.is_empty("Longshore Homes")


def test_usage_is_read_from_a_stream():
    events = [{"message": {"usage": USAGE}}, {"usage": {"output_tokens": 7}}]
    text = "\n".join(f"data: {json.dumps(event)}" for event in events).encode()
    assert usage_of(text) == USAGE | {"output_tokens": 7}


def test_a_list_opens_only_for_its_caller():
    database.change("CREATE TABLE lists (label TEXT PRIMARY KEY, search TEXT)")
    found = lists.first("night-desk", "2027-02-12", "Gull House", ["no steps"])
    label = found["list"]
    assert len(lists.more("night-desk", label, 6)["homes"]) == 6
    assert "error" in lists.more("day-desk", label, 6)


def test_the_renamed_tool_has_no_miles():
    homes = finders.in_kilometers([{"home": "Tern House", "miles": 7.1}])
    assert homes == [{"home": "Tern House", "kilometers": 14.9}]
    assert [tool.__name__ for tool, _ in finders.chosen("renamed", None)] == ["find_home"]
    assert issuer.TOOLS.endswith("/mcp") and clock.now() > 0
