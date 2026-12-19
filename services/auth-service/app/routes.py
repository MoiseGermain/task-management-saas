from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from flask import Blueprint, current_app, request

from app.extensions import db
from app.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not username or not email or not password:
        return {"error": "Username, email, and password are required"}, 400

    if len(password) < 8:
        return {"error": "Password must contain at least 8 characters"}, 400

    if User.query.filter(
        db.or_(User.username == username, User.email == email)
    ).first():
        return {"error": "Username or email already exists"}, 409

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    user = User(
        username=username,
        email=email,
        password_hash=password_hash
    )

    db.session.add(user)
    db.session.commit()

    return {"message": "User registered successfully", "user": user.to_dict()}, 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return {"error": "Email and password are required"}, 400

    user = User.query.filter_by(email=email).first()

    if not user or not bcrypt.checkpw(
        password.encode("utf-8"),
        user.password_hash.encode("utf-8")
    ):
        return {"error": "Invalid email or password"}, 401

    expiration = datetime.now(timezone.utc) + timedelta(
        hours=current_app.config["JWT_EXPIRATION_HOURS"]
    )

    token = jwt.encode(
        {
            "sub": str(user.id),
            "email": user.email,
            "exp": expiration
        },
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"]
    )

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "Bearer",
        "user": user.to_dict()
    }, 200
