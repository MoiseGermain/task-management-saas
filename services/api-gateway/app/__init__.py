from flask import Flask
from flask_cors import CORS
from prometheus_client import CollectorRegistry
from prometheus_flask_exporter import PrometheusMetrics

from app.config import Config
from app.routes import gateway_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": ["http://localhost:8080"]
            }
        },
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    )

    PrometheusMetrics(app, registry=CollectorRegistry())
    app.register_blueprint(gateway_bp)

    @app.get("/health")
    def health():
        return {
            "status": "healthy",
            "service": "api-gateway"
        }, 200

    return app
