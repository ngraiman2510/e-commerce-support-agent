from app.agents.support_agent import create_support_agent
from crewai import Crew, Process, Task


def create_support_crew(session_id: str) -> Crew:

    support_agent = create_support_agent(session_id=session_id)

    support_task = Task(
        description="""
          Handle the following ModelBay customer request:

          {customer_request}

          Determine the appropriate action based on the
          customer's intent.

          For factual support questions:

          - Retrieve relevant information from the FAQ.
          - Evaluate whether the retrieved information
            answers the customer's question.
          - Provide a grounded and helpful response.

          For unresolved customer issues:

          - Offer human support escalation when appropriate.
          - Obtain the customer's agreement to prepare
            an escalation.
          - Collect missing required information.
          - Prepare an escalation only when sufficient
            information is available.

          After preparing an escalation:

          - Explain that the request is pending approval.
          - Never claim that the email has been sent.
          - Never claim that customer approval has
            already been recorded.

          For unrelated requests:

          - Politely explain your responsibilities.

          Never fabricate information or sensitive credentials.
          """,
        expected_output="""
          A clear, professional and helpful customer
          support response.

          The response should contain one or more of:

          - A knowledge-grounded answer.
          - A relevant clarifying question.
          - An offer of human support escalation.
          - A request for missing escalation information.
          - Confirmation that an escalation was prepared
            and is awaiting customer approval.

          Never claim that an unavailable or unauthorized
          operation has been performed.
          """,
        agent=support_agent,
    )

    support_crew = Crew(
        agents=[support_agent],
        tasks=[support_task],
        process=Process.sequential,
        verbose=True,
        cache=False,
    )

    return support_crew
