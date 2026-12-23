"""The place in a long list. find_home shows six homes and gives a label for more.

The label is the only memory between two calls, and the caller carries it.
"""
import json
import uuid

import database
import homes

SIX = 6
in_this_process = {}  # the wrong place, with --forget: the other copy can't see it
forget = False


def first(caller, night, near, needs):
    label = f"L-{uuid.uuid4().hex[:8]}"
    keep(label, {"caller": caller, "night": night, "near": near, "needs": needs})
    return page(label, 0, night, near, needs)


def more(caller, label, after):
    """The next six. A label isn't a key: it works only for the caller who got it."""
    known = look_up(label)
    if not known or known["caller"] != caller:
        return {"error": f"There is no list {label}."}
    return page(label, after, known["night"], known["near"], known["needs"])


def page(label, after, night, near, needs):
    homes.SHOWN = after + SIX
    found = homes.find(night, near, needs)
    if "error" in found:
        return found
    return {"homes": found["homes"][after:], "list": label, "shown": after + SIX}


def keep(label, search):
    if forget:
        in_this_process[label] = search
    else:
        database.change("INSERT INTO lists VALUES (?, ?)", label, json.dumps(search))


def look_up(label):
    if forget:
        return in_this_process.get(label)
    found = database.rows("SELECT search FROM lists WHERE label = ?", label)
    return json.loads(found[0]["search"]) if found else None
