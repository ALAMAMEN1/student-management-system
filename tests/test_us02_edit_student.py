"""US02 -- modify a student record."""
from __future__ import annotations

from .common import ApiTestCase


class StudentEditTests(ApiTestCase):
    def test_update_name_and_email(self):
        status, payload = self.put("/api/students/1", {
            "first_name": "Ala",
            "last_name": "Mamen",
            "email": "ala.mamen@univ-biskra.dz",
        })
        self.assertEqual(status, 200)
        self.assertEqual(payload["student"]["first_name"], "Ala")
        self.assertEqual(payload["student"]["email"], "ala.mamen@univ-biskra.dz")
        # Fields that were not sent are preserved.
        self.assertEqual(payload["student"]["student_no"], "202335264515")
        self.assertEqual(payload["student"]["program"], "Software Engineering")

    def test_duplicate_student_number_is_rejected(self):
        status, payload = self.put("/api/students/1", {"student_no": "202335260101"})
        self.assertEqual(status, 409)
        self.assertEqual(payload["field"], "student_no")

    def test_invalid_email_is_rejected(self):
        status, payload = self.put("/api/students/1", {"email": "invalid"})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "email")

    def test_unknown_student(self):
        status, _ = self.put("/api/students/9999", {"first_name": "Nobody"})
        self.assertEqual(status, 404)

    def test_blank_last_name_is_rejected(self):
        status, payload = self.put("/api/students/1", {"last_name": "   "})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "last_name")
