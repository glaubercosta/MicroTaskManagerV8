from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SRC))

import src.backend.app as app_module  # noqa: E402
from src.backend.app import app  # noqa: E402


@pytest.fixture(autouse=True)
def isolate_db(tmp_path, monkeypatch):
    """Give every test its own empty SQLite database."""
    db = tmp_path / "tasks.db"
    monkeypatch.setattr(app_module, "DB_PATH", db)
    app_module._ensure_db()
    yield


@pytest.fixture()
def client():
    return TestClient(app)


def test_create_and_list_hierarchy(client) -> None:
    r1 = client.post("/tasks", json={"title": "Root"})
    assert r1.status_code == 201
    root = r1.json()

    r2 = client.post("/tasks", json={"title": "Child", "parent_id": root["id"]})
    assert r2.status_code == 201
    child = r2.json()

    r3 = client.post("/tasks", json={"title": "Grandchild", "parent_id": child["id"]})
    assert r3.status_code == 201

    listed = client.get("/tasks")
    assert listed.status_code == 200
    data = listed.json()
    assert len(data) == 1
    assert data[0]["title"] == "Root"
    assert data[0]["children"][0]["title"] == "Child"
    assert data[0]["children"][0]["children"][0]["title"] == "Grandchild"


def test_reject_depth_above_two(client) -> None:
    root = client.post("/tasks", json={"title": "R2"}).json()
    c1 = client.post("/tasks", json={"title": "C1", "parent_id": root["id"]}).json()
    c2 = client.post("/tasks", json={"title": "C2", "parent_id": c1["id"]}).json()

    blocked = client.post("/tasks", json={"title": "C3", "parent_id": c2["id"]})
    assert blocked.status_code == 400


def test_delete_is_cascade(client) -> None:
    root = client.post("/tasks", json={"title": "DeleteRoot"}).json()
    child = client.post("/tasks", json={"title": "DeleteChild", "parent_id": root["id"]}).json()
    client.post("/tasks", json={"title": "DeleteGrand", "parent_id": child["id"]})

    deleted = client.delete(f"/tasks/{root['id']}")
    assert deleted.status_code == 200

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert all(item["id"] != root["id"] for item in listed.json())


def test_toggle_completed_only_selected_task(client) -> None:
    root = client.post("/tasks", json={"title": "ToggleRoot"}).json()
    child = client.post("/tasks", json={"title": "ToggleChild", "parent_id": root["id"]}).json()

    upd = client.patch(f"/tasks/{child['id']}", json={"completed": True})
    assert upd.status_code == 200
    assert upd.json()["completed"] is True

    listed = client.get("/tasks").json()
    found_root = next(item for item in listed if item["id"] == root["id"])
    assert found_root["completed"] is False


def test_update_nonexistent_task_returns_404(client) -> None:
    res = client.patch("/tasks/99999", json={"title": "Ghost"})
    assert res.status_code == 404


def test_delete_nonexistent_task_returns_404(client) -> None:
    res = client.delete("/tasks/99999")
    assert res.status_code == 404


def test_create_with_nonexistent_parent_returns_404(client) -> None:
    res = client.post("/tasks", json={"title": "Orphan", "parent_id": 99999})
    assert res.status_code == 404


def test_create_task_strips_whitespace_from_title(client) -> None:
    res = client.post("/tasks", json={"title": "  Padded  "})
    assert res.status_code == 201
    assert res.json()["title"] == "Padded"

