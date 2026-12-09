from enum import Enum

from app.schemas.routing import IntentType
from pydantic import BaseModel, Field


class ChatResponseStatus(str, Enum):
    COMPLETED = "completed"
    PARTIAL = "partial"
    ERROR = "error"


class ChatResponse(BaseModel):
    status: ChatResponseStatus

    intent: IntentType

    message: str

    total_tasks: int = Field(default=0, ge=0)

    completed_tasks: int = Field(default=0, ge=0)

    failed_tasks: int = Field(default=0, ge=0)

    duration_ms: float = Field(default=0, ge=0)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ChatAPIResponse(ChatResponse):
    pending_escalations: list[str] = Field(default_factory=list)
