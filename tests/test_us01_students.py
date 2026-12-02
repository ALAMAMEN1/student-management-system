"""US01 -- register a student and list the records."""
from __future__ import annotations

from .common import ApiTestCase


VALID = {
    "student_no": "202335269999",
    "first_name": "Karim",
    "last_name": "Zeroual",
    "email": "karim.zeroual@univ-biskra.dz",
    "program": "Software Engineering",
    "year": 2,
}


class StudentRegistrationTests(ApiTestCase):
    def test_list_returns_seeded_students(self):
        status, payload = self.get("/api/students")
        self.assertEqual(status, 200)
        self.assertEqual(len(payload["students"]), 10)
        self.assertIn("average", payload["students"][0])

    def test_create_student(self):
        status, payload = self.post("/api/students", VALID)
        self.assertEqual(status, 201)
        self.assertEqual(payload["student"]["last_name"], "Zeroual")
        self.assertEqual(payload["student"]["student_no"], "202335269999")

        status, listing = self.get("/api/students")
        self.assertEqual(len(listing["students"]), 11)

    def test_duplicate_student_number_is_rejected(self):
        self.post("/api/students", VALID)
        status, payload = self.post("/api/students", VALID)
        self.assertEqual(status, 409)
        self.assertIn("already", payload["error"].lower())
        self.assertEqual(payload["field"], "student_no")

    def test_invalid_email_is_rejected(self):
        status, payload = self.post("/api/students", {**VALID, "email": "not-an-email"})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "email")

    def test_blank_name_is_rejected(self):
        status, payload = self.post("/api/students", {**VALID, "first_name": "   "})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "first_name")

    def test_year_must_be_in_range(self):
        status, payload = self.post("/api/students", {**VALID, "year": 9})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "year")

    def test_read_one_student(self):
        status, payload = self.get("/api/students/1")
        self.assertEqual(status, 200)
        self.assertEqual(payload["student"]["id"], 1)

    def test_unknown_student_returns_404(self):
        status, _ = self.get("/api/students/424242")
        self.assertEqual(status, 404)
