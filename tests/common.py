"""Test helpers: a temporary database and an in-process router.

The tests exercise the same Router and the same SQL as the running server, so a
green test suite is a meaningful statement about the application and not only
about a set of detached functions.
"""
from __future__ import annotations

import importlib
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs

from student_ms import db
from student_ms.core import ApiError, Router
from student_ms.features import MODULES


class ApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp.name) / "test.db")
        self.conn = db.initialise(self.db_path)
        self.router = Router()
        for name in MODULES:
            importlib.import_module(f"student_ms.features.{name}").register(self.router)

    def tearDown(self) -> None:
        self.conn.close()
        self._tmp.cleanup()

    def call(self, method: str, path: str, query: str = "", body: dict | None = None):
        parsed = parse_qs(query, keep_blank_values=True)
        try:
            return self.router.dispatch(method, path, parsed, body or {}, self.conn)
        except ApiError as exc:
            payload = {"error": exc.message}
            if exc.field:
                payload["field"] = exc.field
            return exc.status, payload

    def post(self, path: str, body: dict):
        return self.call("POST", path, body=body)

    def put(self, path: str, body: dict):
        return self.call("PUT", path, body=body)

    def get(self, path: str, query: str = ""):
        return self.call("GET", path, query=query)
