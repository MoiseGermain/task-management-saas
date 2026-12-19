from functools import wraps

import jwt
import requests

from flask import Blueprint, current_app, request

gateway_bp = Blueprint("gateway", __name__)


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")

        if not authorization.startswith("Bearer "):
            return {"error": "Authentication required"}, 401

        token = authorization.split(" ", 1)[1].strip()

        if not token:
            return {"error": "Invalid token"}, 401

        try:
            jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=[current_app.config["JWT_ALGORITHM"]]
            )
        except jwt.InvalidTokenError:
            return {"error": "Invalid or expired token"}, 401

        return f(*args, **kwargs)

    return decorated


def forward_request(base_url, path=""):
    url = f"{base_url.rstrip('/')}/{path.lstrip('/')}"

    headers = {}

    authorization = request.headers.get("Authorization")
    if authorization:
        headers["Authorization"] = authorization

    try:
        response = requests.request(
            method=request.method,
            url=url,
            params=request.args,
            json=request.get_json(silent=True),
            headers=headers,
            timeout=current_app.config["REQUEST_TIMEOUT"]
        )

        return (
            response.content,
            response.status_code,
            {"Content-Type": response.headers.get(
                "Content-Type", "application/json"
            )}
        )

    except requests.exceptions.Timeout:
        return {"error": "Backend service timed out"}, 504

    except requests.exceptions.RequestException:
        return {"error": "Backend service unavailable"}, 502


@gateway_bp.route(
    "/api/auth/<path:path>",
    methods=["GET", "POST", "PUT", "DELETE"]
)
def auth_proxy(path):
    return forward_request(
        current_app.config["AUTH_SERVICE_URL"],
        f"/api/auth/{path}"
    )


@gateway_bp.route(
    "/api/tasks",
    defaults={"path": ""},
    methods=["GET", "POST"]
)
@gateway_bp.route(
    "/api/tasks/<path:path>",
    methods=["GET", "POST", "PUT", "DELETE"]
)
@require_auth
def task_proxy(path):
    task_path = f"/api/tasks/{path}" if path else "/api/tasks/"

    return forward_request(
        current_app.config["TASK_SERVICE_URL"],
        task_path
    )
