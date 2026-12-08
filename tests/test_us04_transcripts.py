"""US04 -- student transcript and weighted average."""
from __future__ import annotations

from .common import ApiTestCase


class TranscriptTests(ApiTestCase):
    def test_transcript_of_a_graded_student(self):
        status, payload = self.get("/api/transcripts/1")
        self.assertEqual(status, 200)
        self.assertEqual(payload["student"]["student_no"], "202335264515")
        self.assertEqual(payload["count"], 4)
        self.assertEqual(payload["credits"], 16)
        # (17.50*4 + 15.00*5 + 14.25*4 + 18.00*3) / 16 = 16.00
        self.assertAlmostEqual(payload["average"], 16.00)
        self.assertEqual(payload["mention"], "Excellent")

    def test_unknown_student(self):
        status, _ = self.get("/api/transcripts/4242")
        self.assertEqual(status, 404)

    def test_student_without_grade(self):
        status, created = self.post("/api/students", {
            "student_no": "202335267777",
            "first_name": "Sami",
            "last_name": "Belaid",
            "email": "sami.belaid@univ-biskra.dz",
            "program": "Computer Science",
            "year": 1,
        })
        self.assertEqual(status, 201)
        status, payload = self.get(f"/api/transcripts/{created['student']['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(payload["grades"], [])
        self.assertIsNone(payload["average"])
        self.assertEqual(payload["mention"], "Not graded")

    def test_weighted_average_uses_credits(self):
        # Two 3-credit courses are added to the three seeded courses of student 2.
        status, created = self.post("/api/courses", {
            "code": "TST01", "title": "Test course", "credits": 3,
            "teacher": "Dr. Test", "semester": "S1",
        })
        course_id = created["course"]["id"]
        self.assertEqual(self.post("/api/grades", {
            "student_id": 2, "course_id": course_id, "score": 10,
        })[0], 201)
        self.assertEqual(self.post("/api/grades", {
            "student_id": 2, "course_id": 5, "score": 20,
        })[0], 201)
        status, payload = self.get("/api/transcripts/2")
        # Seed: GL401 14 (4 cr), GL402 12.5 (5 cr), BD401 13 (4 cr).
        # Added: TST01 10 (3 cr), SE401 20 (3 cr).
        self.assertEqual(status, 200)
        expected = round((14 * 4 + 12.5 * 5 + 13 * 4 + 10 * 3 + 20 * 3) / (4 + 5 + 4 + 3 + 3), 2)
        self.assertAlmostEqual(payload["average"], expected)
