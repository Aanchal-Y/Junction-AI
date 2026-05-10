"""JWT authentication middleware — `@require_auth` decorator for protected routes."""
from functools import wraps
from flask import request, jsonify, g
from services.auth_service import AuthService


def _extract_token():
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth[7:].strip()
    # also accept ?token=... and X-Auth-Token for convenience
    return request.args.get("token") or request.headers.get("X-Auth-Token", "")


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _extract_token()
        if not token:
            return jsonify({"error": "missing token"}), 401
        payload = AuthService.decode_token(token)
        if not payload or payload.get("_error"):
            err = (payload or {}).get("_error", "invalid")
            return jsonify({"error": f"token {err}"}), 401
        g.user = {
            "id": payload.get("sub"),
            "email": payload.get("email"),
            "username": payload.get("username"),
        }
        return fn(*args, **kwargs)
    return wrapper


def optional_auth(fn):
    """Decorator that populates g.user if token present, but doesn't reject if absent."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _extract_token()
        g.user = None
        if token:
            payload = AuthService.decode_token(token)
            if payload and not payload.get("_error"):
                g.user = {"id": payload.get("sub"), "email": payload.get("email"),
                          "username": payload.get("username")}
        return fn(*args, **kwargs)
    return wrapper
