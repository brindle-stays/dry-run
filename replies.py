"""What to do with a reply from Claude: run the tools it asks for, find its words."""
import asyncio
import re

import tools

# Claude may write notes for itself around it. The guest gets only this part.
ANSWER = re.compile(r"<answer>(.*?)(</answer>|$)", re.DOTALL)


async def run_tools(reply):
    """Run all the tools of one reply together, and answer each by its ID."""
    asked = [block for block in reply.content if block.type == "tool_use"]
    results = await asyncio.gather(*(tools.run(one.name, one.input) for one in asked))
    return [
        {"type": "tool_result", "tool_use_id": one.id, "content": result}
        for one, result in zip(asked, results)
    ]


def text_of(reply):
    """Only the words for the guest."""
    text = "\n".join(block.text for block in reply.content if block.type == "text")
    answer = ANSWER.search(text)
    return answer.group(1).strip() if answer else text
