from __future__ import annotations

from flask import Flask, jsonify

from app.routes import vacunas_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.register_blueprint(vacunas_bp)

    @app.get("/")
    def index():
        return jsonify(
            {
                "service": "API Sarampion Panama (SH.IMM.MEAS)",
                "mode": "read-only (GET)",
                "endpoints": [
                    "GET /vacunas",
                    "GET /vacunas/<year>",
                    "GET /vacunas/provincia/<nombre>",
                ],
            }
        ), 200

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify(
            {
                "error": "Metodo no permitido. Esta API es de solo lectura (GET)."
            }
        ), 405

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Recurso no encontrado."}), 404

    return app