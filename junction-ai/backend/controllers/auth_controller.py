"""Auth controller — signup and login handlers."""
from flask import request, jsonify, g
from services.auth_service import AuthService
from models import user_model
from middleware.validation import validate_signup, validate_login


def signup():
    data = request.get_json(silent=True) or {}
    ok, err = validate_signup(data)
    if not ok:
        return jsonify({"error": err}), 400

    username = data["username"].strip()
    email = data["email"].strip().lower()
    password = data["password"]

    if user_model.email_exists(email):
        return jsonify({"error": "email already registered"}), 409

    pw_hash = AuthService.hash_password(password)
    uid = user_model.create_user(username, email, pw_hash)

    token = AuthService.generate_token(uid, email, username)
    return jsonify({
        "ok": True,
        "message": "signup successful",
        "token": token,
        "user": {"id": uid, "username": username, "email": email},
    }), 201


def login():
    data = request.get_json(silent=True) or {}
    ok, err = validate_login(data)
    if not ok:
        return jsonify({"error": err}), 400

    email = data["email"].strip().lower()
    password = data["password"]

    user = user_model.find_by_email(email)
    if not user:
        return jsonify({"error": "invalid credentials"}), 401

    if not AuthService.verify_password(password, user["password"]):
        return jsonify({"error": "invalid credentials"}), 401

    token = AuthService.generate_token(user["_id"], user["email"], user["username"])
    return jsonify({
        "ok": True,
        "message": "login successful",
        "token": token,
        "user": user_model.public_view(user),
    })


def me():
    """Return current user from JWT (requires @require_auth)."""
    user = user_model.find_by_id(g.user["id"])
    if not user:
        return jsonify({"error": "user not found"}), 404
    return jsonify({"user": user_model.public_view(user)})


def verify_token():
    """Token verification endpoint — protected route returns ok if token valid."""
    return jsonify({"ok": True, "user": g.user})
