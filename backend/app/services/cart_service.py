from app.services import json_store
from fastapi import HTTPException


def build_cart_response(session_id: str) -> dict:
    all_carts = json_store.get_cart_data()
    stored_items = all_carts.get(session_id, [])
    products = {product["id"]: product for product in json_store.get_products()}

    response_items = []
    for item in stored_items:
        product = products.get(item["product_id"])
        # Keep the cart safe if a product was removed from products.json later.
        if product is None:
            continue
        quantity = item["quantity"]
        line_total = round(float(product["price"]) * quantity, 2)
        response_items.append(
            {
                "product_id": product["id"],
                "quantity": quantity,
                "product": product,
                "line_total": line_total,
            }
        )

    return {
        "session_id": session_id,
        "items": response_items,
        "count": sum(item["quantity"] for item in response_items),
        "total": round(sum(item["line_total"] for item in response_items), 2),
    }


def add_item(session_id: str, product_id: str, quantity: int) -> dict:
    if json_store.get_product(product_id) is None:
        raise HTTPException(
            status_code=404, detail=f"Product '{product_id}' was not found"
        )

    def mutation(carts):
        items = carts.setdefault(session_id, [])
        existing = next(
            (item for item in items if item["product_id"] == product_id), None
        )
        if existing:
            existing["quantity"] += quantity
        else:
            items.append({"product_id": product_id, "quantity": quantity})

    json_store.modify_cart_data(mutation)
    return build_cart_response(session_id)


def update_item(session_id: str, product_id: str, quantity: int) -> dict:
    def mutation(carts):
        items = carts.get(session_id, [])
        existing = next(
            (item for item in items if item["product_id"] == product_id), None
        )
        if existing is None:
            raise HTTPException(status_code=404, detail="Cart item was not found")
        existing["quantity"] = quantity

    json_store.modify_cart_data(mutation)
    return build_cart_response(session_id)


def remove_item(session_id: str, product_id: str) -> dict:
    def mutation(carts):
        items = carts.get(session_id, [])
        updated_items = [item for item in items if item["product_id"] != product_id]
        if len(updated_items) == len(items):
            raise HTTPException(status_code=404, detail="Cart item was not found")
        carts[session_id] = updated_items

    json_store.modify_cart_data(mutation)
    return build_cart_response(session_id)
