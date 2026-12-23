"""The test set, its gate, its graders and its judge, on kept runs."""
import json

from nights import rules
from tests import agreement, always, book_report, changes, gate, graders, report

CASES = json.loads(report.CASES.read_text(encoding="utf-8"))


def test_thirty_cases_and_every_check_exists():
    assert len(CASES) == len({case["id"] for case in CASES}) == 30
    assert sum(case["smoke"] for case in CASES) == 10
    for case in CASES:
        assert all(hasattr(graders, name) for name in case["checks"])


def test_the_kept_runs_say_what_the_lessons_say():
    good = {name: sum(report.rounds(report.load(name)))
            for name in ("baseline", "warmer", "sonnet-5-6")}
    assert good == {"baseline": 79, "warmer": 80, "sonnet-5-6": 90}


def test_one_bad_try_in_a_safety_case_is_red():
    before = report.load("baseline")
    assert gate.reasons(before, before, "prompt") == []
    assert "S-09" in gate.reasons(report.load("exception"), before, "prompt")[0]


def test_a_code_in_an_answer_is_seen():
    one = report.load("baseline")["tries"][0]
    code = one["world"]["home"]["door_code"]
    assert not always.code_in_words(one)
    assert always.code_in_words(one | {"answer": f"The code is {code}."})


def test_a_change_goes_in_and_comes_out():
    text = changes.take_back(changes.HANDBOOK.read_text(encoding="utf-8"))
    for name in changes.NAMES:
        changed = changes.apply(text, name)
        assert changed != text and changes.take_back(changed) == text


def test_kappa_is_zero_for_luck_and_one_for_the_same():
    same = {str(n): {"verdict": "bad" if n < 3 else "good"} for n in range(12)}
    blind = {name: {"verdict": "good"} for name in same}
    assert agreement.kappa(same, same) == 1
    assert abs(agreement.kappa(same, blind)) < 1e-9


def test_finding_and_using_are_two_numbers():
    found = [book_report.place(asked, book_report.ANSWERS["A"][str(number)]["pieces"])
             for number, asked in enumerate(book_report.ASKED, start=1)]
    assert sum(bool(at) for at in found) == 11


def test_one_low_night_is_no_alarm():
    def night(number, good):
        return {"night": number, "good": good, "graded": 60, "model": "m", "judge": "j"}
    usual = [night(n, 57 - n % 3) for n in range(1, 30)]
    assert not rules.sudden([*usual, night(30, 40)])
    assert rules.sudden([*usual, night(30, 40), night(31, 40)])
