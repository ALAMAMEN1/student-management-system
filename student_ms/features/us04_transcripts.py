"""US04 -- As a student, I want to view my grades so that I can monitor my results."""
from __future__ import annotations

from ..core import ApiError, Router


def mention(average: float | None) -> str:
    if average is None:
        return "Not graded"
    if average >= 16:
        return "Excellent"
    if average >= 14:
        return "Very good"
    if average >= 12:
        return "Good"
    if average >= 10:
        return "Pass"
    return "Fail"


def transcript(conn, params, query, body):
    student_id = params[0]
    student = conn.execute(
        "SELECT id, student_no, first_name, last_name, email, program, year"
        "  FROM students WHERE id = ?", (student_id,)
    ).fetchone()
    if student is None:
        raise ApiError(404, f"Student {student_id} does not exist.")

    rows = conn.execute(
        "SELECT g.id, g.score, g.semester, c.code AS course_code, c.title AS course,"
        "       c.credits, c.teacher"
        "  FROM grades g JOIN courses c ON c.id = g.course_id"
        " WHERE g.student_id = ?"
        " ORDER BY g.semester, c.code COLLATE NOCASE", (student_id,)
    ).fetchall()

    total_credits = sum(row["credits"] for row in rows)
    weighted = sum(row["score"] * row["credits"] for row in rows)
    average = round(weighted / total_credits, 2) if total_credits else None

    return 200, {
        "student": dict(student),
        "grades": [dict(row) for row in rows],
        "credits": total_credits,
        "average": average,
        "mention": mention(average),
        "count": len(rows),
    }


def register(router: Router) -> None:
    router.add("GET", r"/api/transcripts/(\d+)", transcript)
