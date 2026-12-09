from typing import Annotated

from fastapi import Header, HTTPException


def get_session_id(
    x_session_id: Annotated[str, Header(min_length=1, max_length=128)],
) -> str:

    session_id = x_session_id.strip()

    if not session_id:
        raise HTTPException(status_code=400, detail="Invalid session ID.")

    return session_id
