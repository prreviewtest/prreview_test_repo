import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import List, Optional
from models import Task, Priority


class TaskStore:
    def __init__(self, path: str = "tasks.db"):
        self.path = Path(path)
        self._init_db()

    def _init_db(self):
        with self._conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    done INTEGER NOT NULL DEFAULT 0,
                    priority TEXT NOT NULL DEFAULT 'medium',
                    created_at TEXT NOT NULL,
                    notes TEXT
                )
            """)

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def add(self, task: Task):
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO tasks (id, title, done, priority, created_at, notes) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (task.id, task.title, int(task.done), task.priority.value,
                 task.created_at.isoformat(), task.notes),
            )

    def get(self, task_id: str) -> Optional[Task]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
        return _row_to_task(row) if row else None

    def list_all(self, priority: Optional[Priority] = None) -> List[Task]:
        with self._conn() as conn:
            if priority:
                rows = conn.execute(
                    "SELECT * FROM tasks WHERE priority = ? ORDER BY created_at",
                    (priority.value,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM tasks ORDER BY created_at"
                ).fetchall()
        return [_row_to_task(r) for r in rows]

    def update(self, task: Task):
        with self._conn() as conn:
            cur = conn.execute(
                "UPDATE tasks SET title=?, done=?, priority=?, notes=? WHERE id=?",
                (task.title, int(task.done), task.priority.value, task.notes, task.id),
            )
        if cur.rowcount == 0:
            raise KeyError(f"Task {task.id} not found")

    def delete(self, task_id: str):
        with self._conn() as conn:
            cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cur.rowcount == 0:
            raise KeyError(f"Task {task_id} not found")


def _row_to_task(row: sqlite3.Row) -> Task:
    from datetime import datetime
    return Task(
        id=row["id"],
        title=row["title"],
        done=bool(row["done"]),
        priority=Priority(row["priority"]),
        created_at=datetime.fromisoformat(row["created_at"]),
        notes=row["notes"],
    )
