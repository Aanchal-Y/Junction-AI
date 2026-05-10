"""
Junction AI — Flask application factory.
Registers blueprints, middleware, error handlers; serves the static frontend.
"""
import os
from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS

from config import Config
from models.db import init_db, is_using_mongo

from middleware import error_middleware

from routes.auth_routes import auth_bp
from routes.user_routes import user_bp
from routes.traffic_routes import traffic_bp
from routes.locations_routes import locations_bp
from routes.searches_routes import searches_bp

from controllers.traffic_controller import start_phase_ticker


FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")


def create_app() -> Flask:
    app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
    app.config["JSON_SORT_KEYS"] = False

    # CORS — wide open by default; tighten via env
    CORS(app, origins=Config.CORS_ORIGINS, supports_credentials=True)

    # DB
    init_db()

    # Error handlers
    error_middleware.register(app)

    # API blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(traffic_bp)
    app.register_blueprint(locations_bp)
    app.register_blueprint(searches_bp)

    # ─── Public meta endpoint ──────────────────────────────────────────
    @app.route("/api/config")
    def public_config():
        return jsonify({
            "tomtom_key": Config.TOMTOM_API_KEY,
            "using_mongo": is_using_mongo(),
        })

    @app.route("/api/health")
    def health():
        return jsonify({"ok": True, "mongo": is_using_mongo()})

    # ─── Frontend page routes (SPA-style) ──────────────────────────────
    @app.route("/")
    def home():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.route("/<page>")
    def page(page):
        # If a static file with that exact name exists, serve it.
        if "." in page and os.path.exists(os.path.join(FRONTEND_DIR, page)):
            return send_from_directory(FRONTEND_DIR, page)
        # Otherwise, try `<page>.html`.
        html_file = f"{page}.html"
        if os.path.exists(os.path.join(FRONTEND_DIR, html_file)):
            return send_from_directory(FRONTEND_DIR, html_file)
        return send_from_directory(FRONTEND_DIR, "index.html")

    return app


app = create_app()

# Background phase ticker only runs in long-lived processes. On serverless
# platforms (Vercel) each invocation is short-lived, so starting a thread
# both wastes resources and can trip the runtime's thread limits.
if not os.environ.get("VERCEL"):
    start_phase_ticker()


if __name__ == "__main__":
    print(f"\n  ✦  Junction AI on http://localhost:{Config.PORT}\n")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG, threaded=True)
