"""API tests. These run automatically in the CI pipeline we build next."""

import os

# Use a throwaway database for tests, set BEFORE the app is imported.
os.environ["DATABASE_URL"] = "sqlite:///./test_taskflow.db"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ready(client):
    r = client.get("/ready")
    assert r.status_code == 200
    assert r.json()["status"] == "ready"


def test_create_and_get_task(client):
    r = client.post("/tasks", json={"title": "Learn Docker"})
    assert r.status_code == 201
    task = r.json()
    assert task["title"] == "Learn Docker"
    assert task["done"] is False

    r = client.get(f"/tasks/{task['id']}")
    assert r.status_code == 200
    assert r.json()["title"] == "Learn Docker"


def test_list_tasks(client):
    client.post("/tasks", json={"title": "One"})
    client.post("/tasks", json={"title": "Two"})
    r = client.get("/tasks")
    assert r.status_code == 200
    assert [t["title"] for t in r.json()] == ["One", "Two"]


def test_update_task(client):
    task_id = client.post("/tasks", json={"title": "Write Terraform"}).json()["id"]
    r = client.patch(f"/tasks/{task_id}", json={"done": True})
    assert r.status_code == 200
    assert r.json()["done"] is True


def test_delete_task(client):
    task_id = client.post("/tasks", json={"title": "Temporary"}).json()["id"]
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_validation_rejects_empty_title(client):
    r = client.post("/tasks", json={"title": ""})
    assert r.status_code == 422


def test_missing_task_returns_404(client):
    assert client.get("/tasks/9999").status_code == 404
