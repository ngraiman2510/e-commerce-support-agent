from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class ConversationMessage(BaseModel):
    message_id: int
    session_id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime
