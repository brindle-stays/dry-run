"""The line in front of Claude: two lanes, fair shares, and an end."""
import asyncio
from collections import deque

import settings

LONGEST = {"guest": 600, "machine": 100}  # a longer line only makes answers late
MACHINE_TURN = 5                          # every fifth turn is kept for machines


class Line:
    """At most `at_once` messages are worked on. The others wait here."""

    def __init__(self, at_once):
        self.at_once = at_once
        self.busy = 0
        self.turns = 0
        self.lanes = {"guest": {}, "machine": {}}  # in each lane: owner -> tickets

    async def turn(self, message):
        """Wait for a turn. False, at once, when the lane is full."""
        lane = "machine" if settings.LANES and message["sender"] != "guest" else "guest"
        if self.waiting(lane) >= LONGEST[lane]:
            return False
        owner = message["owner"] if settings.LANES else "everybody"
        ticket = asyncio.get_running_loop().create_future()
        self.lanes[lane].setdefault(owner, deque()).append(ticket)
        self._let_in()
        await ticket
        return True

    def done(self):
        """One message is finished: the next one may come in."""
        self.busy -= 1
        self._let_in()

    def waiting(self, lane):
        return sum(len(tickets) for tickets in self.lanes[lane].values())

    def _let_in(self):
        while self.busy < self.at_once and (ticket := self._next()):
            self.busy += 1
            ticket.set_result(True)

    def _next(self):
        """People first, but machines keep their share, so they never starve."""
        self.turns += 1
        order = ["guest", "machine"]
        if self.turns % MACHINE_TURN == 0:
            order.reverse()
        for name in order:
            if self.lanes[name]:
                return self._next_owner(self.lanes[name])
        return None

    @staticmethod
    def _next_owner(lane):
        """The owners take turns, however many messages one of them has."""
        owner = next(iter(lane))
        tickets = lane.pop(owner)
        ticket = tickets.popleft()
        if tickets:
            lane[owner] = tickets  # back to the end of the round
        return ticket
