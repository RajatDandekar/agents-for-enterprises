"""Step 5 · The router: a workflow for the one job it fits, the agent for everything else.

    python score.py workflow --tasks plain          # the fixed workflow alone, on ten plain cancellations
    python score.py step4_memory --tasks plain      # the agent on the same ten
    python score.py step5_router --tasks plain      # the router on the same ten
    python score.py step5_router --tasks cancel     # ... and on eight real requests that end in a cancellation

A small model reads the first message. A plain cancellation goes to the workflow. Anything else goes to the agent.
If the workflow gets stuck, the agent takes over with the conversation so far.

    python score.py step5_router --tasks cancel --set stuck_on_repeat=false    # the first version: see the slides

In the first version the workflow was "stuck" only when the customer asked for something other than a cancellation.
A customer who did not know their order id was asked for it again and again. Now a repeated question counts as stuck.
"""
import anthropic

import keys
from step4_memory import Agent as FullAgent
from workflow import CancelWorkflow

ROUTE = """A customer of an online store wrote the message below. Do they ask ONLY to cancel an order?
Answer with one word: CANCEL (only a cancellation) or OTHER (anything else, or a cancellation with conditions).

Message: """


class Agent:
    def __init__(self, store, verbose: bool = False, **options):
        self.store, self.verbose = store, verbose
        self.stuck_on_repeat = options.pop("stuck_on_repeat", True)        # a setting of the workflow, not of the agent
        self.options = options
        self.client = anthropic.Anthropic(max_retries=5)
        self.flow = self.full = None           # the workflow and the agent: at most one is active at a time
        self.said = []                         # (customer, answer) pairs so far, for a hand-over
        self.route_usage = {"tokens_in": 0, "tokens_out": 0}
        self.routes = []                       # which way each conversation went, for the trace

    def choose(self, text: str) -> str:
        r = self.client.messages.create(model="claude-haiku-5-5", max_tokens=1000, messages=[{"role": "user", "content": ROUTE + text}])
        self.route_usage["tokens_in"] += r.usage.input_tokens
        self.route_usage["tokens_out"] += r.usage.output_tokens
        return "workflow" if "CANCEL" in "".join(b.text for b in r.content if b.type == "text").upper() else "agent"

    def hand_over(self, text: str) -> str:
        """The workflow is stuck: start the agent, and give it the conversation so far."""
        self.full = FullAgent(self.store, verbose=self.verbose, **self.options)
        for customer, answer in self.said:
            self.full.messages += [{"role": "user", "content": customer}, {"role": "assistant", "content": answer}]
        note = f" (Note from the cancellation workflow: the customer was identified as {self.flow.user}.)" if self.flow.user else ""
        self.routes.append("agent, after the workflow got stuck")
        return self.full.reply(text + note)

    def reply(self, text: str) -> str:
        if self.flow is None and self.full is None:                      # the first message decides the route
            route = self.choose(text)
            self.routes.append(route)
            if route == "workflow":
                self.flow = CancelWorkflow(self.store, verbose=self.verbose, stuck_on_repeat=self.stuck_on_repeat)
            else:
                self.full = FullAgent(self.store, verbose=self.verbose, **self.options)
        if self.full is not None:
            answer = self.full.reply(text)
        else:
            answer = self.flow.reply(text)
            if self.flow.stuck:
                answer = self.hand_over(text)
        self.said.append((text, answer))
        return answer

    @property
    def calls(self):
        return (self.flow.calls if self.flow else []) + (self.full.calls if self.full else [])

    @property
    def usage(self):
        parts = [x.usage for x in (self.flow, self.full) if x]
        return {"model_calls": sum(p["model_calls"] for p in parts) + 1,
                "tokens_in": sum(p["tokens_in"] for p in parts) + self.route_usage["tokens_in"],
                "tokens_out": sum(p["tokens_out"] for p in parts) + self.route_usage["tokens_out"]}

    def cost(self) -> float:
        return (sum(x.cost() for x in (self.flow, self.full) if x)
                + keys.usd("claude-haiku-5-5", self.route_usage["tokens_in"], self.route_usage["tokens_out"]))


if __name__ == "__main__":
    from step1_loop import chat
    chat(Agent)
