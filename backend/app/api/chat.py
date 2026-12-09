import logging

from app.core.credentials import SensitiveCredentialError
from app.core.dependencies import get_session_id
from app.schemas.chat import ChatAPIResponse, ChatRequest
from app.services.chat_service import process_chat
from app.services.escalation_service import get_pending_escalation_ids
from app.services.routing_service import RoutingError
from fastapi import APIRouter, Depends, HTTPException

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatAPIResponse)
def chat(request: ChatRequest, session_id: str = Depends(get_session_id)):

    try:
        response = process_chat(customer_request=request.message, session_id=session_id)

        pending_escalations = get_pending_escalation_ids(session_id=session_id)

        return ChatAPIResponse(
            **response.model_dump(), pending_escalations=pending_escalations
        )

    except SensitiveCredentialError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid chat request.") from exc

    except RoutingError as exc:
        raise HTTPException(
            status_code=503, detail="The chat service is temporarily unavailable."
        ) from exc

    except Exception as exc:
        logger.error("Chat API failed: %s", type(exc).__name__)

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to complete the request. "
                "Verify the current state before retrying."
            ),
        ) from exc
