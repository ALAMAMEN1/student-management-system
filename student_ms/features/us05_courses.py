"""US05 -- As an administrator, I want to manage courses so that they stay organised."""
from __future__ import annotations

import sqlite3

from ..core import ApiError, Router, integer, text

SEMESTERS = ("S1", "S2")

SELECT_COURSE = """
SELECT c.id, c.code, c.title, c.credits, c.teacher, c.semester,
       COUNT(g.id)               AS grade_count,
       ROUND(AVG(g.score), 2)    AS average
  FROM courses c
  LEFT JOIN grades g ON g.course_id = c.id
"""


def _semester(payload: dict) -> str:
    value = text(payload, "semester", "Semester", max_length=2).upper()
    if value not in SEMESTERS:
        raise ApiError(400, "Semester must be S1 or S2.", "semester")
    return value


def _course(conn: sqlite3.Connection, course_id: int) -> dict:
    row = conn.execute(
        SELECT_COURSE + " WHERE c.id = ? GROUP BY c.id", (course_id,)
    ).fetchone()
    if row is None:
        raise ApiError(404, f"Course {course_id} does not exist.")
    return dict(row)


def list_courses(conn, params, query, body):
    rows = conn.execute(
        SELECT_COURSE + " GROUP BY c.id ORDER BY c.code COLLATE NOCASE"
    ).fetchall()
    return 200, {"courses": [dict(row) for row in rows], "total": len(rows)}


def create_course(conn, params, query, body):
    code = text(body, "code", "Course code", max_length=12).upper()
    if not all(character.isalnum() or character == "-" for character in code):
        raise ApiError(400, "Course code may contain letters, digits and dashes only.", "code")
    title = text(body, "title", "Title", max_length=90)
    credits = integer(body, "credits", "Credits", minimum=1, maximum=10)
    teacher = text(body, "teacher", "Teacher", max_length=80)
    semester = _semester(body)

    if conn.execute("SELECT 1 FROM courses WHERE code = ?", (code,)).fetchone():
        raise ApiError(409, f"Course code {code} already exists.", "code")

    cursor = conn.execute(
        "INSERT INTO courses(code, title, credits, teacher, semester) VALUES (?, ?, ?, ?, ?)",
        (code, title, credits, teacher, semester),
    )
    conn.commit()
    return 201, {"course": _course(conn, cursor.lastrowid)}


def update_course(conn, params, query, body):
    course_id = params[0]
    current = _course(conn, course_id)

    code = text(body, "code", "Course code", max_length=12).upper() if "code" in body else current["code"]
    title = text(body, "title", "Title", max_length=90) if "title" in body else current["title"]
    credits = integer(body, "credits", "Credits", minimum=1, maximum=10) if "credits" in body else current["credits"]
    teacher = text(body, "teacher", "Teacher", max_length=80) if "teacher" in body else current["teacher"]
    semester = _semester(body) if "semester" in body else current["semester"]

    clash = conn.execute(
        "SELECT 1 FROM courses WHERE code = ? AND id <> ?", (code, course_id)
    ).fetchone()
    if clash:
        raise ApiError(409, f"Course code {code} already exists.", "code")

    conn.execute(
        "UPDATE courses SET code = ?, title = ?, credits = ?, teacher = ?, semester = ? WHERE id = ?",
        (code, title, credits, teacher, semester, course_id),
    )
    conn.commit()
    return 200, {"course": _course(conn, course_id)}


def delete_course(conn, params, query, body):
    course_id = params[0]
    _course(conn, course_id)
    used = conn.execute("SELECT COUNT(*) FROM grades WHERE course_id = ?", (course_id,)).fetchone()[0]
    if used:
        raise ApiError(409, f"This course already has {used} grade(s); archive it instead of deleting it.")
    conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()
    return 200, {"deleted": course_id}


def register(router: Router) -> None:
    router.add("GET", r"/api/courses", list_courses)
    router.add("POST", r"/api/courses", create_course)
    router.add("PUT", r"/api/courses/(\d+)", update_course)
    router.add("DELETE", r"/api/courses/(\d+)", delete_course)
