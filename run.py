#!/usr/bin/env python3
"""Student Management System -- HTTP entry point.

Run it with::

    python3 run.py                 # http://127.0.0.1:8000
    python3 run.py --port 8080
    python3 run.py --reset         # recreate the demonstration database

Only the standard library is used, so no virtual environment is required.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
import traceback
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from student_ms import db
from student_ms.core import ApiError, Router
from student_ms.features import MODULES

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
ROUTER = Router()


def build_router() -> Router:
    """Import every feature module and let it register its endpoints."""
    for module_name in MODULES:
        module = importlib.import_module(f"student_ms.features.{module_name}")
        module.register(ROUTER)
    return ROUTER


class AppHandler(SimpleHTTPRequestHandler):
    """Serve the single-page application and the JSON API from one port."""

    server_version = "StudentMS/1.0"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    # ---------------------------------------------------------------- verbs
    def do_GET(self):  # noqa: N802 (http.server naming)
        if self.path.startswith("/api/"):
            self._handle_api("GET")
        else:
            super().do_GET()

    def do_POST(self):  # noqa: N802
        self._handle_api("POST")

    def do_PUT(self):  # noqa: N802
        self._handle_api("PUT")

    def do_DELETE(self):  # noqa: N802
        self._handle_api("DELETE")

    # ---------------------------------------------------------------- helpers
    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length > 1_000_000:
            raise ApiError(413, "Request body is too large.")
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw or b"{}")
        except json.JSONDecodeError:
            raise ApiError(400, "Request body must be valid JSON.")
        if not isinstance(payload, dict):
            raise ApiError(400, "Request body must be a JSON object.")
        return payload

    def _handle_api(self, method: str) -> None:
        parsed = urlparse(self.path)
        status, payload = 500, {"error": "Internal server error"}
        try:
            body = self._read_json() if method in ("POST", "PUT") else {}
            conn = db.connect()
            try:
                status, payload = ROUTER.dispatch(
                    method,
                    parsed.path,
                    parse_qs(parsed.query, keep_blank_values=True),
                    body,
                    conn,
                )
            finally:
                conn.close()
        except ApiError as exc:
            status = exc.status
            payload = {"error": exc.message}
            if exc.field:
                payload["field"] = exc.field
        except Exception:  # pragma: no cover - defensive branch
            traceback.print_exc()
            status, payload = 500, {"error": "Internal server error"}

        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):  # keep the console readable
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))


def main() -> None:
    parser = argparse.ArgumentParser(description="Student Management System")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--db", default=None, help="path of the SQLite database")
    parser.add_argument("--reset", action="store_true", help="delete and recreate the database")
    args = parser.parse_args()

    if args.db:
        db.DEFAULT_DB = Path(args.db)
    if args.reset and db.DEFAULT_DB.exists():
        db.DEFAULT_DB.unlink()

    build_router()
    conn = db.initialise(db.DEFAULT_DB)
    counts = conn.execute(
        "SELECT (SELECT COUNT(*) FROM students) AS s,"
        "       (SELECT COUNT(*) FROM courses) AS c,"
        "       (SELECT COUNT(*) FROM grades) AS g"
    ).fetchone()
    conn.close()

    server = ThreadingHTTPServer((args.host, args.port), AppHandler)
    print("Student Management System")
    print(f"  database : {db.DEFAULT_DB}")
    print(f"  data     : {counts['s']} students, {counts['c']} courses, {counts['g']} grades")
    print(f"  running  : http://{args.host}:{args.port}")
    print("  stop     : Ctrl+C")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
