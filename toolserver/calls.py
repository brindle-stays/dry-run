"""A line for every call: which caller used which tool, and which copy answered."""
import functools
import inspect
import json

from toolserver import issuer

FILE = issuer.MADE / "calls.jsonl"
port = None


def noted(tool, caller):
    """The same tool, with a note in calls.jsonl. No values: they can be private."""
    @functools.wraps(tool)
    async def run(*values, **named):
        line = {"caller": caller(), "tool": tool.__name__, "copy": port}
        with open(FILE, "a", encoding="utf-8") as file:
            file.write(json.dumps(line) + "\n")
        result = await tool(*values, **named)
        return result if isinstance(result, str) else json.dumps(result)

    run.__signature__ = inspect.signature(tool).replace(return_annotation=str)
    run.__annotations__ = {**tool.__annotations__, "return": str}
    return run


def read():
    with open(FILE, encoding="utf-8") as file:
        return [json.loads(line) for line in file]
