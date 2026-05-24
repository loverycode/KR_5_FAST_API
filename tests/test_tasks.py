import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import get_storage

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_storage():
    storage = get_storage()
    storage.clear()
    yield

def test_create_task_success():
    response = client.post("/tasks", json={"title": "Test Task", "priority": 3}, headers={"X-User-Id": "10"})
    assert response.status_code == 201

def test_create_task_title_too_short():
    response = client.post("/tasks", json={"title": "ab", "priority": 3}, headers={"X-User-Id": "10"})
    assert response.status_code == 422

def test_create_task_no_auth():
    response = client.post("/tasks", json={"title": "Test", "priority": 3})
    assert response.status_code == 401

def test_user_sees_only_own_tasks():
    client.post("/tasks", json={"title": "User10 Task", "priority": 1}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "User20 Task", "priority": 1}, headers={"X-User-Id": "20"})
    response = client.get("/tasks", headers={"X-User-Id": "10"})
    assert len(response.json()) == 1

def test_filter_tasks():
    client.post("/tasks", json={"title": "Todo", "status": "todo", "priority": 2}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Done", "status": "done", "priority": 4}, headers={"X-User-Id": "10"})
    response = client.get("/tasks?status=todo", headers={"X-User-Id": "10"})
    assert len(response.json()) == 1
    response = client.get("/tasks?min_priority=3", headers={"X-User-Id": "10"})
    assert len(response.json()) == 1

def test_update_status():
    create = client.post("/tasks", json={"title": "Update", "priority": 2}, headers={"X-User-Id": "10"})
    task_id = create.json()["id"]
    response = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers={"X-User-Id": "10"})
    assert response.status_code == 200
    assert response.json()["status"] == "done"

def test_get_others_task_404():
    create = client.post("/tasks", json={"title": "Others", "priority": 2}, headers={"X-User-Id": "10"})
    task_id = create.json()["id"]
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404

def test_delete_task():
    create = client.post("/tasks", json={"title": "Delete", "priority": 2}, headers={"X-User-Id": "10"})
    task_id = create.json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 204

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
