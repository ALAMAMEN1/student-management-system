"""US06 -- search for a student."""
from __future__ import annotations

from .common import ApiTestCase


class SearchTests(ApiTestCase):
    def test_search_by_first_name(self):
        status, payload = self.get("/api/students", "q=Sara")
        self.assertEqual(status, 200)
        self.assertEqual(payload["total"], 1)
        self.assertEqual(payload["students"][0]["last_name"], "Boudjemaa")

    def test_search_is_case_insensitive(self):
        _, payload = self.get("/api/students", "q=boudjemaa")
        self.assertEqual(payload["total"], 1)

    def test_search_by_student_number(self):
        _, payload = self.get("/api/students", "q=64515")
        self.assertEqual(payload["total"], 1)
        self.assertEqual(payload["students"][0]["student_no"], "202335264515")

    def test_search_by_email(self):
        _, payload = self.get("/api/students", "q=imane.guerroudj@")
        self.assertEqual(payload["total"], 1)

    def test_no_match_returns_an_empty_list(self):
        _, payload = self.get("/api/students", "q=zzzz")
        self.assertEqual(payload["total"], 0)
        self.assertEqual(payload["students"], [])

    def test_blank_keyword_returns_everybody(self):
        _, payload = self.get("/api/students", "q=")
        self.assertEqual(payload["total"], 10)

    def test_special_characters_are_literal(self):
        _, payload = self.get("/api/students", "q=%25")
        self.assertEqual(payload["total"], 0)
