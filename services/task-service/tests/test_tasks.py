import jwt
import pytest

from app import create_app
from app.extensions import db


class TestConfig:
    TESTING = True
    JWT_SECRET_KEY = "test-jwt-secret"
    JWT_ALGORITHM = "HS256"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


@pytest.fixture
def client():
    app = create_app(TestConfig)

    with app.app_context():
        db.create_all()

        with app.test_client() as client:
            yield client

        db.session.remove()
        db.drop_all()


def make_token(user_id):
    return jwt.encode(
        {"sub": str(user_id)},
        TestConfig.JWT_SECRET_KEY,
        algorithm="HS256"
    )


@pytest.fixture
def auth_headers():
    return {
        "Authorization": f"Bearer {make_token(1)}"
    }


def create_task(client, headers, title="Test Task"):
    return client.post(
        "/api/tasks/",
        headers=headers,
        json={
            "title": title,
            "description": "Test description"
        }
    )


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_create_task(client, auth_headers):
    response = create_task(client, auth_headers)

    assert response.status_code == 201
    assert response.json["task"]["title"] == "Test Task"
    assert response.json["task"]["status"] == "pending"


def test_get_all_tasks(client, auth_headers):
    create_task(client, auth_headers, "Task One")
    create_task(client, auth_headers, "Task Two")

    response = client.get(
        "/api/tasks/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json["count"] == 2


def test_get_single_task(client, auth_headers):
    created = create_task(client, auth_headers)
    task_id = created.json["task"]["id"]

    response = client.get(
        f"/api/tasks/{task_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json["task"]["id"] == task_id


def test_update_task(client, auth_headers):
    created = create_task(client, auth_headers)
    task_id = created.json["task"]["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        headers=auth_headers,
        json={
            "title": "Updated Task",
            "status": "completed"
        }
    )

    assert response.status_code == 200
    assert response.json["task"]["title"] == "Updated Task"
    assert response.json["task"]["status"] == "completed"


def test_delete_task(client, auth_headers):
    created = create_task(client, auth_headers)
    task_id = created.json["task"]["id"]

    response = client.delete(
        f"/api/tasks/{task_id}",
        headers=auth_headers
    )

    assert response.status_code == 200

    check = client.get(
        f"/api/tasks/{task_id}",
        headers=auth_headers
    )

    assert check.status_code == 404


def test_reject_unauthenticated_request(client):
    response = client.get("/api/tasks/")

    assert response.status_code == 401


def test_reject_invalid_token(client):
    response = client.get(
        "/api/tasks/",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


def test_users_cannot_access_other_users_tasks(client, auth_headers):
    created = create_task(client, auth_headers)
    task_id = created.json["task"]["id"]

    another_user_headers = {
        "Authorization": f"Bearer {make_token(2)}"
    }

    response = client.get(
        f"/api/tasks/{task_id}",
        headers=another_user_headers
    )

    assert response.status_code == 404


def test_reject_invalid_task_status(client, auth_headers):
    response = client.post(
        "/api/tasks/",
        headers=auth_headers,
        json={
            "title": "Invalid Task",
            "status": "unknown"
        }
    )

    assert response.status_code == 400


def test_reject_empty_task_title(client, auth_headers):
    response = client.post(
        "/api/tasks/",
        headers=auth_headers,
        json={"title": ""}
    )

    assert response.status_code == 400
