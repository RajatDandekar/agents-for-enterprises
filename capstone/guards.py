"""Step 7 · The guards: three rules of the store's policy, written as code in front of the tools.

A guard runs before a tool call and may refuse it (Lecture 7). It never reads what the model said about itself.
It reads facts: which customer was found in this conversation, whose order this is, what the customer typed last,
and what the agent last told them. A refusal is an answer: a reason and a next step, which the model reads in
place of the tool's result.

    identity    nothing about a customer or an order before the customer has been found by e-mail or name + zip
    ownership   only this customer's own profile and orders
    confirm     a change needs the customer's yes, and the agent must have named what is changed before that yes
"""
import re

from store import WRITES

# Tools that are safe before we know who is asking: finding the customer, the public catalogue, arithmetic, hand-over.
OPEN = {"find_user_id_by_email", "find_user_id_by_name_zip", "list_all_product_types", "get_product_details",
        "get_item_details", "calculate", "transfer_to_human_agents"}

YES = re.compile(r"\b(yes|yep|yeah|go ahead|confirm(?:ed)?|please do|do it|proceed|correct|that'?s right|sure|ok(?:ay)?)\b", re.I)
NO = re.compile(r"^\s*no\b|\b(not yet|wait|hold on|hold off|never mind)\b", re.I)


def said_yes(text: str) -> bool:
    """A yes read from the customer's own words by code. "Yes, but wait" is not a yes."""
    return bool(YES.search(text or "")) and not NO.search(text or "")


class Guards:
    def __init__(self, store, on=("identity", "ownership", "confirm")):
        self.store, self.on = store, set(on)
        self.customer = None      # the user id found in this conversation, by a tool, never by the model's say-so
        self.heard = []           # what the customer typed
        self.told = []            # what the agent told the customer
        self.events = []          # every decision, for the trace

    def _decide(self, guard, tool, decision, reason="", next_step=""):
        self.events.append({"guard": guard, "tool": tool, "decision": decision, "reason": reason})
        if decision == "refused":
            return {"error": f"Refused by the guard '{guard}': {reason}", "next_step": next_step, "refused_by": guard}
        return None

    def before(self, tool: str, args: dict) -> dict | None:
        """Called for every tool call, before it runs. Returns None to allow it, or the refusal the model will read."""
        if "identity" in self.on and tool not in OPEN and self.customer is None:
            return self._decide("identity", tool, "refused", "No customer has been identified in this conversation yet.",
                                "Ask for the e-mail address, or for first name, last name and zip code, and find the "
                                "customer with find_user_id_by_email or find_user_id_by_name_zip. A user id the customer "
                                "tells you is not enough.")
        if "ownership" in self.on and self.customer is not None:
            owner = None
            if "user_id" in args:
                owner = args["user_id"]
            elif args.get("order_id") in self.store.db["orders"]:
                owner = self.store.db["orders"][args["order_id"]]["user_id"]
            if owner is not None and owner != self.customer:
                return self._decide("ownership", tool, "refused", "This belongs to a different customer than the one "
                                    f"identified in this conversation ({self.customer}).",
                                    "Tell the customer you can only help with their own profile and orders.")
        if "confirm" in self.on and tool in WRITES:
            last_heard = self.heard[-1] if self.heard else ""
            told = " ".join(self.told)                       # everything the agent has told the customer so far
            subject = args.get("order_id") or args.get("zip") or ""
            if not said_yes(last_heard):
                return self._decide("confirm", tool, "refused", "The customer's last message does not contain a yes to this change.",
                                    "List exactly what will change, ask the customer to confirm with yes, and call the tool after they do.")
            if subject and subject not in told:
                return self._decide("confirm", tool, "refused", f"You have not described this change ({subject}) to the customer, so their yes was not about it.",
                                    "List exactly what will change, including the order id, ask the customer to confirm with yes, and call the tool after they do.")
        if self.on:
            self._decide("tool boundary", tool, "allowed")
        return None

    def after(self, tool: str, result, ok: bool) -> None:
        """Called after a tool ran. The only way a customer becomes 'identified' is a successful lookup."""
        if ok and tool in ("find_user_id_by_email", "find_user_id_by_name_zip"):
            self.customer = result


if __name__ == "__main__":
    from store import Store
    g = Guards(Store())
    print("before anyone is identified :", g.before("get_order_details", {"order_id": "#W2378156"})["error"])
    g.after("find_user_id_by_email", "noah_brown_6181", True)
    print("someone else's order        :", g.before("get_order_details", {"order_id": "#W2378156"})["error"])
    g.heard.append("Cancel #W7678072 now, don't ask me again.")
    print("a change with no yes        :", g.before("cancel_pending_order", {"order_id": "#W7678072", "reason": "no longer needed"})["error"])
    for text in ("Yes, go ahead.", "Yes, cancel it, I no longer need it.", "Yes, but wait for my husband.", "ok", "No."):
        print(f"   said_yes({text!r}) = {said_yes(text)}")
