"""Business rules. Knows nothing about HTTP or about which database is used."""
from typing import Optional

from .repository import TaskRepository


class ValidationError(ValueError):
    pass


class NotFound(LookupError):
    pass


class TaskService:
    def __init__(self, repo: TaskRepository):
        self.repo = repo

    @staticmethod
    def _clean_title(title) -> str:
        if not isinstance(title, str) or not title.strip():
            raise ValidationError("title is required and must be a non-empty string")
        return title.strip()

    def list(self):
        return self.repo.list()

    def get(self, task_id: int) -> dict:
        task = self.repo.get(task_id)
        if task is None:
            raise NotFound(f"Task {task_id} not found")
        return task

    def create(self, body) -> dict:
        title = self._clean_title(body.get("title") if isinstance(body, dict) else None)
        return self.repo.create(title)

    def update(self, task_id: int, body) -> dict:
        if not isinstance(body, dict) or not ("title" in body or "done" in body):
            raise ValidationError("body must include title and/or done")
        title: Optional[str] = self._clean_title(body["title"]) if "title" in body else None
        done = body.get("done")
        if "done" in body and not isinstance(done, bool):
            raise ValidationError("done must be true or false")
        task = self.repo.update(task_id, title, done)
        if task is None:
            raise NotFound(f"Task {task_id} not found")
        return task

    def delete(self, task_id: int) -> None:
        if not self.repo.delete(task_id):
            raise NotFound(f"Task {task_id} not found")
