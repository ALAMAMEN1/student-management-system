"""US03 -- grade entry."""
from __future__ import annotations

from .common import ApiTestCase

GRADE = {"student_id": 1, "course_id": 5, "score": 16.5, "semester": "S1"}


class GradeTests(ApiTestCase):
    def test_list_seeded_grades(self):
        status, payload = self.get("/api/grades")
        self.assertEqual(status, 200)
        self.assertEqual(payload["total"], 24)

    def test_filter_by_student(self):
        status, payload = self.get("/api/grades", "student_id=1")
        self.assertEqual(status, 200)
        self.assertEqual(payload["total"], 4)
        self.assertTrue(all(row["student_id"] == 1 for row in payload["grades"]))

    def test_create_grade(self):
        status, payload = self.post("/api/grades", GRADE)
        self.assertEqual(status, 201)
        self.assertEqual(payload["grade"]["score"], 16.5)
        self.assertEqual(payload["grade"]["course_code"], "SE401")

    def test_duplicate_grade_is_rejected(self):
        self.post("/api/grades", GRADE)
        status, payload = self.post("/api/grades", GRADE)
        self.assertEqual(status, 409)
        self.assertEqual(payload["field"], "course_id")

    def test_score_out_of_range_is_rejected(self):
        status, payload = self.post("/api/grades", {**GRADE, "score": 21})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "score")

    def test_unknown_references_are_rejected(self):
        status, payload = self.post("/api/grades", {**GRADE, "student_id": 999})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "student_id")

        status, payload = self.post("/api/grades", {**GRADE, "course_id": 999})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "course_id")

    def test_delete_grade(self):
        status, _ = self.call("DELETE", "/api/grades/24")
        self.assertEqual(status, 200)
        status, payload = self.get("/api/grades")
        self.assertEqual(payload["total"], 23)
