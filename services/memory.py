import sqlite3
from pathlib import Path


class ChatMemory:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._setup()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _setup(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contact TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS processed_messages (
                    message_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_messages_contact_id ON messages(contact, id)"
            )

    def is_processed(self, message_id: str) -> bool:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM processed_messages WHERE message_id = ?",
                (message_id,),
            ).fetchone()
        return row is not None

    def mark_processed(self, message_id: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO processed_messages(message_id) VALUES (?)",
                (message_id,),
            )

    def add_message(self, contact: str, role: str, content: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO messages(contact, role, content) VALUES (?, ?, ?)",
                (contact, role, content),
            )

    def get_history(self, contact: str, limit: int) -> list[dict[str, str]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT role, content
                FROM messages
                WHERE contact = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (contact, limit),
            ).fetchall()

        return [
            {"role": row["role"], "content": row["content"]}
            for row in reversed(rows)
            if row["role"] in {"user", "assistant"}
        ]

    def get_stats(self) -> dict[str, int]:
        with self._connect() as connection:
            total_messages = connection.execute(
                "SELECT COUNT(*) AS total FROM messages"
            ).fetchone()["total"]
            total_contacts = connection.execute(
                "SELECT COUNT(DISTINCT contact) AS total FROM messages"
            ).fetchone()["total"]
            user_messages = connection.execute(
                "SELECT COUNT(*) AS total FROM messages WHERE role = 'user'"
            ).fetchone()["total"]
            assistant_messages = connection.execute(
                "SELECT COUNT(*) AS total FROM messages WHERE role = 'assistant'"
            ).fetchone()["total"]

        return {
            "total_messages": total_messages,
            "total_contacts": total_contacts,
            "user_messages": user_messages,
            "assistant_messages": assistant_messages,
        }

    def get_recent_messages(self, limit: int = 20) -> list[dict[str, str]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT contact, role, content, created_at
                FROM messages
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            {
                "contact": row["contact"],
                "role": row["role"],
                "content": row["content"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]
