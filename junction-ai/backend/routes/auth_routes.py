"""Auth blueprint — /api/auth/*"""
from flask import Blueprint
from controllers import auth_controller
from middleware.auth_middleware import require_auth

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

auth_bp.add_url_rule("/signup", view_func=auth_controller.signup, methods=["POST"])
auth_bp.add_url_rule("/login", view_func=auth_controller.login, methods=["POST"])
auth_bp.add_url_rule("/me", view_func=require_auth(auth_controller.me), methods=["GET"])
auth_bp.add_url_rule("/verify", view_func=require_auth(auth_controller.verify_token), methods=["GET"])
