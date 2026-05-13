import json
import os
from pathlib import Path

from flask import Flask, jsonify, request

from predict_core import predict_from_body  # noqa: F401 — loads model on import

_BASE = Path(__file__).resolve().parent

app = Flask(__name__, static_folder="static", static_url_path="/static")


@app.route("/")
def index():
    raw = (_BASE / "static" / "index.html").read_text(encoding="utf-8")
    html = raw.replace("___API_BASE_JS___", json.dumps(""))
    return html, 200, {"Content-Type": "text/html; charset=utf-8"}


@app.route("/api/predict", methods=["POST"])
def api_predict():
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


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", os.environ.get("FLASK_PORT", "5050")))
    app.run(debug=True, host=host, port=port, use_reloader=False)
