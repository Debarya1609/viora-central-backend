# app/__init__.py

import os
from flask import Flask, jsonify
from flask_cors import CORS

from app.db.postgres import conn  
from app.services.config import get_settings
from app.routes.analysis import analysis_bp
from app.routes.doctor import doctor_bp
from app.routes.intake import intake_bp


def create_app() -> Flask:
    app = Flask(__name__)

    # Load basic config / secrets if you want to surface them to Flask
    settings = get_settings()
    app.config["ENV"] = settings.ENV

    # CORS for frontend (relax as needed)
    CORS(app, resources={r"/*": {"origins": "*"}})  # or lock to your frontend URL

    # Register blueprints
    app.register_blueprint(analysis_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(intake_bp)

    # Simple health check
    @app.route("/health", methods=["GET"])
    def health():
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                _ = cur.fetchone()
            db_status = "ok"
        except Exception:
            db_status = "error"

        return jsonify(
            {
                "status": "ok",
                "env": settings.ENV,
                "db": db_status,
            }
        ), 200

    return app
