import json
import os
from pathlib import Path
from typing import List, Optional
from models import Task


class TaskStore:
    def __init__(self, path: str = "tasks.json"):
        self.path = Path(path)
        self._tasks: List[Task] = []
        self._load()

    def _load(self):
        if self.path.exists():
            with open(self.path) as f:
                data = json.load(f)
            self._tasks = [Task.from_dict(t) for t in data]

    def _save(self):
        with open(self.path, "w") as f:
            json.dump([t.to_dict() for t in self._tasks], f, indent=2)

    def add(self, task: Task):
        self._tasks.append(task)
        self._save()

    def get(self, task_id: str) -> Optional[Task]:
        return next((t for t in self._tasks if t.id == task_id), None)

    def list_all(self) -> List[Task]:
        return list(self._tasks)

    def update(self, task: Task):
        for i, t in enumerate(self._tasks):
            if t.id == task.id:
                self._tasks[i] = task
                self._save()
                return
        raise KeyError(f"Task {task.id} not found")

    def delete(self, task_id: str):
        before = len(self._tasks)
        self._tasks = [t for t in self._tasks if t.id != task_id]
        if len(self._tasks) == before:
            raise KeyError(f"Task {task_id} not found")
        self._save()
