from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class EscalationStatus(str, Enum):
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    SENDING = "sending"
    SENT = "sent"
    FAILED = "failed"
    CANCELLED = "cancelled"
    UNKNOWN = "unknown"


class EscalationCategory(str, Enum):
    API_INTEGRATION = "api_integration"
    BILLING = "billing"
    TECHNICAL_ISSUE = "technical_issue"
    PRODUCT_INQUIRY = "product_inquiry"
    ACCOUNT = "account"
    OTHER = "other"


class EscalationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    customer_name: str = Field(min_length=2, max_length=100)

    customer_email: EmailStr

    category: EscalationCategory

    issue_summary: str = Field(min_length=5, max_length=200)

    issue_description: str = Field(min_length=10, max_length=2000)


class EscalationRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    escalation_id: str = Field(default_factory=lambda: str(uuid4()))

    session_id: str = Field(min_length=1, max_length=128)

    request: EscalationRequest

    status: EscalationStatus = EscalationStatus.PENDING_APPROVAL

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    approved_at: datetime | None = None

    execution_started_at: datetime | None = None

    sent_at: datetime | None = None

    attempt_count: int = Field(default=0, ge=0)

    last_error: str | None = None
