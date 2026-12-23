"""Which release answers this booking? The booking number decides, never the moment.

python release/router.py 5       5 % of all bookings get the next release
python release/router.py back    everybody gets the live one, from the next case on
"""
import hashlib
import json
import sys
from pathlib import Path

SWITCH = Path(__file__).parent / "switch.json"


def place(booking):
    """A number from 0 to 99, always the same one for this booking."""
    return int(hashlib.sha256(booking.encode("utf-8")).hexdigest(), 16) % 100


def release_for(booking):
    """Read for every new case, so the switch works without a new start."""
    now = read()
    return now["next"] if place(booking) < now["share"] else now["live"]


def read():
    return json.loads(SWITCH.read_text(encoding="utf-8"))


def turn(share):
    SWITCH.write_text(json.dumps(read() | {"share": share}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        turn(0 if sys.argv[1] == "back" else int(sys.argv[1]))
    now = read()
    print(f"release {now['live']} is live, release {now['next']} gets {now['share']} %")
