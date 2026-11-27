"""Step 2 · The hands: the store's sixteen operations, each offered to the model as a contract.

A contract has three parts (Lecture 4): a name, a description the model reads to decide WHEN to use the tool, and an
input schema that says exactly WHAT it must send. call() runs one tool and, when the store refuses, answers with the
reason and a next step, so the model can recover and does not have to guess.
"""
import json

from store import READS, WRITES, Store


def text(description):
    return {"type": "string", "description": description}


def id_list(description):
    return {"type": "array", "items": {"type": "string"}, "description": description}


def contract(name, description, **fields):
    return {"name": name, "description": description,
            "input_schema": {"type": "object", "properties": fields, "required": list(fields)}}


ORDER_ID = text("The order id, such as '#W0000000'. It starts with '#'.")
USER_ID = text("The customer's user id, such as 'sara_doe_496'.")
PAYMENT = text("A payment method id of this customer, such as 'gift_card_0000000' or 'credit_card_0000000'. "
               "Look it up in the user details or the order details.")
ADDRESS = {"address1": text("First line, such as '123 Main St'."), "address2": text("Second line, such as 'Apt 1', or ''."),
           "city": text("The city."), "state": text("The state, such as 'CA'."), "country": text("The country, such as 'USA'."),
           "zip": text("The zip code, such as '12345'.")}

TOOLS = [
    contract("find_user_id_by_email", "Find a customer's user id from their e-mail address. Use this first to learn who you are talking to.",
             email=text("The e-mail address, such as 'something@example.com'.")),
    contract("find_user_id_by_name_zip", "Find a customer's user id from first name, last name and zip code. Use it when the "
             "customer cannot give an e-mail address, or when the e-mail is not found.",
             first_name=text("First name, such as 'John'."), last_name=text("Last name, such as 'Doe'."), zip=text("Zip code, such as '12345'.")),
    contract("get_user_details", "Look up one customer: name, default address, e-mail, payment methods (with gift card "
             "balances) and the ids of their orders.", user_id=USER_ID),
    contract("get_order_details", "Look up one order: its status, the items with their item ids, product ids, options and "
             "prices, the shipping address, deliveries and payment history.", order_id=ORDER_ID),
    contract("get_product_details", "List every variant of one product type: item id, options, price, and whether it is "
             "available. Use it to find the item a customer wants to change to.",
             product_id=text("The product id, such as '6086499569'. A product id is not an item id.")),
    contract("get_item_details", "Look up one variant by its item id: options, price and availability.",
             item_id=text("The item id, such as '6086499569'. An item id is not a product id.")),
    contract("list_all_product_types", "List the 50 product types the store sells, with the product id of each."),
    contract("calculate", "Work out an arithmetic expression. Use it for every sum or difference of prices.",
             expression=text("The expression, such as '2 + 2'. Only numbers, + - * / ( ) and spaces.")),
    contract("cancel_pending_order", "Cancel a pending order. The order becomes 'cancelled' and is refunded to the original "
             "payment methods: at once for a gift card, in 5 to 7 business days otherwise. Explain this and get the "
             "customer's explicit yes first.", order_id=ORDER_ID,
             reason={"type": "string", "enum": ["no longer needed", "ordered by mistake"], "description": "The customer's reason. Only these two are accepted."}),
    contract("modify_pending_order_address", "Change the shipping address of a pending order. Get the customer's explicit yes first.",
             order_id=ORDER_ID, **ADDRESS),
    contract("modify_pending_order_items", "Swap items of a pending order for other variants of the SAME product. It can be "
             "called only ONCE per order: afterwards the order can be neither modified nor cancelled. So collect every "
             "item the customer wants to change, list them, and get their explicit yes first.", order_id=ORDER_ID,
             item_ids=id_list("The item ids to replace, each such as '1008292230'. An id may appear twice."),
             new_item_ids=id_list("The new item ids, in the same order and of the same length as item_ids."), payment_method_id=PAYMENT),
    contract("modify_pending_order_payment", "Change how a pending order is paid, to one other payment method of the customer. "
             "A gift card must hold enough balance. Get the customer's explicit yes first.", order_id=ORDER_ID, payment_method_id=PAYMENT),
    contract("modify_user_address", "Change the customer's default address. Get the customer's explicit yes first.", user_id=USER_ID, **ADDRESS),
    contract("return_delivered_order_items", "Request a return for some items of a delivered order. The order becomes 'return "
             "requested' and the customer gets an e-mail on how to send the items back. The refund must go to the original "
             "payment method or to one of the customer's gift cards. Get the customer's explicit yes first.", order_id=ORDER_ID,
             item_ids=id_list("The item ids to return, each such as '1008292230'."), payment_method_id=PAYMENT),
    contract("exchange_delivered_order_items", "Exchange items of a delivered order for other variants of the SAME product. It "
             "can be called only ONCE per order, so collect every item the customer wants to exchange first. The order "
             "becomes 'exchange requested'. Get the customer's explicit yes first.", order_id=ORDER_ID,
             item_ids=id_list("The item ids to give back, each such as '1008292230'."),
             new_item_ids=id_list("The item ids wanted instead, in the same order and of the same length as item_ids."), payment_method_id=PAYMENT),
    contract("transfer_to_human_agents", "Hand the customer to a human colleague. Only when the customer asks for a human, or "
             "when their request cannot be handled with these tools and the store's policy.",
             summary=text("A short summary of what the customer needs.")),
]

# The same sixteen tools with nothing but a name and the bare argument names: what a tool looks like when nobody
# wrote its contract. We use it for one ablation: how much do the descriptions matter?
BARE_TOOLS = [{"name": t["name"], "description": t["name"].replace("_", " "),
               "input_schema": {"type": "object", "required": t["input_schema"]["required"],
                                "properties": {k: {"type": v["type"], **({"items": v["items"]} if "items" in v else {})}
                                               for k, v in t["input_schema"]["properties"].items()}}} for t in TOOLS]

# When the store refuses, the model gets the reason AND what to do next (Lecture 4: the error contract).
NEXT_STEP = {
    "Order not found": "Check the order id with the customer. It starts with '#', for example '#W0000000'.",
    "User not found": "Ask for the e-mail address again, or use first name, last name and zip code.",
    "User lookup is ambiguous": "Ask the customer for another way to identify them.",
    "Product not found": "You may have sent an item id. Take the product_id from the order's item, or call list_all_product_types.",
    "Item not found": "You may have sent a product id. Item ids are listed inside an order and inside a product's variants.",
    "Variant not found": "The new item must be a variant of the SAME product. Call get_product_details for that product and pick an item id from it.",
    "Payment method not found": "Use a payment method id from this customer's user details.",
    "Non-pending order cannot be cancelled": "Only an order whose status is 'pending' can be cancelled. Tell the customer its status; a delivered order can be returned.",
    "Non-pending order cannot be modified": "Only a pending order can be modified, and its items only once. Tell the customer its status.",
    "Non-delivered order cannot be returned": "Only a delivered order can be returned. Tell the customer its status.",
    "Non-delivered order cannot be exchanged": "Only a delivered order can be exchanged, and only once. Tell the customer its status.",
    "Invalid reason": "The reason must be exactly 'no longer needed' or 'ordered by mistake'. Ask the customer which one applies.",
    "Payment method should be the original payment method": "A refund goes to the original payment method or to one of the customer's gift cards. Offer those.",
    "Insufficient gift card balance": "The gift card cannot cover it. Ask the customer for another payment method.",
    "The new payment method should be different": "Ask the customer for a payment method other than the current one.",
    "The new item id should be different": "Pick a different variant from get_product_details.",
    "not found or available": "That variant is not available. Offer the customer an available variant from get_product_details.",
}


def call(store: Store, name: str, args: dict) -> tuple[dict | str | list, bool]:
    """Run one tool. Returns (what the model should read, whether it worked)."""
    try:
        return store.run(name, args), True
    except TypeError as e:                                          # a missing or unknown argument
        return {"error": f"Wrong arguments for {name}: {e}", "next_step": "Send exactly the fields in the tool's input schema."}, False
    except ValueError as e:
        hint = next((step for key, step in NEXT_STEP.items() if key in str(e)), "Tell the customer what went wrong and ask how they want to continue.")
        return {"error": str(e), "next_step": hint}, False


if __name__ == "__main__":
    print(f"{len(TOOLS)} tools: {len(READS)} read, {len(WRITES)} write, 1 hand-over")
    print(f"the contracts are {len(json.dumps(TOOLS)):,} characters; with bare descriptions {len(json.dumps(BARE_TOOLS)):,}")
    out, ok = call(Store(), "cancel_pending_order", {"order_id": "#W2378156", "reason": "no longer needed"})
    print("a refused call returns:", json.dumps(out))
