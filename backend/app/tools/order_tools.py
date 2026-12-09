import json

from app.services import cart_service, json_store
from crewai.tools import tool
from fastapi import HTTPException


def build_order_tools(session_id: str):
    """
    Build Order Agent tools for a specific customer session.

    The session_id is captured by the backend.
    The LLM does not get to choose another customer's session.
    """

    @tool("List ModelBay products")
    def list_products() -> str:
        """Return the complete list of products available in ModelBay."""

        products = json_store.get_products()

        return json.dumps(products, ensure_ascii=False)

    @tool("Get ModelBay product details")
    def get_product(product_id: str) -> str:
        """Get detailed information about a product using its exact product ID."""

        product = json_store.get_product(product_id)

        if product is None:
            return json.dumps({"error": f"Product '{product_id}' was not found."})

        return json.dumps(product, ensure_ascii=False)

    @tool("View customer cart")
    def view_cart() -> str:
        """View the current customer's cart, including quantities and total price."""

        cart = cart_service.build_cart_response(session_id)

        return json.dumps(cart, ensure_ascii=False)

    @tool("Add product to customer cart")
    def add_to_cart(product_id: str, quantity: int = 1) -> str:
        """Add a product to the current customer's cart.
        Requires an exact product ID and a quantity between 1 and 100.
        """

        if quantity < 1 or quantity > 100:
            return json.dumps({"error": "Quantity must be between 1 and 100."})

        try:
            cart = cart_service.add_item(
                session_id,
                product_id,
                quantity,
            )

            return json.dumps(cart, ensure_ascii=False)

        except HTTPException as exc:
            return json.dumps({"error": exc.detail})

    @tool("Update customer cart item quantity")
    def update_cart_item(product_id: str, quantity: int) -> str:
        """Set the quantity of an existing cart item.
        Quantity must be between 1 and 100.
        """

        if quantity < 1 or quantity > 100:
            return json.dumps({"error": "Quantity must be between 1 and 100."})

        try:
            cart = cart_service.update_item(
                session_id,
                product_id,
                quantity,
            )

            return json.dumps(cart, ensure_ascii=False)

        except HTTPException as exc:
            return json.dumps({"error": exc.detail})

    @tool("Remove product from customer cart")
    def remove_from_cart(product_id: str) -> str:
        """Remove a product from the current customer's cart using its product ID."""

        try:
            cart = cart_service.remove_item(
                session_id,
                product_id,
            )

            return json.dumps(cart, ensure_ascii=False)

        except HTTPException as exc:
            return json.dumps({"error": exc.detail})

    return [
        list_products,
        get_product,
        view_cart,
        add_to_cart,
        update_cart_item,
        remove_from_cart,
    ]
