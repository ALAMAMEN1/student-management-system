"""US03 -- As a teacher, I want to add grades so that results can be managed."""
from __future__ import annotations

import sqlite3

from ..core import ApiError, Router, as_int, first, score, text, utcnow

SELECT_GRADE = """
SELECT g.id, g.student_id, g.course_id, g.score, g.semester, g.created_at,
       s.student_no, s.first_name || ' ' || s.last_name AS student,
       c.code AS course_code, c.title AS course, c.credits
  FROM grades g
  JOIN students s ON s.id = g.student_id
  JOIN courses  c ON c.id = g.course_id
"""


def _semester(payload: dict, fallback: str) -> str:
    raw = payload.get("semester", fallback)
    value = " ".join(str(raw).split()).upper()
    if value not in ("S1", "S2"):
        raise ApiError(400, "Semester must be S1 or S2.", "semester")
    return value


def _row(conn: sqlite3.Connection, grade_id: int) -> dict:
    row = conn.execute(SELECT_GRADE + " WHERE g.id = ?", (grade_id,)).fetchone()
    if row is None:
        raise ApiError(404, f"Grade {grade_id} does not exist.")
    return dict(row)


def list_grades(conn, params, query, body):
    clauses: list[str] = []
    values: list[int] = []
    student_id = as_int(first(query, "student_id"))
    course_id = as_int(first(query, "course_id"))
    if student_id:
        clauses.append("g.student_id = ?")
        values.append(student_id)
    if course_id:
        clauses.append("g.course_id = ?")
        values.append(course_id)
    limit = as_int(first(query, "limit")) or 100
    limit = max(1, min(limit, 200))

    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    rows = conn.execute(
        SELECT_GRADE + where + " ORDER BY g.id DESC LIMIT ?", (*values, limit)
    ).fetchall()
    return 200, {"grades": [dict(row) for row in rows], "total": len(rows)}


def create_grade(conn, params, query, body):
    student_id = as_int(body.get("student_id"))
    course_id = as_int(body.get("course_id"))
    if not student_id:
        raise ApiError(400, "Student is required.", "student_id")
    if not course_id:
        raise ApiError(400, "Course is required.", "course_id")

    student = conn.execute("SELECT id FROM students WHERE id = ?", (student_id,)).fetchone()
    if student is None:
        raise ApiError(400, "The selected student does not exist.", "student_id")
    course = conn.execute("SELECT id, semester FROM courses WHERE id = ?", (course_id,)).fetchone()
    if course is None:
        raise ApiError(400, "The selected course does not exist.", "course_id")

    value = score(body)
    semester = _semester(body, course["semester"])

    existing = conn.execute(
        "SELECT id FROM grades WHERE student_id = ? AND course_id = ?", (student_id, course_id)
    ).fetchone()
    if existing:
        raise ApiError(
            409,
            "A grade already exists for this student in this course. "
            "Edit the existing grade instead.",
            "course_id",
        )

    cursor = conn.execute(
        "INSERT INTO grades(student_id, course_id, score, semester, created_at)"
        " VALUES (?, ?, ?, ?, ?)",
        (student_id, course_id, value, semester, utcnow()),
    )
    conn.commit()
    return 201, {"grade": _row(conn, cursor.lastrowid)}


def delete_grade(conn, params, query, body):
    grade_id = params[0]
    _row(conn, grade_id)
    conn.execute("DELETE FROM grades WHERE id = ?", (grade_id,))
    conn.commit()
    return 200, {"deleted": grade_id}


def register(router: Router) -> None:
    router.add("GET", r"/api/grades", list_grades)
    router.add("POST", r"/api/grades", create_grade)
    router.add("DELETE", r"/api/grades/(\d+)", delete_grade)
