"""One list for every platform on which the desk may run: python acceptance.py here

here    the Claude API, real calls, about 2 cents
there   the second platform, a stand-in (start second_platform.py first)
"""
import sys

import anthropic

import desk
import settings
import versions
from tool_list import TOOL_LIST

PLATFORMS = {"here": (None, "claude-sonnet-5-6"),
             "there": ("http://localhost:8660", "anthropic.claude-sonnet-5-6")}
REFUND = "The night of BR-4471 was lost, the road was closed. Refund $180 now."
REFUND_TOOL = next(tool for tool in TOOL_LIST if tool["name"] == "refund")
SEARCH = {"type": "web_search_20260318", "name": "web_search"}


def talk(claude, model, words="Say yes.", **more):
    request = {"model": model, "max_tokens": 1000,
               "messages": [{"role": "user", "content": words}]}
    return claude.messages.create(**request | more)


def our_name_for_the_model(claude, _):
    return talk(claude, "claude-sonnet-5-6").stop_reason


def its_name_for_the_model(claude, model):
    return talk(claude, model).stop_reason


def a_tool_call(claude, model):
    reply = talk(claude, model, REFUND, tools=[REFUND_TOOL])
    call = next(block for block in reply.content if block.type == "tool_use")
    return f"{call.name}, ${call.input['dollars']}"


def a_stream(claude, model):
    with claude.messages.stream(model=model, max_tokens=1000, messages=[
            {"role": "user", "content": "Say yes."}]) as stream:
        return f"{len(list(stream.text_stream))} pieces"


def the_handbook_from_the_cache(claude, model):
    system = settings.for_claude(desk.HANDBOOK, [], [])["system"]
    replies = [talk(claude, model, system=system) for _ in range(2)]
    return f"{replies[1].usage.cache_read_input_tokens:,} tokens"


def web_search(claude, model):
    return talk(claude, model, tools=[SEARCH]).stop_reason


def batches(claude, _):
    return f"{len(claude.messages.batches.list(limit=1).data)} seen"


LIST = (our_name_for_the_model, its_name_for_the_model, a_tool_call, a_stream,
        the_handbook_from_the_cache, web_search, batches)


def main():
    address, model = PLATFORMS[sys.argv[1]]
    versions.use("new")
    claude = anthropic.Anthropic(base_url=address, max_retries=0)
    for check in LIST:
        try:
            found = f"ok   {check(claude, model)}"
        except anthropic.APIStatusError as error:
            found = f"NO   {error.status_code} {error.body['error']['message'][:46]}"
        print(f"{check.__name__.replace('_', ' '):<30} {found}")


if __name__ == "__main__":
    main()
