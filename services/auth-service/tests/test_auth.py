import jwt
import pytest

from app import create_app
from app.extensions import db


class TestConfig:
    TESTING = True
    SECRET_KEY = "test-secret"
    JWT_SECRET_KEY = "test-jwt-secret"
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRATION_HOURS = 24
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


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_user_registration(client):
    response = client.post(
        "/api/auth/register",
        json={
            "username": "moise",
            "email": "moise@example.com",
            "password": "SecurePass123"
        }
    )

    assert response.status_code == 201
    assert response.json["user"]["email"] == "moise@example.com"


def test_duplicate_registration(client):
    payload = {
        "username": "moise",
        "email": "moise@example.com",
        "password": "SecurePass123"
    }

    client.post("/api/auth/register", json=payload)
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 409


def test_login_success(client):
    client.post(
        "/api/auth/register",
        json={
            "username": "moise",
            "email": "moise@example.com",
            "password": "SecurePass123"
        }
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "moise@example.com",
            "password": "SecurePass123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json

    decoded = jwt.decode(
        response.json["access_token"],
        TestConfig.JWT_SECRET_KEY,
        algorithms=["HS256"]
    )

    assert decoded["email"] == "moise@example.com"


def test_login_invalid_password(client):
    client.post(
        "/api/auth/register",
        json={
            "username": "moise",
            "email": "moise@example.com",
            "password": "SecurePass123"
        }
    )

    response = client.post(
        "/api/auth/login",
        json={
            "email": "moise@example.com",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_registration_missing_fields(client):
    response = client.post(
        "/api/auth/register",
        json={"username": "moise"}
    )

    assert response.status_code == 400


def test_registration_short_password(client):
    response = client.post(
        "/api/auth/register",
        json={
            "username": "moise",
            "email": "moise@example.com",
            "password": "123"
        }
    )

    assert response.status_code == 400
