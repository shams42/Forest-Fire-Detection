#!/usr/bin/env python3
"""
Start Forest Fire Detection on two ports:
  - Frontend (static SPA): FRONTEND_PORT (default 1023)
  - Backend (JSON API):     BACKEND_PORT  (default 1024)

Opens the frontend URL in your browser and logs every HTTP request on both servers.

Ports below 1024 may require extra permissions on some systems; if bind fails, try e.g.
  FRONTEND_PORT=11023 BACKEND_PORT=11024 ./venv/bin/python run_server.py
"""
from __future__ import annotations

import logging
import os
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _attach_request_log(app, label: str) -> None:
    from flask import request

    @app.before_request
    def _log_in() -> None:
        request._t0 = time.perf_counter()

    @app.after_request
    def _log_out(response):
        t0 = getattr(request, "_t0", None)
        ms = (time.perf_counter() - t0) * 1000 if t0 is not None else 0.0
        qs = request.query_string.decode("utf-8", "replace") if request.query_string else ""
        path = request.path + (f"?{qs}" if qs else "")
        remote = request.remote_addr or "-"
        print(
            f"[{time.strftime('%H:%M:%S')}] [{label}] {remote}  {request.method:7} {path:40} "
            f"-> {response.status_code}  ({ms:.1f} ms)",
            flush=True,
        )
        return response


def main() -> None:
    os.chdir(ROOT)
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    fe_port = int(os.environ.get("FRONTEND_PORT", "1023"))
    api_port = int(os.environ.get("BACKEND_PORT", "1024"))

    fe_base = f"http://{host}:{fe_port}/"
    api_base = f"http://{host}:{api_port}"

    cors_list = f"{fe_base.rstrip('/')},http://127.0.0.1:{fe_port},http://localhost:{fe_port},http://[::1]:{fe_port}"
    os.environ.setdefault("CORS_ALLOWED_ORIGINS", cors_list)

    logging.getLogger("werkzeug").setLevel(logging.ERROR)

    from api_server import create_api_app
    from frontend_server import create_frontend_app

    api_app = create_api_app()
    fe_app = create_frontend_app(api_base)

    _attach_request_log(api_app, "API")
    _attach_request_log(fe_app, "FE")

    print()
    print("=" * 64)
    print("  Forest Fire Detection — split frontend + API")
    print("=" * 64)
    print(f"  Frontend (open this):  {fe_base}")
    print(f"  Backend (API only):    {api_base}/api/predict")
    print("  Request log:           [FE] = pages/assets, [API] = predict calls")
    print("  Stop:                  Ctrl+C in this terminal")
    print("=" * 64)
    print()

    def _run_api() -> None:
        api_app.run(
            host=host,
            port=api_port,
            debug=False,
            use_reloader=False,
            threaded=True,
        )

    threading.Thread(target=_run_api, daemon=True).start()
    time.sleep(0.35)

    def _open_browser() -> None:
        time.sleep(0.6)
        webbrowser.open(fe_base)

    threading.Thread(target=_open_browser, daemon=True).start()

    fe_app.run(
        host=host,
        port=fe_port,
        debug=False,
        use_reloader=False,
        threaded=True,
    )


if __name__ == "__main__":
    try:
        main()
    except OSError as e:
        if "Address already in use" in str(e) or getattr(e, "errno", None) in (48, 98):
            print(
                "\nA port is already in use. Try different ports, e.g.:\n"
                "  FRONTEND_PORT=11023 BACKEND_PORT=11024 ./venv/bin/python run_server.py\n",
                file=sys.stderr,
            )
        raise
