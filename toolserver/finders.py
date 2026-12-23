"""find_home as it was, find_home changed under its old name, and both side by side."""
from toolserver import lists

OLD = ("The nearest homes that are free on a night, six at a time. For the next six, "
       "give back `list` and `shown`.")
NEW = ("The nearest homes that are free on a night, with the distance by road in "
       "kilometers and the number of steps at the door. Use this one for every new "
       "search. find_home is older and stays only until its last caller has moved.")
NAMES = ("old", "renamed", "beside")
ROAD, KILOMETERS = 1.3, 1.609  # a road is longer than a straight line


def chosen(name, caller):
    """Tool and description, for one of the three states of lesson 07-02."""

    async def find_home(night: str = "", near: str = "", needs: list[str] = [],
                        list: str = "", shown: int = 0):
        if list:
            return lists.more(caller(), list, shown)
        return lists.first(caller(), night, near, needs)

    async def find_home_2(night: str, near: str, needs: list[str]):
        found = lists.first(caller(), night, near, needs)
        return found if "error" in found else {"homes": in_kilometers(found["homes"])}

    if name == "renamed":  # the new shape under the old name: this is what breaks
        find_home_2.__name__ = "find_home"
        return [(find_home_2, NEW.partition(" Use this")[0])]
    return [(find_home, OLD)] + ([(find_home_2, NEW)] if name == "beside" else [])


def in_kilometers(homes):
    return [{key: home[key] for key in home if key != "miles"}
            | {"kilometers": round(home["miles"] * ROAD * KILOMETERS, 1)}
            for home in homes]
