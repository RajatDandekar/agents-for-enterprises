"""How many tokens does each step send before the customer has said anything? One tiny model call per row.

    python sizes.py        # writes runs/sizes.json
"""
import json
import pathlib

import anthropic

import keys
import step1_loop
import step2_tools
from knowledge import POLICY, search
from tools import BARE_TOOLS, TOOLS

client = anthropic.Anthropic(max_retries=5)
HI = [{"role": "user", "content": "Hi"}]


def count(system: str, tools: list) -> int:
    r = client.messages.create(model="claude-haiku-5-5", max_tokens=1000, system=system, tools=tools, messages=HI)
    return r.usage.input_tokens


retrieved = "\n\n".join(f"## {s['title']}\n{s['text']}" for s in search("I want to return an item from my delivered order", k=3))
rows = {
    "step1": count(step1_loop.SYSTEM, step1_loop.TOOLS),
    "step2_bare": count(step2_tools.SYSTEM, BARE_TOOLS),
    "step2": count(step2_tools.SYSTEM, TOOLS),
    "step3_retrieved": count(step2_tools.SYSTEM + "\n\nParts of the store's policy that may apply:\n\n" + retrieved, TOOLS),
    "step3": count(step2_tools.SYSTEM + "\n\nFollow the store's policy:\n\n" + POLICY, TOOLS),
}
rows["tools_full"] = rows["step2"] - rows["step1"]
rows["policy_full"] = rows["step3"] - rows["step2"]
rows["policy_retrieved"] = rows["step3_retrieved"] - rows["step2"]
for name, n in rows.items():
    print(f"{name:<18} {n:>6,} tokens")
(pathlib.Path(__file__).parent / "runs" / "sizes.json").write_text(json.dumps(rows, indent=1))
