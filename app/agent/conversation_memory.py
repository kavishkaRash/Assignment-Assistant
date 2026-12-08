import sqlite3
import uuid

from pathlib import Path
from datetime import datetime, timezone
from typing import Any



class ConversationMemory:
    """
    Stores and retrieves conversation history using SQLite.
    Each conversation is maintained in a separate session.
    """

    def __init__(self, database_path: str | None = None):

        if database_path is None:
            project_root = Path(__file__).resolve().parents[2]

            database_path = (
                project_root
                / "Knowledge-Base"
                / "database"
                / "conversation_memory.db"
            )

        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._initialize_database()

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize_database(self):

        with self._connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,

                    FOREIGN KEY (session_id)
                    REFERENCES conversations(session_id)
                    ON DELETE CASCADE
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_messages_session_id
                ON messages(session_id, id)
            """)

    def create_session(self) -> str:

        session_id = str(uuid.uuid4())
        timestamp = datetime.now(timezone.utc).isoformat()

        with self._connect() as connection:

            connection.execute("""
                INSERT INTO conversations (
                    session_id,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?)
            """, (
                session_id,
                timestamp,
                timestamp
            ))

        return session_id

    def session_exists(self, session_id: str) -> bool:

        with self._connect() as connection:

            result = connection.execute("""
                SELECT 1
                FROM conversations
                WHERE session_id = ?
            """, (session_id,)).fetchone()

        return result is not None

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str
    ) -> dict[str, Any]:

        if not session_id:
            raise ValueError("A valid session ID is required.")

        if role not in {"user", "assistant"}:
            raise ValueError("Invalid message role.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Message content cannot be empty.")

        timestamp = datetime.now(timezone.utc).isoformat()

        with self._connect() as connection:

            exists = connection.execute("""
                SELECT 1
                FROM conversations
                WHERE session_id = ?
            """, (session_id,)).fetchone()

            if exists is None:
                raise ValueError("Conversation session does not exist.")

            cursor = connection.execute("""
                INSERT INTO messages (
                    session_id,
                    role,
                    content,
                    created_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                session_id,
                role,
                content.strip(),
                timestamp
            ))

            connection.execute("""
                UPDATE conversations
                SET updated_at = ?
                WHERE session_id = ?
            """, (timestamp, session_id))

            message_id = cursor.lastrowid

        return {
            "id": message_id,
            "session_id": session_id,
            "role": role,
            "content": content.strip(),
            "created_at": timestamp
        }

    def get_history(
        self,
        session_id: str,
        limit: int = 12
    ) -> list[dict[str, Any]]:

        if limit < 1 or limit > 100:
            raise ValueError("History limit must be between 1 and 100.")

        with self._connect() as connection:

            rows = connection.execute("""
                SELECT id, role, content, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
            """, (session_id, limit)).fetchall()

        return [
            dict(row)
            for row in reversed(rows)
        ]

    def clear_session(self, session_id: str) -> bool:

        with self._connect() as connection:

            cursor = connection.execute("""
                DELETE FROM conversations
                WHERE session_id = ?
            """, (session_id,))

        return cursor.rowcount > 0

    def get_session_info(
        self,
        session_id: str
    ) -> dict[str, Any] | None:

        with self._connect() as connection:

            row = connection.execute("""
                SELECT
                    c.session_id,
                    c.created_at,
                    c.updated_at,
                    COUNT(m.id) AS message_count
                FROM conversations c
                LEFT JOIN messages m
                    ON c.session_id = m.session_id
                WHERE c.session_id = ?
                GROUP BY c.session_id
            """, (session_id,)).fetchone()

        return dict(row) if row else None