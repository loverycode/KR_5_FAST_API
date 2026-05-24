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
    storage.clear()

def test_users_me():
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}

def test_no_auth_header():
    response = client.get("/users/me")
    assert response.status_code == 401

def test_user_cannot_access_admin():
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403

def test_admin_stats():
    # Создаём задачи с корректными названиями (минимум 3 символа)
    response1 = client.post("/tasks", json={"title": "Task One", "priority": 1}, headers={"X-User-Id": "10"})
    response2 = client.post("/tasks", json={"title": "Task Two", "status": "done", "priority": 2}, headers={"X-User-Id": "20"})
    
    # Проверяем, что задачи создались
    assert response1.status_code == 201
    assert response2.status_code == 201
    
    # Админ запрашивает статистику
    response = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 2

def test_user_cannot_delete_others_task():
    create = client.post("/tasks", json={"title": "My Task", "priority": 2}, headers={"X-User-Id": "10"})
    task_id = create.json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404

def test_admin_can_delete_any_task():
    create = client.post("/tasks", json={"title": "Delete Task", "priority": 2}, headers={"X-User-Id": "10"})
    task_id = create.json()["id"]
    response = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 204
