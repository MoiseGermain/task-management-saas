from flask import Flask
from prometheus_client import CollectorRegistry
from prometheus_flask_exporter import PrometheusMetrics

from app.config import Config
from app.extensions import db


def create_app(config_class=Config):
    app = Flask(__name__)
    PrometheusMetrics(app, registry=CollectorRegistry())
    app.config.from_object(config_class)

    db.init_app(app)

    from app.routes import tasks_bp
    app.register_blueprint(tasks_bp, url_prefix="/api/tasks")

    @app.get("/health")
    def health():
        return {
            "status": "healthy",
            "service": "task-service"
        }, 200

    return app
