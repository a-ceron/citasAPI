import os
import datetime
from functools import wraps
from flask import request, jsonify, current_app
import jwt

# Nota: este ejemplo usa un usuario ficticio. Integrar con tu modelo User real.
USERS = {
    "admin": {"password": "adminpass", "role": "admin"},
    "doctor": {"password": "docpass", "role": "doctor"},
}


def generate_token(username, role, expires_in=3600):
    payload = {
        "sub": username,
        "role": role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(seconds=expires_in),
    }
    secret = os.getenv("SECRET_KEY", "supersecretkey")
    return jwt.encode(payload, secret, algorithm="HS256")


def login(username, password):
    user = USERS.get(username)
    if not user or user["password"] != password:
        raise ValueError("Invalid credentials")
    token = generate_token(username, user["role"])
    return token


def jwt_required(role=None):
    """Decorator para proteger endpoints con JWT y roles opcionales."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # 🔹 Saltar autenticación si está desactivada (modo test)
            if current_app.config.get("DISABLE_AUTH", False):
                return f(*args, **kwargs)

            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return jsonify({"error": "Missing or invalid Authorization header"}), 401

            token = auth_header.split(" ")[1]
            secret = os.getenv("SECRET_KEY", "supersecretkey")

            try:
                payload = jwt.decode(token, secret, algorithms=["HS256"])
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token expired"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "Invalid token"}), 401

            if role and payload.get("role") != role:
                return jsonify({"error": "Forbidden"}), 403

            request.current_user = payload["sub"]
            request.current_role = payload["role"]
            return f(*args, **kwargs)
        return wrapper
    return decorator
