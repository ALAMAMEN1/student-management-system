"""US02 -- As an administrator, I want to modify a student so that records stay up to date."""
from __future__ import annotations

from ..core import ApiError, Router, email, integer, text
from .us01_students import _program, _student


def update_student(conn, params, query, body):
    student_id = params[0]
    current = _student(conn, student_id)

    student_no = current["student_no"]
    if "student_no" in body:
        student_no = text(body, "student_no", "Student number", max_length=20)
        if not all(character.isalnum() or character == "-" for character in student_no):
            raise ApiError(400, "Student number may contain letters, digits and dashes only.", "student_no")
        clash = conn.execute(
            "SELECT 1 FROM students WHERE student_no = ? AND id <> ?", (student_no, student_id)
        ).fetchone()
        if clash:
            raise ApiError(409, f"Student number {student_no} is already registered.", "student_no")

    first_name = text(body, "first_name", "First name", max_length=60) if "first_name" in body else current["first_name"]
    last_name = text(body, "last_name", "Last name", max_length=60) if "last_name" in body else current["last_name"]

    address = current["email"]
    if "email" in body:
        address = email(body)
        clash = conn.execute(
            "SELECT 1 FROM students WHERE email = ? AND id <> ?", (address, student_id)
        ).fetchone()
        if clash:
            raise ApiError(409, "This email address is already used by another student.", "email")

    program = _program(body) if "program" in body else current["program"]
    year = integer(body, "year", "Year", minimum=1, maximum=5) if "year" in body else current["year"]

    conn.execute(
        "UPDATE students SET student_no = ?, first_name = ?, last_name = ?, email = ?,"
        "       program = ?, year = ? WHERE id = ?",
        (student_no, first_name, last_name, address, program, year, student_id),
    )
    conn.commit()
    return 200, {"student": _student(conn, student_id)}


def register(router: Router) -> None:
    router.add("PUT", r"/api/students/(\d+)", update_student)
