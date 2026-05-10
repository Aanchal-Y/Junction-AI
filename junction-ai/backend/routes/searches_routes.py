"""Searches blueprint — /api/searches/*  (protected)"""
from flask import Blueprint
from controllers import searches_controller as C
from middleware.auth_middleware import require_auth

searches_bp = Blueprint("searches", __name__, url_prefix="/api/searches")
searches_bp.add_url_rule("", view_func=require_auth(C.list_searches), methods=["GET"])
searches_bp.add_url_rule("", view_func=require_auth(C.add_search), methods=["POST"])
searches_bp.add_url_rule("/clear", view_func=require_auth(C.clear_searches), methods=["POST"])
