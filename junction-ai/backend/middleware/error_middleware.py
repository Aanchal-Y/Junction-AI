"""Centralised error handlers."""
from flask import jsonify
import traceback


def register(app):
    @app.errorhandler(400)
    def _400(e):
        return jsonify({"error": "bad request", "detail": str(e)}), 400

    @app.errorhandler(401)
    def _401(e):
        return jsonify({"error": "unauthorized"}), 401

    @app.errorhandler(403)
    def _403(e):
        return jsonify({"error": "forbidden"}), 403

    @app.errorhandler(404)
    def _404(e):
        return jsonify({"error": "not found"}), 404

    @app.errorhandler(405)
    def _405(e):
        return jsonify({"error": "method not allowed"}), 405

    @app.errorhandler(500)
    def _500(e):
        traceback.print_exc()
        return jsonify({"error": "internal server error"}), 500

    @app.errorhandler(Exception)
    def _exc(e):
        traceback.print_exc()
        return jsonify({"error": "unexpected", "detail": str(e)}), 500
