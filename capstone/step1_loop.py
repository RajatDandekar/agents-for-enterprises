"""Step 1 · The smallest agent: one model, one tool, one loop.

    python step1_loop.py                                  # chat with it in the terminal
    python step1_loop.py "Where is my order #W2378156?"   # or ask one question

Everything an agent is, is in reply(): send the conversation to the model; if it asks for a tool, run the tool and
send the result back; repeat until it answers in words.
"""
import json
import os
import sys

import anthropic

import keys                      # reads .env (the API key)
from store import Store

MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-5-5")

SYSTEM = "You are the support agent of an online store. Answer the customer from the store's records."

TOOLS = [{
    "name": "get_order_details",
    "description": "Look up one order: its status, items, shipping address and payments.",
    "input_schema": {
        "type": "object",
        "properties": {"order_id": {"type": "string", "description": "The order id, such as '#W0000000'. It starts with '#'."}},
        "required": ["order_id"],
    },
}]


class Agent:
    def __init__(self, store: Store, model: str = MODEL, max_steps: int = 10, verbose: bool = False):
        self.store, self.model, self.max_steps, self.verbose = store, model, max_steps, verbose
        self.client = anthropic.Anthropic(max_retries=5)   # reads ANTHROPIC_API_KEY (and ANTHROPIC_BASE_URL) from the environment
        self.messages = []       # the conversation so far: this list is ALL the model ever sees
        self.calls = []          # every tool call we ran, for the scoreboard
        self.usage = {"model_calls": 0, "tokens_in": 0, "tokens_out": 0}

    def ask_model(self):
        r = self.client.messages.create(model=self.model, max_tokens=4000, system=SYSTEM, tools=TOOLS,
                                        messages=self.messages)
        self.usage["model_calls"] += 1
        self.usage["tokens_in"] += r.usage.input_tokens
        self.usage["tokens_out"] += r.usage.output_tokens
        return r

    def run_tool(self, name: str, args: dict):
        try:
            result = self.store.run(name, args)
            ok = True
        except (ValueError, TypeError) as e:               # the store said no: tell the model why, in words
            result, ok = {"error": str(e)}, False
        self.calls.append({"tool": name, "args": args, "ok": ok})
        if self.verbose:
            print(f"   tool  {name}({json.dumps(args)})  ->  {'ok' if ok else result['error']}")
        return result

    def reply(self, text: str) -> str:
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


def chat(agent_class=Agent):
    """A chat in the terminal. Used by every step, so each step file can be run by itself."""
    agent = agent_class(Store(), verbose=True)
    one_question = " ".join(sys.argv[1:])
    while True:
        try:
            text = one_question or input("\ncustomer> ").strip()
        except EOFError:                                   # the messages were piped in, and there are no more
            break
        if not text or text in ("quit", "exit"):
            break
        if not one_question and not sys.stdin.isatty():
            print(text)                                    # piped in: show what the customer "typed"
        print("\nagent>", agent.reply(text))
        u = agent.usage
        print(f"\n   [{u['model_calls']} model calls · {u['tokens_in']:,} tokens in · {u['tokens_out']:,} out · US${agent.cost():.4f} so far]")
        if one_question:
            break


if __name__ == "__main__":
    chat()
