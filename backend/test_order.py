
from app.agents.order_crew import create_order_crew
from app.services import cart_service


def main():
    # Dedicated test session — not your normal customer session
    session_id = "modelbay-order-agent-test"

    # Replace this with an actual ID from your products list
    product_id = "nova-chat"

    quantity = 2

    print("\n--- Cart Before Operation ---")
    before = cart_service.build_cart_response(session_id)
    print(before)

    customer_request = (
        f"Add 2 units of product {product_id} to my cart. "
        "Use the available tools and confirm only after the operation succeeds."
    )

    crew = create_order_crew(session_id)

    result = crew.kickoff(
        inputs={
            "customer_request": customer_request
        }
    )

    print("\n--- Agent Response ---")
    print(result)

    print("\n--- Cart After Operation ---")
    after = cart_service.build_cart_response(session_id)
    print(after)


if __name__ == "__main__":
    main()
