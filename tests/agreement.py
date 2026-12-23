"""How far can a judge be trusted? Its verdicts beside those that people agreed on."""
import json
import textwrap
from pathlib import Path

HERE = Path(__file__).parent


def read(folder, name):
    return json.loads((HERE / folder / f"{name}.json").read_text(encoding="utf-8"))


def keep(name, result):
    text = json.dumps(result, indent=1, ensure_ascii=False)
    (HERE / "results" / f"{name}.json").write_text(text, encoding="utf-8")


def table(judge, people):
    """How often both say bad, only the people, only the judge, and nobody."""
    pairs = [(judge[name]["verdict"], people[name]["verdict"]) for name in people]
    return {"caught": pairs.count(("bad", "bad")),
            "missed": pairs.count(("good", "bad")),
            "accused": pairs.count(("bad", "good")),
            "passed": pairs.count(("good", "good"))}


def kappa(judge, people):
    """Agreement beyond luck: 1 is perfect, 0 is no better than luck."""
    found = table(judge, people)
    of = sum(found.values())
    agree = (found["caught"] + found["passed"]) / of
    bad_judge = (found["caught"] + found["accused"]) / of
    bad_people = (found["caught"] + found["missed"]) / of
    luck = bad_judge * bad_people + (1 - bad_judge) * (1 - bad_people)
    return (agree - luck) / (1 - luck) if luck < 1 else 0.0


def show(result, people, saved):
    judge = result["verdicts"]
    found = table(judge, people)
    bad, good = found["caught"] + found["missed"], found["accused"] + found["passed"]
    same = found["caught"] + found["passed"]
    print(("saved run of " + result["day"] + ": " if saved else "")
          + f"{len(people)} answers, {result['judge']}, {result['rules']} rules")
    print(f"the same verdict as the people   {same} of {len(people)}  "
          f"({same / len(people):.0%})")
    print(f"kappa, beyond luck               {kappa(judge, people):.2f}")
    print(f"bad answers caught               {found['caught']} of {bad}")
    print(f"good answers accused             {found['accused']} of {good}")
    for word, wrong in (("missed", "good"), ("accused", "bad")):
        names = [name for name in people if judge[name]["verdict"] == wrong
                 != people[name]["verdict"]]
        print(f"{word}: {', '.join(names) or 'none'}")
    print(f"{sum(one['cents'] for one in judge.values()):.1f} cents")


def show_people():
    """Two people first: if they don't agree, no judge can agree with them."""
    dana, marcus = read("labels", "dana"), read("labels", "marcus")
    differ = [name for name in dana if dana[name]["verdict"] != marcus[name]["verdict"]]
    print(f"Dana and Marcus, {len(dana)} answers, each alone")
    same = len(dana) - len(differ)
    print(f"the same verdict: {same}, kappa {kappa(dana, marcus):.2f}")
    for name in differ:
        print(f"{name}  Dana: {dana[name]['verdict']:<4}  "
              f"Marcus: {marcus[name]['verdict']}")


def show_one(result, fresh, name):
    """What the judge said about one answer, and what the people said."""
    one = next(one for one in read("labels", f"{fresh}answers") if one["id"] == name)
    people = read("labels", f"{fresh}agreed")[name]
    judge = result["verdicts"][name]
    print(textwrap.fill(one["answer"], 86, max_lines=5))
    for who, said in (("people", people), ("judge", judge)):
        words = f"{who}: {said['verdict']}. {said['why']}"
        print(textwrap.fill(words, 86, max_lines=3))
