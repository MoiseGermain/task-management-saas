import jwt
import pytest

from app import create_app
from unittest.mock import patch, Mock


class TestConfig:
    TESTING = True
    JWT_SECRET_KEY = "test-jwt-secret"
    JWT_ALGORITHM = "HS256"
    AUTH_SERVICE_URL = "http://auth-service:5001"
    TASK_SERVICE_URL = "http://task-service:5002"
    REQUEST_TIMEOUT = 10


@pytest.fixture
def client():
    app = create_app(TestConfig)

    with app.test_client() as client:
        yield client


@pytest.fixture
def auth_headers():
    token = jwt.encode(
        {"sub": "1"},
        TestConfig.JWT_SECRET_KEY,
        algorithm="HS256"
    )
    return {"Authorization": f"Bearer {token}"}


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["service"] == "api-gateway"


def test_auth_registration_forwarding(client):
    mock_response = Mock()
    mock_response.content = b'{"message":"User registered"}'
    mock_response.status_code = 201
    mock_response.headers = {"Content-Type": "application/json"}

    with patch("app.routes.requests.request", return_value=mock_response) as mock:
        response = client.post(
            "/api/auth/register",
            json={"username": "moise"}
        )

    assert response.status_code == 201
    assert mock.called
    assert mock.call_args.kwargs["url"] == (
        "http://auth-service:5001/api/auth/register"
    )


def test_task_request_requires_authentication(client):
    response = client.get("/api/tasks")

    assert response.status_code == 401


def test_task_request_rejects_invalid_token(client):
    response = client.get(
        "/api/tasks",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


def test_task_request_forwarding(client, auth_headers):
    mock_response = Mock()
    mock_response.content = b'{"tasks":[],"count":0}'
    mock_response.status_code = 200
    mock_response.headers = {"Content-Type": "application/json"}

    with patch("app.routes.requests.request", return_value=mock_response) as mock:
        response = client.get(
            "/api/tasks",
            headers=auth_headers
        )

    assert response.status_code == 200
    assert mock.called
    assert mock.call_args.kwargs["url"] == (
        "http://task-service:5002/api/tasks/"
    )


def test_task_request_forwards_authorization(client, auth_headers):
    mock_response = Mock()
    mock_response.content = b'{"tasks":[]}'
    mock_response.status_code = 200
    mock_response.headers = {"Content-Type": "application/json"}

    with patch("app.routes.requests.request", return_value=mock_response) as mock:
        client.get("/api/tasks", headers=auth_headers)

    forwarded_headers = mock.call_args.kwargs["headers"]

    assert forwarded_headers["Authorization"] == (
        auth_headers["Authorization"]
    )


def test_backend_timeout_returns_504(client, auth_headers):
    import requests

    with patch(
        "app.routes.requests.request",
        side_effect=requests.exceptions.Timeout
    ):
        response = client.get(
            "/api/tasks",
            headers=auth_headers
        )

    assert response.status_code == 504


def test_backend_unavailable_returns_502(client, auth_headers):
    import requests

    with patch(
        "app.routes.requests.request",
        side_effect=requests.exceptions.ConnectionError
    ):
        response = client.get(
            "/api/tasks",
            headers=auth_headers
        )

    assert response.status_code == 502
