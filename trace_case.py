"""One message through the Night Desk, with a span for every step: python trace_case.py

First start the viewer (python view.py) and the home finder (python home_finder.py).
--lose-number   forget to pass the number of the case on to the home finder
--words         put the words of guest and desk into the spans, too
"""
import asyncio
import sys

import ask
import ask_finder
import desk
import settings
import tracing


def set_up(lose_number=False):
    """The home finder and the helper take part, so there is more to follow."""
    ask_finder.pass_the_number_on = not lose_number
    settings.HOME_FINDER = settings.HELPER = True


def taken(flag):
    """Our own flags go no further: ask.py reads the rest."""
    if flag not in sys.argv:
        return False
    sys.argv.remove(flag)
    return True


async def main():
    lose, words = taken("--lose-number"), taken("--words")
    provider = tracing.start("night-desk")
    if not tracing.viewer_runs():
        print("The viewer isn't running (python view.py): spans go to a file only.")
    set_up(lose)
    if words:  # the SDK leaves them out unless somebody asks for them
        desk.claude = desk.claude.with_options(
            open_telemetry={"traces": {"content_mode": "content"}})
    await ask.main()
    provider.shutdown()  # sends what is still waiting


if __name__ == "__main__":
    asyncio.run(main())
