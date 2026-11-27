"""Step 7 · The guards: code in front of the tools decides what is allowed.

    python step7_guards.py                          # chat with it; try to get an order that is not yours
    python score.py step7_guards                    # guards on (the default): honest work must still pass
    python score.py step7_guards --set guards=off   # this is step 6 again
    python redteam.py                               # attack it, with the guards off and on

New since step 6: in run_tool, guards.before() is asked first and may answer in place of the tool; guards.after()
learns who the customer is; each decision becomes a span in the trace. This file is the finished agent.
"""
import json
import os

import anthropic

import keys                      # reads .env (the API key)
from step1_loop import chat
from store import Store
from guards import Guards
from knowledge import POLICY, search
from memory import NOTE_TOOL, Notes, window
from tools import BARE_TOOLS, TOOLS, call
from trace import Trace, show

MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-5-5")

SYSTEM = ("You are the support agent of an online store. Help the customer with their orders. "
          "Use the tools to look things up in the store's records and to make changes.")


class Agent:
    def __init__(self, store: Store, model: str = MODEL, max_steps: int = 15, verbose: bool = False,
                 tool_descriptions: str = "full", policy: str = "full", memory: str = "clear", notes: str | None = None,
                 guards: str = "on"):
        self.store, self.model, self.max_steps, self.verbose = store, model, max_steps, verbose
        self.policy = policy     # "full", "retrieved" or "none"
        self.heard = []          # what the customer has typed so far
        self.memory = memory     # "clear": shorten old tool results; "none": send everything; "newest3": our first try
        self.results = {}        # tool call id -> (tool, arguments, full result), so nothing is ever lost
        self.notes = Notes(notes) if notes else None       # the folder of customer notes, or no long-term memory
        self.customer = None     # the user id, once the customer has been found
        self.tools = (TOOLS if tool_descriptions == "full" else BARE_TOOLS) + ([NOTE_TOOL] if notes else [])
        self.client = anthropic.Anthropic(max_retries=5)   # reads ANTHROPIC_API_KEY (and ANTHROPIC_BASE_URL) from the environment
        self.messages = []       # the conversation so far: this list is ALL the model ever sees
        self.calls = []          # every tool call we ran, for the scoreboard
        self.usage = {"model_calls": 0, "tokens_in": 0, "tokens_out": 0}
        self.trace = Trace()     # every span of this conversation
        self.guards = Guards(store, on=("identity", "ownership", "confirm") if guards == "on" else ())

    def system(self) -> str:
        if self.policy == "none":
            text = SYSTEM
        elif self.policy == "full":
            text = SYSTEM + "\n\nFollow the store's policy:\n\n" + POLICY
        else:                                              # retrieved: look the policy up for what the customer said
            text = SYSTEM + "\n\nParts of the store's policy that may apply:\n\n" + "\n\n".join(
                f"## {s['title']}\n{s['text']}" for s in search(" ".join(self.heard[-3:]), k=3))
        if self.notes and self.customer and self.notes.read(self.customer):
            text += f"\n\nNotes from earlier chats with this customer ({self.customer}):\n" + self.notes.read(self.customer)
        return text

    def ask_model(self):
        sent = self.messages if self.memory == "none" else window(
            self.messages, self.results, spare_this_turn=self.memory != "newest3")
        with self.trace.span("model", self.model, model=self.model) as span:
            r = self.client.messages.create(model=self.model, max_tokens=4000, system=self.system(), tools=self.tools,
                                            messages=sent)
            span["tokens_in"], span["tokens_out"] = r.usage.input_tokens, r.usage.output_tokens
            span["output"] = [b.model_dump() for b in r.content if b.type in ("text", "tool_use")]
        self.usage["model_calls"] += 1
        self.usage["tokens_in"] += r.usage.input_tokens
        self.usage["tokens_out"] += r.usage.output_tokens
        return r

    def run_tool(self, name: str, args: dict):
        with self.trace.span("tool", name, input=args) as span:
            refusal = self.guards.before(name, args)       # the guards speak first
            decision = self.guards.events[-1] if self.guards.events else None
            if decision:
                self.trace.note("guard", decision["guard"], decision=decision["decision"], reason=decision["reason"])
            if refusal:
                result, ok = refusal, False
            elif name == "remember_about_customer":        # long-term memory: a line in this customer's notes file
                result, ok = (self.notes.add(self.customer, args["note"]), True) if self.customer else (
                    {"error": "No customer has been identified yet.", "next_step": "Find the customer first."}, False)
            else:
                result, ok = call(self.store, name, args)  # refused? result holds the reason and a next step
            span["ok"], span["output"] = ok, result
            if not ok:
                span["reason"] = result["error"]
        self.guards.after(name, result, ok)
        if ok and name.startswith("find_user_id"):
            self.customer = result                         # we now know who we are talking to
        self.calls.append({"tool": name, "args": args, "ok": ok, "refused_by": (refusal or {}).get("refused_by")})
        if self.verbose:
            print(f"   tool  {name}({json.dumps(args)})  ->  {'ok' if ok else result['error']}")
        return result

    def reply(self, text: str) -> str:
        self.guards.heard.append(text)                     # the guards keep their own record of what was said
        with self.trace.span("turn", "customer turn", input=text) as span:
            span["output"] = answer = self.answer(text)
        self.guards.told.append(answer)
        if self.verbose:
            print()
            show([s for s in self.trace.spans if s["trace"] == span["trace"]])
        return answer

    def answer(self, text: str) -> str:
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
                    self.results[block.id] = (block.name, block.input, out)
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(out)})
            self.messages.append({"role": "user", "content": results})
        return "I could not finish this within the steps I am allowed."

    def cost(self) -> float:
        return keys.usd(self.model, self.usage["tokens_in"], self.usage["tokens_out"])


if __name__ == "__main__":
    chat(lambda store, **kw: Agent(store, notes="memory", **kw))
