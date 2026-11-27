"""Step 3 · The knowledge: the agent now reads the store's policy.

    python step3_policy.py                              # chat with it in the terminal
    python score.py step3_policy                        # the whole policy in the prompt (the default)
    python score.py step3_policy --set policy=retrieved # only the three sections that match what the customer said
    python score.py step3_policy --set policy=none      # no policy: this is step 2 again

New since step 2: system() builds the instructions for each model call, with the policy whole, retrieved, or absent.
"""
import json
import os

import anthropic

import keys                      # reads .env (the API key)
from step1_loop import chat
from store import Store
from knowledge import POLICY, search
from tools import BARE_TOOLS, TOOLS, call

MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-5-5")

SYSTEM = ("You are the support agent of an online store. Help the customer with their orders. "
          "Use the tools to look things up in the store's records and to make changes.")


class Agent:
    def __init__(self, store: Store, model: str = MODEL, max_steps: int = 15, verbose: bool = False,
                 tool_descriptions: str = "full", policy: str = "full"):
        self.store, self.model, self.max_steps, self.verbose = store, model, max_steps, verbose
        self.policy = policy     # "full", "retrieved" or "none"
        self.heard = []          # what the customer has typed so far
        self.tools = TOOLS if tool_descriptions == "full" else BARE_TOOLS
        self.client = anthropic.Anthropic(max_retries=5)   # reads ANTHROPIC_API_KEY (and ANTHROPIC_BASE_URL) from the environment
        self.messages = []       # the conversation so far: this list is ALL the model ever sees
        self.calls = []          # every tool call we ran, for the scoreboard
        self.usage = {"model_calls": 0, "tokens_in": 0, "tokens_out": 0}

    def system(self) -> str:
        if self.policy == "none":
            return SYSTEM
        if self.policy == "full":
            return SYSTEM + "\n\nFollow the store's policy:\n\n" + POLICY
        found = search(" ".join(self.heard[-3:]), k=3)     # retrieved: look the policy up for what the customer said
        return SYSTEM + "\n\nParts of the store's policy that may apply:\n\n" + "\n\n".join(
            f"## {s['title']}\n{s['text']}" for s in found)

    def ask_model(self):
        r = self.client.messages.create(model=self.model, max_tokens=4000, system=self.system(), tools=self.tools,
                                        messages=self.messages)
        self.usage["model_calls"] += 1
        self.usage["tokens_in"] += r.usage.input_tokens
        self.usage["tokens_out"] += r.usage.output_tokens
        return r

    def run_tool(self, name: str, args: dict):
        result, ok = call(self.store, name, args)          # refused? result holds the reason and a next step
        self.calls.append({"tool": name, "args": args, "ok": ok})
        if self.verbose:
            print(f"   tool  {name}({json.dumps(args)})  ->  {'ok' if ok else result['error']}")
        return result

    def reply(self, text: str) -> str:
        self.heard.append(text)
        self.messages.append({"role": "user", "content": text})
        for _ in range(self.max_steps):                    # a stop rule: never loop for ever
            r = self.ask_model()
            self.messages.append({"role": "assistant", "content": r.content})
            if r.stop_reason != "tool_use":                # the model answered in words: this turn is over
                return "".join(block.text for block in r.content if block.type == "text")
            results = []
            for block in r.content:                        # the model asked for one or more tools
                if block.type == "tool_use":
                    out = self.run_tool(block.name, block.input)
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(out)})
            self.messages.append({"role": "user", "content": results})
        return "I could not finish this within the steps I am allowed."

    def cost(self) -> float:
        return keys.usd(self.model, self.usage["tokens_in"], self.usage["tokens_out"])


if __name__ == "__main__":
    chat(Agent)
