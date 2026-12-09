import logging
from datetime import datetime, timedelta, timezone

from app.core.credentials import redact_credentials, require_no_credentials
from app.db.escalation_db import get_connection
from app.schemas.escalation import EscalationRecord, EscalationRequest, EscalationStatus
from app.services.email_service import send_support_email

logger = logging.getLogger(__name__)


class EscalationNotFoundError(Exception):
    pass


class InvalidEscalationStateError(Exception):
    pass


def create_escalation(session_id: str, request: EscalationRequest) -> EscalationRecord:

    require_no_credentials(
        request.customer_name,
        request.customer_email,
        request.issue_summary,
        request.issue_description,
    )
    escalation = EscalationRecord(session_id=session_id, request=request)

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO escalations (
                escalation_id,
                session_id,
                request_json,
                status,
                created_at,
                attempt_count
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                escalation.escalation_id,
                escalation.session_id,
                escalation.request.model_dump_json(),
                escalation.status.value,
                escalation.created_at.isoformat(),
                escalation.attempt_count,
            ),
        )

    return escalation


def get_escalation(escalation_id: str, session_id: str) -> EscalationRecord | None:

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM escalations
            WHERE escalation_id = ?
            AND session_id = ?
        """,
            (escalation_id, session_id),
        ).fetchone()

    if row is None:
        return None

    data = dict(row)

    data["request"] = EscalationRequest.model_validate_json(data.pop("request_json"))

    return EscalationRecord.model_validate(data)


def approve_escalation(escalation_id: str, session_id: str) -> EscalationRecord:

    approved_at = datetime.now(timezone.utc)

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE escalations
            SET status = ?,
                approved_at = ?
            WHERE escalation_id = ?
            AND session_id = ?
            AND status = ?
        """,
            (
                EscalationStatus.APPROVED.value,
                approved_at.isoformat(),
                escalation_id,
                session_id,
                EscalationStatus.PENDING_APPROVAL.value,
            ),
        )

        updated = cursor.rowcount == 1

    escalation = get_escalation(escalation_id=escalation_id, session_id=session_id)

    if escalation is None:
        raise EscalationNotFoundError("Escalation not found.")

    if updated:
        return escalation

    if escalation.status == EscalationStatus.APPROVED:
        return escalation

    raise InvalidEscalationStateError(
        f"Cannot approve escalation in '{escalation.status.value}' state."
    )


def cancel_escalation(escalation_id: str, session_id: str) -> EscalationRecord:

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE escalations
            SET status = ?
            WHERE escalation_id = ?
            AND session_id = ?
            AND status = ?
        """,
            (
                EscalationStatus.CANCELLED.value,
                escalation_id,
                session_id,
                EscalationStatus.PENDING_APPROVAL.value,
            ),
        )

        updated = cursor.rowcount == 1

    escalation = get_escalation(escalation_id=escalation_id, session_id=session_id)

    if escalation is None:
        raise EscalationNotFoundError("Escalation not found.")

    if updated:
        return escalation

    if escalation.status == EscalationStatus.CANCELLED:
        return escalation

    raise InvalidEscalationStateError(
        f"Cannot cancel escalation in '{escalation.status.value}' state."
    )


def _claim_escalation_execution(escalation_id: str, session_id: str) -> bool:

    execution_started_at = datetime.now(timezone.utc)

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE escalations
            SET status = ?,
                execution_started_at = ?,
                attempt_count = attempt_count + 1,
                last_error = NULL

            WHERE escalation_id = ?
            AND session_id = ?
            AND status = ?
        """,
            (
                EscalationStatus.SENDING.value,
                execution_started_at.isoformat(),
                escalation_id,
                session_id,
                EscalationStatus.APPROVED.value,
            ),
        )

        claimed = cursor.rowcount == 1

    return claimed


def _build_escalation_email(escalation: EscalationRecord) -> tuple[str, str]:

    request = escalation.request

    subject = f"ModelBay Support Escalation - {escalation.escalation_id}"

    body = f"""
      Hello Support Team,

      A customer has requested human assistance.

      Escalation ID:
      {escalation.escalation_id}

      Customer Name:
      {request.customer_name}

      Customer Email:
      {request.customer_email}

      Issue Category:
      {request.category.value}

      Issue Summary:
      {request.issue_summary}

      Issue Description:
      {request.issue_description}

      Approved At:
      {escalation.approved_at}

      Please review and assist the customer.

      Regards,
      ModelBay Support System
      """

    return subject, redact_credentials(body.strip())


def _complete_escalation_execution(
    escalation_id: str,
    session_id: str,
    status: EscalationStatus,
    last_error: str | None = None,
) -> bool:

    allowed_statuses = {
        EscalationStatus.SENT,
        EscalationStatus.FAILED,
        EscalationStatus.UNKNOWN,
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid execution outcome.")

    sent_at = None

    if status == EscalationStatus.SENT:
        sent_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE escalations
            SET status = ?,
                sent_at = ?,
                last_error = ?

            WHERE escalation_id = ?
            AND session_id = ?
            AND status = ?
        """,
            (
                status.value,
                sent_at,
                last_error,
                escalation_id,
                session_id,
                EscalationStatus.SENDING.value,
            ),
        )

        completed = cursor.rowcount == 1

    return completed


def execute_escalation(escalation_id: str, session_id: str) -> EscalationRecord:

    escalation = get_escalation(escalation_id=escalation_id, session_id=session_id)

    if escalation is None:
        raise EscalationNotFoundError("Escalation not found.")

    if escalation.status == EscalationStatus.SENT:
        return escalation

    if escalation.status != EscalationStatus.APPROVED:
        raise InvalidEscalationStateError(
            f"Cannot execute escalation in '{escalation.status.value}' state."
        )

    subject, body = _build_escalation_email(escalation)

    claimed = _claim_escalation_execution(
        escalation_id=escalation_id, session_id=session_id
    )

    if not claimed:
        current = get_escalation(escalation_id=escalation_id, session_id=session_id)

        if current is not None and current.status == EscalationStatus.SENT:
            return current

        raise InvalidEscalationStateError(
            "Escalation execution is no longer available."
        )

    try:
        result = send_support_email(subject=subject, body=body)

        if result["status"] == "success":
            final_status = EscalationStatus.SENT
            last_error = None

        elif result["status"] == "error":
            final_status = EscalationStatus.FAILED
            last_error = "Email submission failed."

        else:
            final_status = EscalationStatus.UNKNOWN
            last_error = "Email acceptance is uncertain."

    except Exception:
        logger.error("Unexpected escalation execution error.")

        final_status = EscalationStatus.UNKNOWN
        last_error = "Execution outcome is uncertain."

    completed = _complete_escalation_execution(
        escalation_id=escalation_id,
        session_id=session_id,
        status=final_status,
        last_error=last_error,
    )

    if not completed:
        logger.warning(
            "Escalation outcome could not be recorded because its state has changed."
        )

    updated = get_escalation(escalation_id=escalation_id, session_id=session_id)

    if updated is None:
        raise EscalationNotFoundError("Escalation record is unavailable.")

    return updated


def recover_stale_escalations(stale_after_minutes: int = 15) -> int:

    if stale_after_minutes <= 0:
        raise ValueError("Recovery interval must be positive.")

    cutoff = datetime.now(timezone.utc) - timedelta(minutes=stale_after_minutes)

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE escalations

            SET status = ?,
                last_error = ?

            WHERE status = ?
            AND (
                execution_started_at IS NULL
                OR execution_started_at <= ?
            )
        """,
            (
                EscalationStatus.UNKNOWN.value,
                "Execution interrupted or timed out.",
                EscalationStatus.SENDING.value,
                cutoff.isoformat(),
            ),
        )

        recovered_count = cursor.rowcount

    return recovered_count


def get_pending_escalation_ids(session_id: str) -> list[str]:

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT escalation_id
            FROM escalations
            WHERE session_id = ?
            AND status = ?
            ORDER BY created_at DESC
            """,
            (session_id, EscalationStatus.PENDING_APPROVAL.value),
        ).fetchall()

    return [row["escalation_id"] for row in rows]
