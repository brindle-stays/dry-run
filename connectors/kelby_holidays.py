"""The homes of Kelby Holidays, through Stayline."""
from datetime import datetime, timedelta

from stayline import old

CODES = {
    "Marigold Hall": "KEL14-01",
    "Upper Pepper Barn": "KEL14-02",
    "Little Rowan House": "KEL14-03",
}
URGENT = ("heating", "power", "gas")


def _day(night):
    return datetime.strptime(night, "%Y-%m-%d").strftime("%d/%m/%Y")


def _night(day):
    return datetime.strptime(day, "%d/%m/%Y").strftime("%Y-%m-%d")


def get_booking(booking):
    line = old.ask("BOOKING", REF=booking)
    found = dict(part.split("=") for part in line.split(";"))
    first = datetime.strptime(found["IN"], "%d/%m/%Y")
    last = first + timedelta(days=int(found["NIGHTS"]) - 1)
    home = next(name for name, code in CODES.items() if code == found["HOME"])
    dollars = int(found["CENTS"]) / 100 + int(found["FEE"]) / 100
    return {"booking": booking, "guest": found["GUEST"], "home": home,
            "first_night": f"{first:%Y-%m-%d}", "last_night": f"{last:%Y-%m-%d}",
            "dollars": round(dollars, 2)}


def list_free_nights(home, month):
    year, number = month.split("-")
    days = old.ask("FREE", HOME=CODES[home], MONTH=f"{number}/{year}")
    return [_night(day) for day in days.split(",") if day]


def hold_home(home, night):
    answer = old.ask("HOLD", HOME=CODES[home], DAY=_day(night), MINUTES=15)
    return {"held": answer.startswith("OK")}


def change_price(home, night, dollars):
    cents = round(dollars * 100)
    old.ask("PRICE", HOME=CODES[home], DAY=_day(night), CENTS=cents)
    return {"changed": True}


def report_damage(home, text):
    urgent = any(word in text.lower() for word in URGENT)
    answer = old.ask("DAMAGE", HOME=CODES[home], TEXT=text,
                     URGENT="Y" if urgent else "N")
    return {"number": answer.split()[1], "urgent": urgent}


def cleaning_status(home):  # this owner wants the caretaker's check
    return {"ready": old.ask("CLEAN", HOME=CODES[home]) in ("K",)}
