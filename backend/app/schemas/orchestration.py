from enum import Enum

from app.schemas.routing import AgentType, IntentType
from pydantic import BaseModel, Field


class TaskExecutionStatus(str, Enum):
    COMPLETED = "completed"
    ERROR = "error"


class TaskExecutionResult(BaseModel):
    task_id: int

    agent: AgentType

    instruction: str

    status: TaskExecutionStatus

    response: str | None = None

    error: str | None = None

    duration_ms: float = Field(default=0, ge=0)


class OrchestrationResult(BaseModel):
    intent: IntentType

    task_results: list[TaskExecutionResult] = Field(default_factory=list)

    direct_response: str | None = None

    duration_ms: float = Field(default=0, ge=0)
