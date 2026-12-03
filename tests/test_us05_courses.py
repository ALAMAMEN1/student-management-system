"""US05 -- course management."""
from __future__ import annotations

from .common import ApiTestCase

COURSE = {
    "code": "GL404",
    "title": "Software Project Management",
    "credits": 4,
    "teacher": "Dr. Ouaar Hanane",
    "semester": "S2",
}


class CourseTests(ApiTestCase):
    def test_list_seeded_courses(self):
        status, payload = self.get("/api/courses")
        self.assertEqual(status, 200)
        self.assertEqual(payload["total"], 5)
        self.assertEqual(payload["courses"][0]["code"], "BD401")

    def test_create_course(self):
        status, payload = self.post("/api/courses", COURSE)
        self.assertEqual(status, 201)
        self.assertEqual(payload["course"]["code"], "GL404")
        self.assertEqual(payload["course"]["credits"], 4)

    def test_duplicate_code_is_rejected(self):
        self.post("/api/courses", COURSE)
        status, payload = self.post("/api/courses", COURSE)
        self.assertEqual(status, 409)
        self.assertEqual(payload["field"], "code")

    def test_credits_and_semester_are_validated(self):
        status, payload = self.post("/api/courses", {**COURSE, "credits": 0})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "credits")

        status, payload = self.post("/api/courses", {**COURSE, "semester": "S9"})
        self.assertEqual(status, 400)
        self.assertEqual(payload["field"], "semester")

    def test_update_course(self):
        status, payload = self.put("/api/courses/1", {"title": "Agile Methods", "credits": 5})
        self.assertEqual(status, 200)
        self.assertEqual(payload["course"]["title"], "Agile Methods")
        self.assertEqual(payload["course"]["credits"], 5)
        self.assertEqual(payload["course"]["code"], "GL401")

    def test_cannot_delete_a_course_with_grades(self):
        status, payload = self.delete("/api/courses/1")
        self.assertEqual(status, 409)
        self.assertIn("grade", payload["error"])

    def test_delete_an_empty_course(self):
        status, created = self.post("/api/courses", COURSE)
        course_id = created["course"]["id"]
        status, payload = self.delete(f"/api/courses/{course_id}")
        self.assertEqual(status, 200)
        self.assertEqual(payload["deleted"], course_id)

    def delete(self, path):
        return self.call("DELETE", path)
