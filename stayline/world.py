"""What Stayline knows about homes and bookings. A made-up supplier, all in memory."""
import json
from calendar import monthrange
from datetime import date, timedelta
from pathlib import Path
from zlib import crc32

BOOKINGS = json.loads(
    (Path(__file__).parent / "bookings.json").read_text(encoding="utf-8"))
old_is_on = True  # Stayline switches the old interface off on 29 March 2027
holds, prices, damages, used_keys = {}, {}, [], {}


def reset():
    """Every test begins with the same world."""
    for kept in (holds, prices, damages, used_keys):
        kept.clear()


def is_free(home, day):
    return crc32(f"{home} {day}".encode()) % 3 > 0 and (home, day) not in holds


def free_nights(home, year, month):
    days = range(1, monthrange(year, month)[1] + 1)
    return [day for day in (date(year, month, number) for number in days)
            if is_free(home, day)]


def nights_of(booking):
    first = date.fromisoformat(booking["first"])
    return [first + timedelta(days=number) for number in range(booking["nights"])]


def hold(home, day, minutes):
    """Returns the number of the hold, or None when the night is taken."""
    if not is_free(home, day):
        return None
    holds[home, day] = minutes
    return f"H-{len(holds)}"


def state_of_cleaning(home):
    """0: not clean, 1: clean, 2: clean and checked by the caretaker."""
    return crc32(home.encode()) % 3
