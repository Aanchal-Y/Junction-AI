"""User blueprint — /api/user/*"""
from flask import Blueprint
from controllers import user_controller
from middleware.auth_middleware import require_auth

user_bp = Blueprint("user", __name__, url_prefix="/api/user")
user_bp.add_url_rule("/profile", view_func=require_auth(user_controller.profile), methods=["GET"])
