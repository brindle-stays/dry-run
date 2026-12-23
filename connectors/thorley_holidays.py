"""The homes of Thorley Holidays, through Stayline."""
from stayline import new

CODES = {
    "Lower Bramble Cabin": "THO26-01",
    "Pepper House": "THO26-02",
    "Old Curlew Lodge": "THO26-03",
}
URGENT = ("heating", "power", "gas")


def get_booking(booking):
    found = new.get(f"/bookings/{booking}")
    home = next(name for name, code in CODES.items() if code == found["home"])
    dollars = (float(found["total"]["dollars"])
               + float(found["cleaning_fee"]["dollars"]))
    return {"booking": booking, "guest": found["guest"]["name"], "home": home,
            "first_night": found["nights"][0], "last_night": found["nights"][-1],
            "dollars": round(dollars, 2)}


def list_free_nights(home, month):
    nights, page = [], 1
    while page:
        found = new.get(f"/homes/{CODES[home]}/free", month=month, page=page)
        nights += found["nights"]
        page = found["next_page"]
    return nights


def hold_home(home, night):
    answer = new.post(f"/homes/{CODES[home]}/holds", key=f"hold {home} {night}",
                      night=night, seconds=15 * 60)
    return {"held": answer["held"]}


def change_price(home, night, dollars):
    new.post(f"/homes/{CODES[home]}/prices", key=f"price {home} {night} {dollars}",
             night=night, dollars=f"{dollars:.2f}")
    return {"changed": True}


def report_damage(home, text):
    urgent = any(word in text.lower() for word in URGENT)
    answer = new.post(f"/homes/{CODES[home]}/damages", key=f"damage {home} {text}",
                      text=text, urgent=urgent)
    return {"number": answer["id"], "urgent": urgent}


def cleaning_status(home):  # this owner wants the caretaker's check
    state = new.get(f"/homes/{CODES[home]}/cleaning")["state"]
    return {"ready": state in ("checked",)}
