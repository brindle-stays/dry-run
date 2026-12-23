"""One hard question, streamed, with and without the gateway: python gateway_try.py

It asks for a sign of life while Claude thinks: a beta, switched on by one header.
direct   straight to Claude          gateway  through localhost:8650
budget   the same for Ruth Keller, until her budget is used up
"""
import os
import sys

import anthropic

import clock

SIGNS = {"anthropic-beta": "thinking-token-count-2026-05-13"}
QUESTION = (
    "Four homes have lost their heating. One technician starts at Gull House at 22:00. "
    "Tern House is 7 miles away, Quarry Barn 9, Orchard Lodge 11, and each is 5 miles "
    "from the next. Driving is 30 miles an hour, a repair takes 25 minutes. In which "
    "order are all four warm the soonest, and when? Answer in two sentences.")


def ask(claude, owner):
    start, first, signs, tokens = clock.now(), None, 0, 0
    with claude.messages.stream(
            model="claude-sonnet-5-6", max_tokens=8000,
            output_config={"effort": "medium"},
            extra_headers=SIGNS | {"x-owner": owner},
            messages=[{"role": "user", "content": QUESTION}]) as stream:
        for event in stream:
            if event.type != "content_block_delta":
                continue
            if event.delta.type == "text_delta":
                first = first or clock.now() - start
            elif getattr(event.delta, "estimated_tokens", None):
                signs, tokens = signs + 1, tokens + event.delta.estimated_tokens
        status = stream.response.status_code
    print(f"status {status}, first word after {first:.1f} seconds")
    print(f"signs of life before it: {signs}, about {tokens:,} tokens of thinking")


def main():
    way = sys.argv[1] if len(sys.argv) > 1 else "direct"
    if way == "direct":
        return ask(anthropic.Anthropic(), "Longshore Homes")
    claude = anthropic.Anthropic(
        base_url="http://localhost:8650", max_retries=0,
        api_key=os.environ.get("GATEWAY_KEY", "night-desk-key"))
    if way == "gateway":
        return ask(claude, "Longshore Homes")
    for _ in range(3):
        try:
            ask(claude, "Ruth Keller")
        except anthropic.APIStatusError as error:
            print(f"status {error.status_code}, {error.body['error']['message']}")


if __name__ == "__main__":
    main()
