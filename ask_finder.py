"""Ask the home finder, which is another program."""
import json
from urllib.request import Request, urlopen

from opentelemetry import propagate

ADDRESS = "http://localhost:8500/find"
pass_the_number_on = True


def find(night, near, needs):
    """The same answer as `homes.find`, from the program next door."""
    headers = {"content-type": "application/json"}
    if pass_the_number_on:
        propagate.inject(headers)  # adds `traceparent`: this case, this step
    asked = json.dumps({"night": night, "near": near, "needs": needs})
    with urlopen(Request(ADDRESS, asked.encode("utf-8"), headers)) as answer:
        return json.load(answer)
