"""Step 4 · The memory: what stays in the window, and what is kept between chats.

Short-term (Lecture 5, "clear tool results"). Every model call re-sends the whole conversation, and the largest
things in it are old tool results. window() returns the conversation with old results replaced by a one-line digest
written by code. The model keeps the ids it needs and can call the tool again for the rest. What the agent looked
up for the question it is answering right now is never shortened.

Long-term (Lecture 5, "a notes file"). One small text file per customer. The agent may add a line with the tool
remember_about_customer; when a customer is identified in a later chat, their notes are placed in the instructions.
"""
import json
import pathlib

NOTE_TOOL = {
    "name": "remember_about_customer",
    "description": "Save one short, lasting fact about this customer for future chats, for example a stated preference. "
                   "Only facts the customer told you themselves. Never payment details, never anything about another person.",
    "input_schema": {"type": "object", "properties": {"note": {"type": "string", "description": "One sentence."}},
                     "required": ["note"]},
}


def digest(tool: str, args: dict, result) -> str:
    """One line that keeps what the agent is most likely to need again: ids, status, prices."""
    if isinstance(result, dict) and "error" in result:
        return f"[earlier result of {tool}: refused, {result['error']}]"
    if tool == "get_order_details":
        items = "; ".join(f"{i['name']} item {i['item_id']} product {i['product_id']} ${i['price']}" for i in result["items"])
        paid = ", ".join(sorted({p["payment_method_id"] for p in result["payment_history"]}))
        return f"[earlier result, shortened: order {result['order_id']} of {result['user_id']}, status '{result['status']}', paid with {paid}. Items: {items}. Call get_order_details again for the rest.]"
    if tool == "get_user_details":
        methods = ", ".join(f"{k}" + (f" (balance ${v['balance']})" if "balance" in v else "") for k, v in result["payment_methods"].items())
        return f"[earlier result, shortened: customer {result['user_id']}, zip {result['address']['zip']}, payment methods: {methods}, orders: {', '.join(result['orders'])}. Call get_user_details again for the rest.]"
    if tool == "get_product_details":
        free = sum(v["available"] for v in result["variants"].values())
        return f"[earlier result, shortened: product {result['product_id']} ({result['name']}), {len(result['variants'])} variants, {free} available. Call get_product_details again to see them.]"
    text = result if isinstance(result, str) else json.dumps(result)
    return text if len(text) < 300 else f"[earlier result of {tool}, shortened: {text[:200]}…]"


def window(messages: list, results: dict, keep: int = 3, spare_this_turn: bool = True) -> list:
    """The conversation as we send it: old tool results replaced by one-line digests.
    Never shortened: what the agent has looked up since the customer last spoke (it is still working with it),
    and the newest `keep` results before that. results maps a tool call's id to (tool name, arguments, full result).

    spare_this_turn=False is our first version: only the newest `keep` results survive, whichever turn they are from.
    It looked harmless and made the agent slower and dearer. The slides show why."""
    last_customer = max(i for i, m in enumerate(messages) if m["role"] == "user" and isinstance(m["content"], str))
    ids = [block["tool_use_id"] for i, m in enumerate(messages) if m["role"] == "user" and isinstance(m["content"], list)
           and not (spare_this_turn and i > last_customer)
           for block in m["content"] if block.get("type") == "tool_result"]
    old = set(ids[:-keep]) if keep else set(ids)
    out = []
    for m in messages:
        if m["role"] == "user" and isinstance(m["content"], list):
            m = {"role": "user", "content": [
                {**block, "content": digest(*results[block["tool_use_id"]])} if block.get("tool_use_id") in old else block
                for block in m["content"]]}
        out.append(m)
    return out


class Notes:
    """A notes file per customer, in a folder. Plain text, so a person can read and correct it."""

    def __init__(self, folder):
        self.folder = pathlib.Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    def read(self, user_id: str) -> str:
        path = self.folder / f"{user_id}.md"
        return path.read_text() if path.exists() else ""

    def add(self, user_id: str, note: str) -> str:
        with open(self.folder / f"{user_id}.md", "a") as f:
            f.write(f"- {note.strip()}\n")
        return "Saved."
