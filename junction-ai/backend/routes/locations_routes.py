"""Saved-locations blueprint — /api/locations/*  (protected)"""
from flask import Blueprint
from controllers import locations_controller as C
from middleware.auth_middleware import require_auth

locations_bp = Blueprint("locations", __name__, url_prefix="/api/locations")
locations_bp.add_url_rule("", view_func=require_auth(C.list_locations), methods=["GET"])
locations_bp.add_url_rule("", view_func=require_auth(C.add_location), methods=["POST"])
locations_bp.add_url_rule("/<loc_id>", view_func=require_auth(C.delete_location), methods=["DELETE"])
