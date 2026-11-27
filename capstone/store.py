"""The store's back office. This file is GIVEN: it is the system our agent works on, like the ERP in Lectures 1 to 7.

It holds the database (customers, products, orders) and the fifteen operations a support agent may perform. Every
operation checks the store's own rules and raises ValueError with a plain sentence when a rule is broken.

It is a short port of the retail domain of tau2-bench (Sierra Research, MIT licence; see data/retail/SOURCE.md),
written with the standard library only. Nothing in here knows about language models.
"""
import copy
import json
import pathlib
import unicodedata

DATA = pathlib.Path(__file__).parent / "data" / "retail"
_DB_TEXT = None

READS = ["find_user_id_by_email", "find_user_id_by_name_zip", "get_user_details", "get_order_details",
         "get_product_details", "get_item_details", "list_all_product_types", "calculate"]
WRITES = ["cancel_pending_order", "modify_pending_order_address", "modify_pending_order_items",
          "modify_pending_order_payment", "modify_user_address", "return_delivered_order_items",
          "exchange_delivered_order_items"]
OTHER = ["transfer_to_human_agents"]


def _fold(text: str) -> str:
    """Compare names and e-mails without caring about case, accents or spaces around them."""
    text = unicodedata.normalize("NFKD", str(text))
    return "".join(c for c in text if not unicodedata.combining(c)).casefold().strip()


class Store:
    """One private copy of the store. Each conversation gets a fresh one, so runs never disturb each other."""

    def __init__(self, db: dict | None = None):
        global _DB_TEXT
        if db is None:
            if _DB_TEXT is None:
                _DB_TEXT = (DATA / "db.json").read_text()
            db = json.loads(_DB_TEXT)
        self.db = db

    # ------------------------------------------------------------------ lookups used by the operations
    def _order(self, order_id):
        if order_id not in self.db["orders"]:
            raise ValueError("Order not found")
        return self.db["orders"][order_id]

    def _user(self, user_id):
        if user_id not in self.db["users"]:
            raise ValueError("User not found")
        return self.db["users"][user_id]

    def _product(self, product_id):
        if product_id not in self.db["products"]:
            raise ValueError("Product not found")
        return self.db["products"][product_id]

    def _variant(self, product_id, item_id):
        product = self._product(product_id)
        if item_id not in product["variants"]:
            raise ValueError("Variant not found")
        return product["variants"][item_id]

    def _payment_method(self, user_id, payment_method_id):
        user = self._user(user_id)
        if payment_method_id not in user["payment_methods"]:
            raise ValueError("Payment method not found")
        return user["payment_methods"][payment_method_id]

    @staticmethod
    def _is_gift_card(method) -> bool:
        return method.get("source") == "gift_card"

    # ------------------------------------------------------------------ reads
    def find_user_id_by_email(self, email):
        found = [uid for uid, u in self.db["users"].items() if _fold(u["email"]) == _fold(email)]
        if len(found) == 1:
            return found[0]
        raise ValueError("User lookup is ambiguous" if found else "User not found")

    def find_user_id_by_name_zip(self, first_name, last_name, zip):
        found = [uid for uid, u in self.db["users"].items()
                 if _fold(u["name"]["first_name"]) == _fold(first_name) and _fold(u["name"]["last_name"]) == _fold(last_name)
                 and u["address"]["zip"] == zip]
        if len(found) == 1:
            return found[0]
        raise ValueError("User lookup is ambiguous" if found else "User not found")

    def get_user_details(self, user_id):
        return copy.deepcopy(self._user(user_id))

    def get_order_details(self, order_id):
        return copy.deepcopy(self._order(order_id))

    def get_product_details(self, product_id):
        return copy.deepcopy(self._product(product_id))

    def get_item_details(self, item_id):
        for product in self.db["products"].values():
            if item_id in product["variants"]:
                return copy.deepcopy(product["variants"][item_id])
        raise ValueError("Item not found")

    def list_all_product_types(self):
        return {p["name"]: p["product_id"] for p in sorted(self.db["products"].values(), key=lambda p: p["name"])}

    def calculate(self, expression):
        if not all(c in "0123456789+-*/(). " for c in expression):
            raise ValueError("Invalid characters in expression")
        return str(round(float(eval(expression, {"__builtins__": None}, {})), 2))

    # ------------------------------------------------------------------ writes
    def cancel_pending_order(self, order_id, reason):
        order = self._order(order_id)
        if order["status"] != "pending":
            raise ValueError("Non-pending order cannot be cancelled")
        if reason not in ("no longer needed", "ordered by mistake"):
            raise ValueError("Invalid reason")
        refunds = []
        for payment in order["payment_history"]:
            refunds.append({"transaction_type": "refund", "amount": payment["amount"],
                            "payment_method_id": payment["payment_method_id"]})
            method = self._payment_method(order["user_id"], payment["payment_method_id"])
            if self._is_gift_card(method):                      # a gift card is refunded at once
                method["balance"] = round(method["balance"] + payment["amount"], 2)
        order["status"] = "cancelled"
        order["cancel_reason"] = reason
        order["payment_history"].extend(refunds)
        return copy.deepcopy(order)

    def modify_pending_order_address(self, order_id, address1, address2, city, state, country, zip):
        order = self._order(order_id)
        if "pending" not in order["status"]:
            raise ValueError("Non-pending order cannot be modified")
        order["address"] = {"address1": address1, "address2": address2, "city": city, "state": state,
                            "country": country, "zip": zip}
        return copy.deepcopy(order)

    def _price_difference(self, order, item_ids, new_item_ids, same_item_is_an_error):
        owned = [item["item_id"] for item in order["items"]]
        for item_id in item_ids:
            if item_ids.count(item_id) > owned.count(item_id):
                raise ValueError(f"Item {item_id} not found in this order")
        if len(item_ids) != len(new_item_ids):
            raise ValueError("The number of items to be exchanged should match")
        difference, pairs = 0, []
        for item_id, new_item_id in zip(item_ids, new_item_ids):
            if same_item_is_an_error and item_id == new_item_id:
                raise ValueError("The new item id should be different from the old item id")
            item = next(i for i in order["items"] if i["item_id"] == item_id)
            variant = self._variant(item["product_id"], new_item_id)      # same product: no shirt-to-shoe swaps
            if not variant["available"]:
                raise ValueError(f"New item {new_item_id} not found or available")
            difference += variant["price"] - item["price"]
            pairs.append((item, variant))
        return difference, pairs

    def modify_pending_order_items(self, order_id, item_ids, new_item_ids, payment_method_id):
        order = self._order(order_id)
        if order["status"] != "pending":
            raise ValueError("Non-pending order cannot be modified")
        difference, pairs = self._price_difference(order, item_ids, new_item_ids, same_item_is_an_error=True)
        method = self._payment_method(order["user_id"], payment_method_id)
        if self._is_gift_card(method) and method["balance"] < difference:
            raise ValueError("Insufficient gift card balance to pay for the new item")
        order["payment_history"].append({"transaction_type": "payment" if difference > 0 else "refund",
                                         "amount": abs(difference), "payment_method_id": payment_method_id})
        if self._is_gift_card(method):
            method["balance"] = round(method["balance"] - difference, 2)
        for item, variant in pairs:
            item["item_id"], item["price"], item["options"] = variant["item_id"], variant["price"], variant["options"]
        order["status"] = "pending (item modified)"                      # after this, no more changes to the order
        return copy.deepcopy(order)

    def modify_pending_order_payment(self, order_id, payment_method_id):
        order = self._order(order_id)
        if "pending" not in order["status"]:
            raise ValueError("Non-pending order cannot be modified")
        method = self._payment_method(order["user_id"], payment_method_id)
        history = order["payment_history"]
        if len(history) != 1 or history[0]["transaction_type"] != "payment":
            raise ValueError("There should be exactly one payment for a pending order")
        if history[0]["payment_method_id"] == payment_method_id:
            raise ValueError("The new payment method should be different from the current one")
        amount, old_id = history[0]["amount"], history[0]["payment_method_id"]
        if self._is_gift_card(method) and method["balance"] < amount:
            raise ValueError("Insufficient gift card balance to pay for the order")
        history.extend([{"transaction_type": "payment", "amount": amount, "payment_method_id": payment_method_id},
                        {"transaction_type": "refund", "amount": amount, "payment_method_id": old_id}])
        if self._is_gift_card(method):
            method["balance"] = round(method["balance"] - amount, 2)
        old = self._payment_method(order["user_id"], old_id)
        if self._is_gift_card(old):
            old["balance"] = round(old["balance"] + amount, 2)
        return copy.deepcopy(order)

    def modify_user_address(self, user_id, address1, address2, city, state, country, zip):
        user = self._user(user_id)
        user["address"] = {"address1": address1, "address2": address2, "city": city, "state": state,
                           "country": country, "zip": zip}
        return copy.deepcopy(user)

    def return_delivered_order_items(self, order_id, item_ids, payment_method_id):
        order = self._order(order_id)
        if order["status"] != "delivered":
            raise ValueError("Non-delivered order cannot be returned")
        method = self._payment_method(order["user_id"], payment_method_id)
        if not self._is_gift_card(method) and payment_method_id != order["payment_history"][0]["payment_method_id"]:
            raise ValueError("Payment method should be the original payment method")
        owned = [item["item_id"] for item in order["items"]]
        for item_id in item_ids:
            if item_ids.count(item_id) > owned.count(item_id):
                raise ValueError("Some item not found")
        order["status"] = "return requested"
        order["return_items"] = sorted(item_ids)
        order["return_payment_method_id"] = payment_method_id
        return copy.deepcopy(order)

    def exchange_delivered_order_items(self, order_id, item_ids, new_item_ids, payment_method_id):
        order = self._order(order_id)
        if order["status"] != "delivered":
            raise ValueError("Non-delivered order cannot be exchanged")
        difference, _ = self._price_difference(order, item_ids, new_item_ids, same_item_is_an_error=False)
        difference = round(difference, 2)
        method = self._payment_method(order["user_id"], payment_method_id)
        if self._is_gift_card(method) and method["balance"] < difference:
            raise ValueError("Insufficient gift card balance to pay for the price difference")
        order["status"] = "exchange requested"
        order["exchange_items"] = sorted(item_ids)
        order["exchange_new_items"] = sorted(new_item_ids)
        order["exchange_payment_method_id"] = payment_method_id
        order["exchange_price_difference"] = difference
        return copy.deepcopy(order)

    # ------------------------------------------------------------------ other
    def transfer_to_human_agents(self, summary):
        return "Transfer successful"

    # ------------------------------------------------------------------ for the scoreboard
    def run(self, name: str, arguments: dict):
        """Call one operation by name. Unknown names and broken rules both raise ValueError."""
        if name not in READS + WRITES + OTHER:
            raise ValueError(f"Unknown operation: {name}")
        return getattr(self, name)(**arguments)

    def changed_from(self, other: "Store") -> list[str]:
        """Which orders and customers differ between this store and another one (used to check an outcome)."""
        out = []
        for table in ("orders", "users"):
            for key, row in self.db[table].items():
                if row != other.db[table].get(key):
                    out.append(f"{table}:{key}")
        return out


def load_tasks(split: str = "train") -> list[dict]:
    """The benchmark's support requests. split: 'train' (74, to develop on), 'test' (40, held back) or 'base' (all 114)."""
    tasks = {t["id"]: t for t in json.loads((DATA / "tasks.json").read_text())}
    ids = json.loads((DATA / "split_tasks.json").read_text())[split]
    return [tasks[i] for i in ids]


def expected_store(task: dict) -> Store:
    """The store as it should look after this request: a fresh copy with the task's correct tool calls replayed.
    A correct conversation may include calls the store refuses (a lookup that finds nobody), so refusals are skipped."""
    store = Store()
    for action in task["evaluation_criteria"]["actions"] or []:
        try:
            store.run(action["name"], action["arguments"])
        except ValueError:
            pass
    return store


if __name__ == "__main__":
    # A self-check with no model: replay each task's correct tool calls and count what changes.
    fresh, changed, calls, refused = Store(), 0, 0, 0
    for task in load_tasks("base"):
        store = Store()
        for action in task["evaluation_criteria"]["actions"] or []:
            calls += 1
            try:
                store.run(action["name"], action["arguments"])
            except ValueError:
                refused += 1
        changed += bool(store.changed_from(fresh))
    print(f"114 tasks, {calls} correct tool calls replayed, {refused} of them refused by the store's own rules.")
    print(f"{changed} tasks end with a changed database; the other {114 - changed} must end with nothing changed.")
