"""Static SPA only (e.g. port 1023); injects API base URL into index.html."""
from __future__ import annotations

import json
from pathlib import Path

from flask import Flask

_ROOT = Path(__file__).resolve().parent


def create_frontend_app(api_base_url: str) -> Flask:
    """
    api_base_url: e.g. "http://127.0.0.1:1024" — no trailing slash.
    """
    fe = Flask(
        __name__,
        static_folder=str(_ROOT / "static"),
        static_url_path="/static",
    )

    @fe.route("/")
    def _index():
        raw = (_ROOT / "static" / "index.html").read_text(encoding="utf-8")
        injected = raw.replace("___API_BASE_JS___", json.dumps(api_base_url))
        return injected, 200, {"Content-Type": "text/html; charset=utf-8"}

    return fe
