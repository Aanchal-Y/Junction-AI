"""User profile controller."""
from flask import g, jsonify
from models import user_model


def profile():
    user = user_model.find_by_id(g.user["id"])
    if not user:
        return jsonify({"error": "user not found"}), 404
    return jsonify({"user": user_model.public_view(user)})
