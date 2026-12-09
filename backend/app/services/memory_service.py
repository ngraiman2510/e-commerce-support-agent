from datetime import UTC, datetime

from app.db.memory_db import get_memory_connection
from app.schemas.memory import ConversationMessage


def validate_session(session_id: str):
    if not session_id.strip() or len(session_id) > 128:
        raise ValueError("Invalid session ID.")


def save_turn(session_id: str, user_message: str, assistant_message: str):
    validate_session(session_id)
    if not user_message.strip() or not assistant_message.strip():
        raise ValueError("Conversation messages cannot be empty.")
    now = datetime.now(UTC).isoformat()
    with get_memory_connection() as conn:
        conn.execute(
            """INSERT INTO conversations VALUES (?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET updated_at=excluded.updated_at""",
            (session_id, now, now),
        )
        conn.executemany(
            """INSERT INTO conversation_messages
            (session_id, role, content, created_at) VALUES (?, ?, ?, ?)""",
            [
                (session_id, "user", user_message, now),
                (session_id, "assistant", assistant_message, now),
            ],
        )


def get_recent_messages(session_id: str, limit: int = 10) -> list[ConversationMessage]:
    validate_session(session_id)
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")
    with get_memory_connection() as conn:
        rows = conn.execute(
            """SELECT * FROM conversation_messages
            WHERE session_id = ? ORDER BY message_id DESC LIMIT ?""",
            (session_id, limit),
        ).fetchall()
    return [ConversationMessage.model_validate(dict(row)) for row in reversed(rows)]
