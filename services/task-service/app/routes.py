from functools import wraps

import jwt
from flask import Blueprint, current_app, g, request

from app.extensions import db
from app.models import Task

tasks_bp = Blueprint("tasks", __name__)

VALID_STATUSES = {"pending", "in_progress", "completed"}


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
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=[current_app.config["JWT_ALGORITHM"]]
            )

            g.user_id = int(payload["sub"])

        except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
            return {"error": "Invalid or expired token"}, 401

        return f(*args, **kwargs)

    return decorated


@tasks_bp.post("/")
@require_auth
def create_task():
    data = request.get_json(silent=True) or {}

    title = data.get("title")
    description = data.get("description", "")
    status = data.get("status", "pending")

    if not isinstance(title, str) or not title.strip():
        return {"error": "A valid task title is required"}, 400

    if len(title.strip()) > 200:
        return {"error": "Task title cannot exceed 200 characters"}, 400

    if not isinstance(description, str):
        return {"error": "Description must be text"}, 400

    if not isinstance(status, str) or status not in VALID_STATUSES:
        return {"error": "Invalid task status"}, 400

    task = Task(
        user_id=g.user_id,
        title=title.strip(),
        description=description,
        status=status
    )

    db.session.add(task)
    db.session.commit()

    return {"message": "Task created", "task": task.to_dict()}, 201


@tasks_bp.get("/")
@require_auth
def get_tasks():
    tasks = Task.query.filter_by(user_id=g.user_id).all()

    return {
        "tasks": [task.to_dict() for task in tasks],
        "count": len(tasks)
    }, 200


@tasks_bp.get("/<int:task_id>")
@require_auth
def get_task(task_id):
    task = Task.query.filter_by(
        id=task_id,
        user_id=g.user_id
    ).first()

    if not task:
        return {"error": "Task not found"}, 404

    return {"task": task.to_dict()}, 200


@tasks_bp.put("/<int:task_id>")
@require_auth
def update_task(task_id):
    task = Task.query.filter_by(
        id=task_id,
        user_id=g.user_id
    ).first()

    if not task:
        return {"error": "Task not found"}, 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return {"error": "A valid JSON body is required"}, 400

    if "title" in data:
        title = data["title"]

        if not isinstance(title, str) or not title.strip():
            return {"error": "A valid task title is required"}, 400

        if len(title.strip()) > 200:
            return {"error": "Task title cannot exceed 200 characters"}, 400

        task.title = title.strip()

    if "description" in data:
        if not isinstance(data["description"], str):
            return {"error": "Description must be text"}, 400

        task.description = data["description"]

    if "status" in data:
        if not isinstance(data["status"], str) or data["status"] not in VALID_STATUSES:
            return {"error": "Invalid task status"}, 400

        task.status = data["status"]

    db.session.commit()

    return {"message": "Task updated", "task": task.to_dict()}, 200


@tasks_bp.delete("/<int:task_id>")
@require_auth
def delete_task(task_id):
    task = Task.query.filter_by(
        id=task_id,
        user_id=g.user_id
    ).first()

    if not task:
        return {"error": "Task not found"}, 404

    db.session.delete(task)
    db.session.commit()

    return {"message": "Task deleted"}, 200
