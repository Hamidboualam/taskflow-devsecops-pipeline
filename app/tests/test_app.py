import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    # Chaque test utilise une base de donnees temporaire et vide
    app = create_app(database_path=str(tmp_path / "test.db"))
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_create_and_list_task(client):
    res = client.post("/api/tasks", json={"title": "Apprendre Docker"})
    assert res.status_code == 201

    tasks = client.get("/api/tasks").get_json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Apprendre Docker"
    assert tasks[0]["done"] is False


def test_create_task_without_title(client):
    res = client.post("/api/tasks", json={"title": ""})
    assert res.status_code == 400


def test_toggle_task(client):
    task = client.post("/api/tasks", json={"title": "Test"}).get_json()
    res = client.patch(f"/api/tasks/{task['id']}")
    assert res.get_json()["done"] is True


def test_delete_task(client):
    task = client.post("/api/tasks", json={"title": "A supprimer"}).get_json()
    assert client.delete(f"/api/tasks/{task['id']}").status_code == 204
    assert client.get("/api/tasks").get_json() == []
