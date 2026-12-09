import logging

from app.core.dependencies import get_session_id
from app.schemas.escalation import EscalationRecord, EscalationStatus
from app.services.escalation_service import (
    EscalationNotFoundError,
    InvalidEscalationStateError,
    approve_escalation,
    cancel_escalation,
    execute_escalation,
    get_escalation,
)
from fastapi import APIRouter, Depends, HTTPException

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/escalations", tags=["Escalations"])


def get_owned_escalation(escalation_id: str, session_id: str) -> EscalationRecord:

    escalation = get_escalation(escalation_id=escalation_id, session_id=session_id)

    if escalation is None:
        raise HTTPException(status_code=404, detail="Escalation not found.")

    return escalation


@router.get("/{escalation_id}", response_model=EscalationRecord)
def retrieve_escalation(escalation_id: str, session_id: str = Depends(get_session_id)):

    return get_owned_escalation(escalation_id=escalation_id, session_id=session_id)


@router.post("/{escalation_id}/approve", response_model=EscalationRecord)
def approve_support_request(
    escalation_id: str, session_id: str = Depends(get_session_id)
):

    try:
        escalation = get_owned_escalation(
            escalation_id=escalation_id, session_id=session_id
        )

        if escalation.status == EscalationStatus.SENT:
            return escalation

        if escalation.status == EscalationStatus.PENDING_APPROVAL:
            escalation = approve_escalation(
                escalation_id=escalation_id, session_id=session_id
            )

        if escalation.status != EscalationStatus.APPROVED:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Escalation cannot be executed "
                    f"in '{escalation.status.value}' state."
                ),
            )

        return execute_escalation(escalation_id=escalation_id, session_id=session_id)

    except HTTPException:
        raise

    except EscalationNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Escalation not found.") from exc

    except InvalidEscalationStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    except Exception as exc:
        logger.error("Escalation execution failed: %s", type(exc).__name__)

        raise HTTPException(
            status_code=500,
            detail=(
                "Escalation execution could not be confirmed. "
                "Check its current status before retrying."
            ),
        ) from exc


@router.post("/{escalation_id}/cancel", response_model=EscalationRecord)
def cancel_support_request(
    escalation_id: str, session_id: str = Depends(get_session_id)
):

    try:
        return cancel_escalation(escalation_id=escalation_id, session_id=session_id)

    except EscalationNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Escalation not found.") from exc

    except InvalidEscalationStateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
