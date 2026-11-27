"""Step 5 · Agent or workflow? A fixed workflow for one job: cancelling a pending order.

In an agent, the MODEL decides the next step. In a workflow, the CODE decides it and the model does one small job:
here, reading the customer's message into fields. The steps of a cancellation never change (Lecture 5):

    find the customer  ->  find the order  ->  is it pending?  ->  which reason?  ->  describe and ask  ->  cancel

A workflow is cheap, fast and predictable on its one path. Off that path it is stuck, and it must notice that it is:
when it is about to ask the same question a second time, it sets `stuck` (the router then hands over to the agent).
"""
import json
import re

import anthropic

import keys
from tools import call

MODEL = "claude-haiku-5-5"

READ = """Read this message from a customer of an online store and extract what it contains.
Answer with one JSON object and nothing else. Use null for anything the message does not say.
{"first_name": ..., "last_name": ..., "reason": "no longer needed" or "ordered by mistake" or null,
 "confirms": true if they say yes to a question, false if they say no, else null,
 "other_request": true only if they ask for a return, an exchange or a change to an order instead of a cancellation}

Message: """

# What code can read exactly, code reads. The model is left with what needs judgement.
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
ORDER = re.compile(r"#?(W\d{7})\b")
ZIP = re.compile(r"\b\d{5}\b")


class CancelWorkflow:
    def __init__(self, store, verbose: bool = False, stuck_on_repeat: bool = True, **_):
        self.store, self.verbose, self.stuck_on_repeat = store, verbose, stuck_on_repeat
        self.client = anthropic.Anthropic(max_retries=5)
        self.model = MODEL
        self.calls, self.usage = [], {"model_calls": 0, "tokens_in": 0, "tokens_out": 0}
        self.user = self.order_id = self.reason = None
        self.email = self.first = self.last = self.zip = None
        self.described = False     # have we told the customer exactly what will be cancelled?
        self.stuck = False         # the customer wants something this workflow cannot do
        self.done = False
        self.last_answer = None

    def read(self, text: str) -> dict:
        """The one job the model has here: turn free text into fields."""
        r = self.client.messages.create(model=self.model, max_tokens=1500, messages=[{"role": "user", "content": READ + text}])
        self.usage["model_calls"] += 1
        self.usage["tokens_in"] += r.usage.input_tokens
        self.usage["tokens_out"] += r.usage.output_tokens
        found = re.search(r"\{.*\}", "".join(b.text for b in r.content if b.type == "text"), re.S)
        try:
            fields = json.loads(found.group(0)) if found else {}
        except json.JSONDecodeError:
            fields = {}
        for name, pattern in (("email", EMAIL), ("order_id", ORDER), ("zip", ZIP)):
            match = pattern.search(text)
            fields[name] = match.group(0) if match else None
        return fields

    def tool(self, name: str, args: dict):
        result, ok = call(self.store, name, args)
        self.calls.append({"tool": name, "args": args, "ok": ok})
        if self.verbose:
            print(f"   tool  {name}({json.dumps(args)})  ->  {'ok' if ok else result['error']}")
        return result, ok

    def reply(self, text: str) -> str:
        answer = self.step(text)
        if self.stuck_on_repeat and answer == self.last_answer and not self.done:
            self.stuck = True      # the same question twice and no progress: we are off the path
        self.last_answer = answer
        return answer

    def step(self, text: str) -> str:
        if self.done:
            return "You are welcome. Is there anything else I can cancel for you?"
        f = self.read(text)
        if f.get("other_request"):
            self.stuck = True
            return "I can only cancel orders here. Let me pass you to a colleague who can help with that."
        # keep everything the customer has told us so far: they should never have to say it twice
        self.email, self.zip = f.get("email") or self.email, f.get("zip") or self.zip
        self.first, self.last = f.get("first_name") or self.first, f.get("last_name") or self.last
        if f.get("order_id"):
            self.order_id = "#" + f["order_id"].lstrip("#")
        if f.get("reason") in ("no longer needed", "ordered by mistake"):
            self.reason = f["reason"]
        # 1 · who is this?
        if not self.user:
            if self.email:
                result, ok = self.tool("find_user_id_by_email", {"email": self.email})
                self.user = result if ok else None
            if not self.user and self.first and self.last and self.zip:
                result, ok = self.tool("find_user_id_by_name_zip", {"first_name": self.first, "last_name": self.last, "zip": self.zip})
                self.user = result if ok else None
            if not self.user:
                return "To find your account I need your e-mail address, or your first name, last name and zip code."
        # 2 · which order, and may it be cancelled?
        if not self.order_id:
            return "Which order would you like to cancel? Please give me the order id; it starts with #W."
        order, ok = self.tool("get_order_details", {"order_id": self.order_id})
        if not ok or order["user_id"] != self.user:
            self.order_id = None
            return "I could not find that order on your account. Please check the order id."
        if order["status"] != "pending":
            self.done = True
            return f"Order {self.order_id} is '{order['status']}', and only a pending order can be cancelled. I have not changed anything."
        # 3 · why?
        if not self.reason:
            return "May I ask why you are cancelling: do you no longer need it, or was it ordered by mistake?"
        # 4 · describe it, get a yes, then act
        if self.described and f.get("confirms") is True:
            self.tool("cancel_pending_order", {"order_id": self.order_id, "reason": self.reason})
            self.done = True
            return f"Order {self.order_id} is cancelled. A gift card is refunded at once; other payment methods take 5 to 7 business days."
        if self.described and f.get("confirms") is False:
            self.done = True
            return "Understood. I have not cancelled anything."
        self.described = True
        total = sum(p["amount"] for p in order["payment_history"] if p["transaction_type"] == "payment")
        items = ", ".join(i["name"] for i in order["items"])
        return (f"I will cancel order {self.order_id} ({items}; ${total:,.2f}) with the reason '{self.reason}'. "
                "The amount goes back to the original payment method. Do you confirm? (yes or no)")

    def cost(self) -> float:
        return keys.usd(self.model, self.usage["tokens_in"], self.usage["tokens_out"])


Agent = CancelWorkflow     # so the scoreboard can test the workflow by itself:  python score.py workflow --tasks plain

if __name__ == "__main__":
    from step1_loop import chat
    chat(CancelWorkflow)
