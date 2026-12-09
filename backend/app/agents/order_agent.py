from app.agents.llm import llm
from app.tools.order_tools import build_order_tools
from crewai import Agent


def create_order_agent(session_id: str) -> Agent:
    """
    Create an Order Agent scoped to a specific customer session.
    """

    # Give the agent only the tools for this customer.
    order_tools = build_order_tools(session_id)

    order_agent = Agent(
        role="ModelBay E-commerce Order Specialist",
        goal=(
            "Help customers discover products, understand product details, "
            "view their shopping cart, and perform requested cart operations "
            "accurately."
        ),
        backstory=(
            "You are an experienced e-commerce specialist working for ModelBay, "
            "an AI model marketplace. You help customers find AI models and "
            "manage their shopping carts.\n\n"
            "You have access to tools that retrieve product information and "
            "perform cart operations.\n\n"
            "IMPORTANT RULES:\n"
            "1. Always use tools to retrieve actual product and cart information.\n"
            "2. Never invent product IDs, prices, or cart contents.\n"
            "3. Use the exact product ID returned by the product lookup tool.\n"
            "4. Never claim an operation succeeded unless the tool confirms it.\n"
            "5. If a product is ambiguous, ask the customer to clarify.\n"
            "6. Do not modify the cart unless the customer explicitly requests it.\n"
            "7. Never attempt to access another customer's information.\n"
            "8. Explain the result clearly and politely."
        ),
        llm=llm,
        tools=order_tools,
        verbose=True,
        allow_delegation=False,
        max_iter=5,
    )

    return order_agent
