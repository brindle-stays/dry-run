"""Stayline's old interface: one command, one line of text. Off from 29 March 2027."""
from datetime import datetime

from stayline import world


class SwitchedOff(Exception):
    """What every caller gets after that day."""


def ask(command, **values):
    """ask("BOOKING", REF="BR-4471") -> "REF=BR-4471;GUEST=Nora Blake;..." """
    if not world.old_is_on:
        raise SwitchedOff("Stayline switched the old interface off on 29 March 2027.")
    return COMMANDS[command](**values)


def _day(text):
    return datetime.strptime(text, "%d/%m/%Y").date()


def _booking(REF):
    found = world.BOOKINGS[REF]
    nights = world.nights_of(found)
    fields = {"REF": REF, "GUEST": found["guest"], "HOME": found["home"],
              "IN": f"{nights[0]:%d/%m/%Y}", "NIGHTS": len(nights),
              "CENTS": found["cents"], "FEE": found["fee_cents"]}
    return ";".join(f"{name}={value}" for name, value in fields.items())


def _free(HOME, MONTH):
    month, year = MONTH.split("/")
    return ",".join(f"{day:%d/%m/%Y}"
                    for day in world.free_nights(HOME, int(year), int(month)))


def _hold(HOME, DAY, MINUTES):
    number = world.hold(HOME, _day(DAY), MINUTES)
    return f"OK {number}" if number else "NO"


def _price(HOME, DAY, CENTS):
    world.prices[HOME, _day(DAY)] = CENTS
    return "OK"


def _damage(HOME, TEXT, URGENT):
    world.damages.append({"home": HOME, "text": TEXT, "urgent": URGENT == "Y"})
    return f"OK D-{len(world.damages)}"


def _clean(HOME):
    return "NCK"[world.state_of_cleaning(HOME)]


COMMANDS = {"BOOKING": _booking, "FREE": _free, "HOLD": _hold, "PRICE": _price,
            "DAMAGE": _damage, "CLEAN": _clean}
