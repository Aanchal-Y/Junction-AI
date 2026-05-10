"""Traffic blueprint — /api/traffic/*  (mostly public for the dashboard demo)"""
from flask import Blueprint
from controllers import traffic_controller as T

traffic_bp = Blueprint("traffic", __name__, url_prefix="/api/traffic")

traffic_bp.add_url_rule("/cities", view_func=T.list_cities_handler, methods=["GET"])
traffic_bp.add_url_rule("/<city_key>/junctions", view_func=T.list_junctions_handler, methods=["GET"])
traffic_bp.add_url_rule("/<city_key>/overview", view_func=T.overview_handler, methods=["GET"])
traffic_bp.add_url_rule("/<city_key>/metrics", view_func=T.metrics_handler, methods=["GET"])
traffic_bp.add_url_rule("/<city_key>/junction/<jid>", view_func=T.junction_detail_handler, methods=["GET"])
traffic_bp.add_url_rule("/<city_key>/junction/<jid>/snapshot", view_func=T.junction_snapshot_handler, methods=["GET"])
traffic_bp.add_url_rule("/<city_key>/junction/<jid>/emergency", view_func=T.emergency_handler, methods=["POST"])
