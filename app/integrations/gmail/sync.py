import sqlite3
from pathlib import Path

class GmailSyncStore:

    def __init__(self, db_path: str = "data/gmail_sync.db"):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._initialize()

    def _connect(self):

        return sqlite3.connect(
            self.db_path
        )

    def _initialize(self):

        with self._connect() as conn:

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS gmail_sync (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    history_id TEXT NOT NULL
                )
                """
            )

            conn.commit()

    def get_history_id(self):

        with self._connect() as conn:

            row = conn.execute(
                """
                SELECT history_id
                FROM gmail_sync
                WHERE id = 1
                """
            ).fetchone()

            if row is None:
                return None

            return row[0]

    def save_history_id(self, history_id: str):

        with self._connect() as conn:

            conn.execute(
                """
                INSERT INTO gmail_sync (
                    id,
                    history_id
                )
                VALUES (1, ?)
                ON CONFLICT(id)
                DO UPDATE SET
                    history_id = excluded.history_id
                """,
                (history_id,)
            )

            conn.commit()