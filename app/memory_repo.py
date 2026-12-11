"""The original in-memory store (kept so you can see the swap is one line)."""
from typing import Optional

SEED = [
    {"id": 1, "title": "Learn HTTP methods", "done": True},
    {"id": 2, "title": "Run Postgres in Docker", "done": False},
    {"id": 3, "title": "Publish to GitHub", "done": False},
]


class MemoryTaskRepository:
    def __init__(self):
        self._tasks = [dict(t) for t in SEED]

    def list(self) -> list[dict]:
        return [dict(t) for t in self._tasks]

    def get(self, task_id: int) -> Optional[dict]:
        return next((dict(t) for t in self._tasks if t["id"] == task_id), None)

    def create(self, title: str) -> dict:
        new_id = max((t["id"] for t in self._tasks), default=0) + 1
        task = {"id": new_id, "title": title, "done": False}
        self._tasks.append(task)
        return dict(task)

    def update(self, task_id, title, done):
        for t in self._tasks:
            if t["id"] == task_id:
                if title is not None:
                    t["title"] = title
                if done is not None:
                    t["done"] = done
                return dict(t)
        return None

    def delete(self, task_id: int) -> bool:
        before = len(self._tasks)
        self._tasks = [t for t in self._tasks if t["id"] != task_id]
        return len(self._tasks) != before
