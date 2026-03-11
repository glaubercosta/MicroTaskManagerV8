from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "tasks.db"


def _ensure_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              title TEXT NOT NULL,
              description TEXT NOT NULL DEFAULT '',
              completed INTEGER NOT NULL DEFAULT 0,
              parent_id INTEGER NULL REFERENCES tasks(id) ON DELETE CASCADE,
              depth INTEGER NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


@contextmanager
def _db() -> Any:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = ""
    parent_id: int | None = None


class TaskPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    completed: bool | None = None


@dataclass
class TaskRecord:
    id: int
    title: str
    description: str
    completed: bool
    parent_id: int | None
    depth: int


def _fetch_task(conn: sqlite3.Connection, task_id: int) -> TaskRecord | None:
    row = conn.execute(
        "SELECT id, title, description, completed, parent_id, depth FROM tasks WHERE id = ?",
        (task_id,),
    ).fetchone()
    if not row:
        return None
    return TaskRecord(
        id=int(row["id"]),
        title=str(row["title"]),
        description=str(row["description"]),
        completed=bool(row["completed"]),
        parent_id=int(row["parent_id"]) if row["parent_id"] is not None else None,
        depth=int(row["depth"]),
    )


def _delete_subtree(conn: sqlite3.Connection, task_id: int) -> None:
    children = conn.execute("SELECT id FROM tasks WHERE parent_id = ?", (task_id,)).fetchall()
    for child in children:
        _delete_subtree(conn, int(child["id"]))
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))


def _serialize(conn: sqlite3.Connection, task: TaskRecord) -> dict[str, Any]:
    children_rows = conn.execute(
        "SELECT id, title, description, completed, parent_id, depth FROM tasks WHERE parent_id = ? ORDER BY id ASC",
        (task.id,),
    ).fetchall()
    children = []
    for row in children_rows:
        child = TaskRecord(
            id=int(row["id"]),
            title=str(row["title"]),
            description=str(row["description"]),
            completed=bool(row["completed"]),
            parent_id=int(row["parent_id"]) if row["parent_id"] is not None else None,
            depth=int(row["depth"]),
        )
        children.append(_serialize(conn, child))
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "completed": task.completed,
        "parent_id": task.parent_id,
        "depth": task.depth,
        "children": children,
    }


app = FastAPI(title="MicroTaskManagerV8")

_ensure_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


@app.post("/tasks", status_code=201)
def create_task(payload: TaskCreate) -> dict[str, Any]:
    with _db() as conn:
        depth = 0
        if payload.parent_id is not None:
            parent = _fetch_task(conn, payload.parent_id)
            if not parent:
                raise HTTPException(status_code=404, detail="parent task not found")
            if parent.depth >= 2:
                raise HTTPException(status_code=400, detail="maximum hierarchy depth (2) exceeded")
            depth = parent.depth + 1
        row = conn.execute(
            "INSERT INTO tasks(title, description, completed, parent_id, depth) VALUES(?, ?, 0, ?, ?)",
            (payload.title.strip(), payload.description, payload.parent_id, depth),
        )
        conn.commit()
        created = _fetch_task(conn, int(row.lastrowid))
        return _serialize(conn, created)


@app.get("/tasks")
def list_tasks() -> list[dict[str, Any]]:
    with _db() as conn:
        roots = conn.execute(
            "SELECT id, title, description, completed, parent_id, depth FROM tasks WHERE parent_id IS NULL ORDER BY id ASC"
        ).fetchall()
        out: list[dict[str, Any]] = []
        for row in roots:
            record = TaskRecord(
                id=int(row["id"]),
                title=str(row["title"]),
                description=str(row["description"]),
                completed=bool(row["completed"]),
                parent_id=None,
                depth=int(row["depth"]),
            )
            out.append(_serialize(conn, record))
        return out


@app.patch("/tasks/{task_id}")
def update_task(task_id: int, payload: TaskPatch) -> dict[str, Any]:
    with _db() as conn:
        current = _fetch_task(conn, task_id)
        if not current:
            raise HTTPException(status_code=404, detail="task not found")

        title = current.title if payload.title is None else payload.title.strip()
        description = current.description if payload.description is None else payload.description
        completed = current.completed if payload.completed is None else bool(payload.completed)

        conn.execute(
            "UPDATE tasks SET title=?, description=?, completed=? WHERE id=?",
            (title, description, int(completed), task_id),
        )
        conn.commit()
        updated = _fetch_task(conn, task_id)
        return _serialize(conn, updated)


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int) -> dict[str, Any]:
    with _db() as conn:
        current = _fetch_task(conn, task_id)
        if not current:
            raise HTTPException(status_code=404, detail="task not found")
        _delete_subtree(conn, task_id)
        conn.commit()
        return {"deleted": task_id}