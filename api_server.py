"""API-only Flask app (e.g. port 1024) with CORS for the separate frontend origin."""
from __future__ import annotations

import os

from flask import Flask, jsonify, request

from predict_core import predict_from_body


def create_api_app() -> Flask:
    api = Flask(__name__)

    def _allowed_origins() -> set:
        raw = os.environ.get(
            "CORS_ALLOWED_ORIGINS",
            "http://127.0.0.1:1023,http://localhost:1023,http://[::1]:1023",
        )
        return {o.strip() for o in raw.split(",") if o.strip()}

    @api.after_request
    def _cors(resp):
        origin = request.headers.get("Origin")
        if origin and origin in _allowed_origins():
            resp.headers["Access-Control-Allow-Origin"] = origin
            resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Accept"
            resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
            resp.headers["Vary"] = "Origin"
        return resp

    @api.route("/api/predict", methods=["OPTIONS"])
    def _predict_options():
        return ("", 204)

    @api.route("/api/predict", methods=["POST"])
    def _predict():
        if not request.is_json:
            return (
                jsonify(
                    {
                        "ok": False,
                        "error": "Send Content-Type: application/json with a JSON body.",
                    }
                ),
                400,
            )
        payload, code = predict_from_body(request.get_json(silent=True) or {})
        return jsonify(payload), code

    return api
