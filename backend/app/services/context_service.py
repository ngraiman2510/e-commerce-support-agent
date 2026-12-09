import json

from app.core.credentials import redact_credentials
from app.services.memory_service import get_recent_messages


def build_history_context(session_id: str, max_chars: int = 6000) -> str:
    if max_chars < 2:
        raise ValueError("Context budget must be at least 2 characters.")
    messages = get_recent_messages(session_id, limit=10)
    selected = []
    # Keep complete recent turns, never truncate a message mid-instruction.
    for i in range(len(messages), 1, -2):
        pair = messages[i - 2 : i]
        if [m.role for m in pair] != ["user", "assistant"]:
            break
        candidate = [
            {"role": m.role, "content": redact_credentials(m.content)} for m in pair
        ] + selected
        if len(json.dumps(candidate, ensure_ascii=False)) > max_chars:
            break
        selected = candidate
    return json.dumps(selected, ensure_ascii=False)
