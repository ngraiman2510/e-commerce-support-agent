import logging

from app.core.credentials import redact_credentials, require_no_credentials
from app.db.memory_db import initialize_memory_db
from app.schemas.chat import ChatResponse
from app.services.context_service import build_history_context
from app.services.memory_service import save_turn, validate_session
from app.services.orchestration_service import orchestrate_request
from app.services.response_service import aggregate_response

logger = logging.getLogger(__name__)


def process_chat(customer_request: str, session_id: str) -> ChatResponse:
    validate_session(session_id)
    customer_request = customer_request.strip()
    if not customer_request or len(customer_request) > 4000:
        raise ValueError("Customer request must contain 1 to 4000 characters.")
    require_no_credentials(customer_request)
    initialize_memory_db()
    history = build_history_context(session_id)
    result = orchestrate_request(
        customer_request=customer_request,
        session_id=session_id,
        history_context=history,
    )
    response = aggregate_response(result=result)
    response.message = redact_credentials(response.message)
    try:
        save_turn(session_id, customer_request, response.message)
    except Exception as exc:
        # Do not disguise completed business operations as failed chat requests.
        logger.error("Conversation persistence failed: %s", type(exc).__name__)
    return response
