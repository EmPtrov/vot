"""Интеграционни тестове: изискват работеща PostgreSQL и DB_PASSWORD."""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_ready(client):
    assert client.get("/ready").status_code == 200


def test_task_lifecycle(client):
    created = client.post("/api/tasks", json={"title": "Тест"})
    assert created.status_code == 201
    url = f"/api/tasks/{created.json()['id']}"

    updated = client.put(url, json={"title": "Тест", "done": True})
    assert updated.json()["done"] is True
    assert updated.json() in client.get("/api/tasks").json()

    assert client.delete(url).status_code == 204
    assert client.delete(url).status_code == 404
