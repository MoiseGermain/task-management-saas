import os


class Config:
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        "development-jwt-secret-change-me"
    )
    JWT_ALGORITHM = "HS256"

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/task_management"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
