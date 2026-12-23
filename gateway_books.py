"""Who used how much: a budget for each owner, and a line for each request."""
import json

import prices


class Books:
    def __init__(self, budgets):
        self.budgets, self.spent = budgets, {}

    def is_empty(self, owner):
        """No budget written down means no limit. That is our choice."""
        return self.spent.get(owner, 0) >= self.budgets.get(owner, float("inf"))

    def note(self, program, owner, model, reply):
        """No words of the guest in the log, only who, what and how much."""
        usage = usage_of(reply)
        dollars = prices.cents(model, usage) / 100 if usage else 0
        self.spent[owner] = self.spent.get(owner, 0) + dollars
        tokens = prices.tokens_in(usage) if usage else 0
        return (f"{program} for {owner}: {model}, {tokens:,} in, "
                f"{usage.get('output_tokens', 0):,} out, {dollars * 100:.2f} cents")


def usage_of(reply):
    """From a whole reply, or from the last events of a stream."""
    if reply[:1] == b"{":
        return json.loads(reply).get("usage", {})
    usage = {}
    for line in reply.splitlines():
        if line.startswith(b"data: "):
            event = json.loads(line[6:])
            usage |= event.get("message", event).get("usage") or {}
    return usage
