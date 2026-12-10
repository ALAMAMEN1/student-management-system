"""US01 -- As an administrator, I want to add a student so that information is recorded."""
from __future__ import annotations

import sqlite3

from ..core import ApiError, Router, email, first, integer, text, utcnow

PROGRAMS = (
    "Software Engineering",
    "Computer Science",
    "Information Systems",
)

SELECT_STUDENT = """
SELECT s.id, s.student_no, s.first_name, s.last_name, s.email, s.program, s.year,
       s.created_at,
       ROUND(AVG(g.score), 2) AS average,
       COUNT(g.id)            AS grade_count
  FROM students s
  LEFT JOIN grades g ON g.student_id = s.id
"""


def _program(payload: dict) -> str:
    value = text(payload, "program", "Programme", max_length=60)
    if value not in PROGRAMS:
        raise ApiError(400, "Programme must be one of: " + ", ".join(PROGRAMS) + ".", "program")
    return value


def _student(conn: sqlite3.Connection, student_id: int) -> dict:
    row = conn.execute(
        SELECT_STUDENT + " WHERE s.id = ? GROUP BY s.id", (student_id,)
    ).fetchone()
    if row is None:
        raise ApiError(404, f"Student {student_id} does not exist.")
    return dict(row)


def list_students(conn, params, query, body):
    keyword = (first(query, "q") or "").strip()
    where = ""
    values: list[str] = []
    if keyword:
        # LIKE wildcards typed by the user are searched literally.
        term = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{term}%"
        where = (
            " WHERE (s.first_name LIKE ? ESCAPE '\\' COLLATE NOCASE"
            "     OR s.last_name  LIKE ? ESCAPE '\\' COLLATE NOCASE"
            "     OR s.first_name || ' ' || s.last_name LIKE ? ESCAPE '\\' COLLATE NOCASE"
            "     OR s.student_no LIKE ? ESCAPE '\\' COLLATE NOCASE"
            "     OR s.email      LIKE ? ESCAPE '\\' COLLATE NOCASE"
            "     OR s.program    LIKE ? ESCAPE '\\' COLLATE NOCASE)"
        )
        values = [pattern] * 6
    rows = conn.execute(
        SELECT_STUDENT + where + " GROUP BY s.id"
        " ORDER BY s.last_name COLLATE NOCASE, s.first_name COLLATE NOCASE",
        values,
    ).fetchall()
    return 200, {"students": [dict(row) for row in rows], "total": len(rows)}


def read_student(conn, params, query, body):
    return 200, {"student": _student(conn, params[0])}


def create_student(conn, params, query, body):
    student_no = text(body, "student_no", "Student number", max_length=20)
    if not all(character.isalnum() or character == "-" for character in student_no):
        raise ApiError(400, "Student number may contain letters, digits and dashes only.", "student_no")

    first_name = text(body, "first_name", "First name", max_length=60)
    last_name = text(body, "last_name", "Last name", max_length=60)
    address = email(body)
    program = _program(body)
    year = integer(body, "year", "Year", minimum=1, maximum=5)

    if conn.execute("SELECT 1 FROM students WHERE student_no = ?", (student_no,)).fetchone():
        raise ApiError(409, f"Student number {student_no} is already registered.", "student_no")
    if conn.execute("SELECT 1 FROM students WHERE email = ?", (address,)).fetchone():
        raise ApiError(409, "This email address is already used by another student.", "email")

    cursor = conn.execute(
        "INSERT INTO students(student_no, first_name, last_name, email, program, year, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (student_no, first_name, last_name, address, program, year, utcnow()),
    )
    conn.commit()
    return 201, {"student": _student(conn, cursor.lastrowid)}


def register(router: Router) -> None:
    router.add("GET", r"/api/students", list_students)
    router.add("GET", r"/api/students/(\d+)", read_student)
    router.add("POST", r"/api/students", create_student)
