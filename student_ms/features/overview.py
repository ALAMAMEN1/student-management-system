"""Dashboard indicators: the numbers the Sprint Review starts with."""
from __future__ import annotations

from ..core import Router


def health(conn, params, query, body):
    return 200, {"status": "ok", "service": "student-management-system"}


def stats(conn, params, query, body):
    counts = conn.execute(
        "SELECT (SELECT COUNT(*) FROM students) AS students,"
        "       (SELECT COUNT(*) FROM courses)  AS courses,"
        "       (SELECT COUNT(*) FROM grades)   AS grades,"
        "       (SELECT ROUND(AVG(score), 2) FROM grades) AS average"
    ).fetchone()

    recent = conn.execute(
        "SELECT g.id, g.score, g.semester, g.created_at,"
        "       s.id AS student_id, s.student_no,"
        "       s.first_name || ' ' || s.last_name AS student,"
        "       c.code AS course_code, c.title AS course"
        "  FROM grades g"
        "  JOIN students s ON s.id = g.student_id"
        "  JOIN courses  c ON c.id = g.course_id"
        " ORDER BY g.id DESC LIMIT 6"
    ).fetchall()

    top = conn.execute(
        "SELECT s.id, s.student_no,"
        "       s.first_name || ' ' || s.last_name AS name,"
        "       s.program, ROUND(AVG(g.score), 2) AS average,"
        "       COUNT(g.id) AS graded"
        "  FROM students s JOIN grades g ON g.student_id = s.id"
        " GROUP BY s.id ORDER BY average DESC, graded DESC LIMIT 5"
    ).fetchall()

    bands = conn.execute(
        "SELECT CASE"
        "         WHEN score >= 16 THEN 'Very good (16-20)'"
        "         WHEN score >= 14 THEN 'Good (14-15.99)'"
        "         WHEN score >= 12 THEN 'Fair (12-13.99)'"
        "         WHEN score >= 10 THEN 'Pass (10-11.99)'"
        "         ELSE 'Fail (0-9.99)' END AS band,"
        "       COUNT(*) AS total"
        "  FROM grades GROUP BY band ORDER BY MIN(score) DESC"
    ).fetchall()

    return 200, {
        "students": counts["students"],
        "courses": counts["courses"],
        "grades": counts["grades"],
        "average": counts["average"] or 0,
        "recent": [dict(row) for row in recent],
        "top": [dict(row) for row in top],
        "distribution": [dict(row) for row in bands],
    }


def register(router: Router) -> None:
    router.add("GET", r"/api/health", health)
    router.add("GET", r"/api/stats", stats)
