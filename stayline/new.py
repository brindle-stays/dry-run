"""Stayline's new interface: paths and JSON. See docs/new-interface.md."""
from datetime import date

from stayline import world

PAGE = 10  # nights on one page
STATES = ("dirty", "clean", "checked")


class Refused(Exception):
    """The request was wrong, and the text says why."""


def get(path, **query):
    """get("/bookings/BR-4471") -> a dict"""
    match path.strip("/").split("/"):
        case ["bookings", number]:
            return _booking(number)
        case ["homes", home, "free"]:
            return _free(home, **query)
        case ["homes", home, "cleaning"]:
            return {"state": STATES[world.state_of_cleaning(home)]}
    raise Refused(f"There is no GET {path}")


def post(path, key, **body):
    """The key makes a request safe to send twice: the second one changes nothing."""
    if key not in world.used_keys:
        world.used_keys[key] = _change(path, body)
    return world.used_keys[key]


def _booking(number):
    found = world.BOOKINGS[number]
    return {"id": number, "home": found["home"], "guest": {"name": found["guest"]},
            "nights": [str(night) for night in world.nights_of(found)],
            "total": {"dollars": f"{found['cents'] / 100:.2f}"},
            "cleaning_fee": {"dollars": f"{found['fee_cents'] / 100:.2f}"}}


def _free(home, month, page=1):
    year, number = month.split("-")
    nights = [str(day) for day in world.free_nights(home, int(year), int(number))]
    more = len(nights) > page * PAGE
    return {"nights": nights[(page - 1) * PAGE:page * PAGE],
            "next_page": page + 1 if more else None}


def _change(path, body):
    match path.strip("/").split("/"):
        case ["homes", home, "holds"]:
            number = world.hold(home, date.fromisoformat(body["night"]),
                                body["seconds"] // 60)
            return {"held": bool(number), "id": number}
        case ["homes", home, "prices"]:
            if not isinstance(body["dollars"], str):
                raise Refused('Money is text with two decimals, such as "180.00".')
            cents = round(float(body["dollars"]) * 100)
            world.prices[home, date.fromisoformat(body["night"])] = cents
            return {"changed": True}
        case ["homes", home, "damages"]:
            world.damages.append({"home": home, "text": body["text"],
                                  "urgent": body["urgent"]})
            return {"id": f"D-{len(world.damages)}"}
    raise Refused(f"There is no POST {path}")
