"""SQLite connection, schema and demonstration data.

A single file database keeps the practical work reproducible: deleting
``data/sms.db`` and restarting the server rebuilds a known data set, which makes
the demonstrations of the Sprint Review deterministic.
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = Path(os.environ.get("SMS_DB", BASE_DIR / "data" / "sms.db"))

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS students (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_no  TEXT    NOT NULL UNIQUE,
    first_name  TEXT    NOT NULL,
    last_name   TEXT    NOT NULL,
    email       TEXT    NOT NULL,
    program     TEXT    NOT NULL,
    year        INTEGER NOT NULL DEFAULT 1 CHECK (year BETWEEN 1 AND 5),
    created_at  TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    code        TEXT    NOT NULL UNIQUE,
    title       TEXT    NOT NULL,
    credits     INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 10),
    teacher     TEXT    NOT NULL,
    semester    TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS grades (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    course_id   INTEGER NOT NULL REFERENCES courses(id)   ON DELETE CASCADE,
    score       REAL    NOT NULL CHECK (score BETWEEN 0 AND 20),
    semester    TEXT    NOT NULL,
    created_at  TEXT    NOT NULL,
    UNIQUE (student_id, course_id)
);

CREATE INDEX IF NOT EXISTS idx_grades_student ON grades(student_id);
CREATE INDEX IF NOT EXISTS idx_grades_course  ON grades(course_id);
CREATE INDEX IF NOT EXISTS idx_students_name  ON students(last_name, first_name);
"""

# The seed is intentionally small but wide enough to exercise every screen:
# several programs, several years, courses with different credit weights and
# students with and without grades.
STUDENTS = [
    ("202335264515", "Mamen", "Ala Eddine", "mamen.alaeddine@univ-biskra.dz", "Software Engineering", 4),
    ("202335260101", "Amine", "Benali", "amine.benali@univ-biskra.dz", "Software Engineering", 4),
    ("202335260102", "Sara", "Boudjemaa", "sara.boudjemaa@univ-biskra.dz", "Computer Science", 3),
    ("202335260103", "Yacine", "Cherif", "yacine.cherif@univ-biskra.dz", "Information Systems", 3),
    ("202335260104", "Nour", "El Hadi", "nour.elhadi@univ-biskra.dz", "Software Engineering", 4),
    ("202335260105", "Imane", "Guerroudj", "imane.guerroudj@univ-biskra.dz", "Computer Science", 2),
    ("202335260106", "Walid", "Hamdi", "walid.hamdi@univ-biskra.dz", "Information Systems", 2),
    ("202335260107", "Lina", "Kaci", "lina.kaci@univ-biskra.dz", "Software Engineering", 3),
    ("202335260108", "Riad", "Mazouz", "riad.mazouz@univ-biskra.dz", "Computer Science", 4),
    ("202335260109", "Meriem", "Saidi", "meriem.saidi@univ-biskra.dz", "Information Systems", 1),
]

COURSES = [
    ("GL401", "Agile Management Methods", 4, "Dr. Ouaar Hanane", "S1"),
    ("GL402", "Software Architecture", 5, "Dr. Benkhelifa", "S1"),
    ("BD401", "Advanced Databases", 4, "Dr. Saadi", "S1"),
    ("GL403", "Software Quality and Testing", 3, "Dr. Ouaar Hanane", "S1"),
    ("SE401", "Requirements Engineering", 3, "Dr. Khelifi", "S1"),
]

# (student_no, course_code, score)
GRADES = [
    ("202335264515", "GL401", 17.50),
    ("202335264515", "GL402", 15.00),
    ("202335264515", "BD401", 14.25),
    ("202335264515", "GL403", 18.00),
    ("202335260101", "GL401", 14.00),
    ("202335260101", "GL402", 12.50),
    ("202335260101", "BD401", 13.00),
    ("202335260102", "GL401", 16.25),
    ("202335260102", "BD401", 17.00),
    ("202335260102", "SE401", 15.50),
    ("202335260103", "GL401", 11.50),
    ("202335260103", "GL403", 13.00),
    ("202335260104", "GL401", 18.25),
    ("202335260104", "GL402", 17.50),
    ("202335260104", "GL403", 16.00),
    ("202335260105", "GL401", 9.75),
    ("202335260105", "SE401", 12.00),
    ("202335260106", "GL401", 10.50),
    ("202335260106", "BD401", 11.00),
    ("202335260107", "GL401", 15.75),
    ("202335260107", "GL402", 14.50),
    ("202335260108", "GL401", 13.25),
    ("202335260108", "GL403", 12.75),
    ("202335260109", "GL401", 8.50),
]


def connect(path: str | Path | None = None) -> sqlite3.Connection:
    target = Path(path or DEFAULT_DB)
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def seed(conn: sqlite3.Connection) -> None:
    """Insert the demonstration data once; safe to call on every start."""
    if conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]:
        return

    from .core import utcnow

    stamp = utcnow()
    with conn:
        conn.executemany(
            "INSERT INTO students(student_no, first_name, last_name, email, program, year, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            [(*row, stamp) for row in STUDENTS],
        )
        conn.executemany(
            "INSERT INTO courses(code, title, credits, teacher, semester)"
            " VALUES (?, ?, ?, ?, ?)",
            COURSES,
        )
        student_ids = {row["student_no"]: row["id"] for row in conn.execute("SELECT id, student_no FROM students")}
        course_ids = {row["code"]: row["id"] for row in conn.execute("SELECT id, code FROM courses")}
        conn.executemany(
            "INSERT INTO grades(student_id, course_id, score, semester, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            [
                (student_ids[student_no], course_ids[code], score, "S1", stamp)
                for student_no, code, score in GRADES
            ],
        )


def initialise(path: str | Path | None = None) -> sqlite3.Connection:
    conn = connect(path)
    create_schema(conn)
    seed(conn)
    return conn
