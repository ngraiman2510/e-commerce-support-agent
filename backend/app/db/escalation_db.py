import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BACKEND_DIR / ".env")

DB_PATH = BACKEND_DIR / os.getenv("ESCALATION_DB_PATH", "app/data/escalations.db")


@contextmanager
def get_connection():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(DB_PATH), timeout=10)

    connection.row_factory = sqlite3.Row

    try:
        yield connection

        connection.commit()

    except Exception:
        connection.rollback()

        raise

    finally:
        connection.close()


def initialize_escalation_db() -> None:

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS escalations (
                escalation_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                request_json TEXT NOT NULL,

                status TEXT NOT NULL CHECK (
                    status IN (
                        'pending_approval',
                        'approved',
                        'sending',
                        'sent',
                        'failed',
                        'cancelled',
                        'unknown'
                    )
                ),

                created_at TEXT NOT NULL,
                approved_at TEXT,
                execution_started_at TEXT,
                sent_at TEXT,

                attempt_count INTEGER NOT NULL
                    DEFAULT 0 CHECK (attempt_count >= 0),

                last_error TEXT
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
                idx_escalations_session_id
            ON escalations(session_id)
        """)

        columns = connection.execute("PRAGMA table_info(escalations)").fetchall()

        column_names = {column["name"] for column in columns}

        if "execution_started_at" not in column_names:
            connection.execute("""
                ALTER TABLE escalations
                ADD COLUMN execution_started_at TEXT
            """)
