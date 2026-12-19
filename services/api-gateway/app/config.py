import os


class Config:
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        "development-jwt-secret-change-me"
    )

    JWT_ALGORITHM = "HS256"

    AUTH_SERVICE_URL = os.getenv(
        "AUTH_SERVICE_URL",
        "http://localhost:5001"
    )

    TASK_SERVICE_URL = os.getenv(
        "TASK_SERVICE_URL",
        "http://localhost:5002"
    )

    REQUEST_TIMEOUT = 10
