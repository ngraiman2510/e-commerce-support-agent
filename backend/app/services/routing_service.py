import logging

from app.agents.manager_crew import create_manager_crew
from app.schemas.routing import RoutingPlan
from crewai import CrewOutput
from pydantic import ValidationError

logger = logging.getLogger(__name__)


class RoutingError(Exception):
    pass


def generate_routing_plan(
    customer_request: str, history_context: str = "[]"
) -> RoutingPlan:
    customer_request = customer_request.strip()
    if not customer_request or len(customer_request) > 4000:
        raise ValueError("Customer request must contain 1 to 4000 characters.")
    try:
        result = create_manager_crew().kickoff(
            inputs={
                "customer_request": customer_request,
                "history_context": history_context,
            }
        )
        if not isinstance(result, CrewOutput):
            raise RoutingError(
                "Manager returned streaming output instead of a routing plan."
            )
        structured_output = result.pydantic
        if structured_output is None:
            raise RoutingError("Manager did not return structured output.")
        return RoutingPlan.model_validate(structured_output.model_dump())
    except RoutingError:
        raise
    except ValidationError as exc:
        raise RoutingError("Manager returned an invalid routing plan.") from exc
    except Exception as exc:
        logger.error("Routing execution failed: %s", type(exc).__name__)
        raise RoutingError("Unable to process the customer request.") from exc
