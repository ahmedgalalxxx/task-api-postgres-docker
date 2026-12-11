"""Postgres implementation of TaskRepository. Plain SQL, no ORM."""
from typing import Optional

import psycopg
from psycopg.rows import dict_row


class PostgresTaskRepository:
    def __init__(self, dsn: str):
        self.dsn = dsn

    def _conn(self):
        return psycopg.connect(self.dsn, row_factory=dict_row)

    def list(self) -> list[dict]:
        with self._conn() as c:
            return c.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()

    def get(self, task_id: int) -> Optional[dict]:
        with self._conn() as c:
            return c.execute("SELECT id, title, done FROM tasks WHERE id = %s", (task_id,)).fetchone()

    def create(self, title: str) -> dict:
        with self._conn() as c:
            return c.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done", (title,)
            ).fetchone()

    def update(self, task_id: int, title: Optional[str], done: Optional[bool]) -> Optional[dict]:
        with self._conn() as c:
            return c.execute(
                "UPDATE tasks SET title = COALESCE(%s, title), done = COALESCE(%s, done) "
                "WHERE id = %s RETURNING id, title, done",
                (title, done, task_id),
            ).fetchone()

    def delete(self, task_id: int) -> bool:
        with self._conn() as c:
            return c.execute("DELETE FROM tasks WHERE id = %s", (task_id,)).rowcount > 0
