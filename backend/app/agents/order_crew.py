from app.agents.order_agent import create_order_agent
from crewai import Crew, Process, Task


def create_order_crew(session_id: str) -> Crew:
    """
    Create a Crew to execute customer order-related requests.
    """

    order_agent = create_order_agent(session_id)

    order_task = Task(
        description=(
            "Handle the following ModelBay customer request:\n\n"
            "{customer_request}\n\n"
            "Use your available tools whenever actual product or cart "
            "information is required.\n\n"
            "If the customer requests a cart modification, execute the "
            "appropriate tool and verify its result before confirming."
        ),
        expected_output=(
            "A clear and helpful response to the customer. "
            "Include relevant product information or cart operation results. "
            "Never claim an operation succeeded unless confirmed by a tool."
        ),
        agent=order_agent,
    )

    order_crew = Crew(
        agents=[order_agent],
        tasks=[order_task],
        process=Process.sequential,
        verbose=True,
    )

    return order_crew
