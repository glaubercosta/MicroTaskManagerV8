from __future__ import annotations

import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SRC))

DB = ROOT / "data" / "tasks.db"
if DB.exists():
    DB.unlink()

from src.backend.app import app  # noqa: E402

client = TestClient(app)


def test_create_and_list_hierarchy() -> None:
    r1 = client.post("/tasks", json={"title": "Root"})
    assert r1.status_code == 200
    root = r1.json()

    r2 = client.post("/tasks", json={"title": "Child", "parent_id": root["id"]})
    assert r2.status_code == 200
    child = r2.json()

    r3 = client.post("/tasks", json={"title": "Grandchild", "parent_id": child["id"]})
    assert r3.status_code == 200

    listed = client.get("/tasks")
    assert listed.status_code == 200
    data = listed.json()
    assert len(data) == 1
    assert data[0]["title"] == "Root"
    assert data[0]["children"][0]["title"] == "Child"
    assert data[0]["children"][0]["children"][0]["title"] == "Grandchild"


def test_reject_depth_above_two() -> None:
    root = client.post("/tasks", json={"title": "R2"}).json()
    c1 = client.post("/tasks", json={"title": "C1", "parent_id": root["id"]}).json()
    c2 = client.post("/tasks", json={"title": "C2", "parent_id": c1["id"]}).json()

    blocked = client.post("/tasks", json={"title": "C3", "parent_id": c2["id"]})
    assert blocked.status_code == 400


def test_delete_is_cascade() -> None:
    root = client.post("/tasks", json={"title": "DeleteRoot"}).json()
    child = client.post("/tasks", json={"title": "DeleteChild", "parent_id": root["id"]}).json()
    client.post("/tasks", json={"title": "DeleteGrand", "parent_id": child["id"]})

    deleted = client.delete(f"/tasks/{root['id']}")
    assert deleted.status_code == 200

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert all(item["id"] != root["id"] for item in listed.json())


def test_toggle_completed_only_selected_task() -> None:
    root = client.post("/tasks", json={"title": "ToggleRoot"}).json()
    child = client.post("/tasks", json={"title": "ToggleChild", "parent_id": root["id"]}).json()

    upd = client.patch(f"/tasks/{child['id']}", json={"completed": True})
    assert upd.status_code == 200
    assert upd.json()["completed"] is True

    listed = client.get("/tasks").json()
    found_root = next(item for item in listed if item["id"] == root["id"])
    assert found_root["completed"] is False
