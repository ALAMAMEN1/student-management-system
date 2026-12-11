# Student Management System

Integrated Agile practical work (No. 8): **Scrum + ClickUp + Git/GitHub** applied to a
small but complete university application.

The application lets the administrative staff register students, manage the course
catalogue, record grades and print a per-student transcript. It is written with the
Python standard library only (no framework, no dependency) and a vanilla JavaScript
single-page front end.

![Dashboard](docs/img/app_dashboard.png)

## Table of contents

- [Features](#features)
- [User stories and traceability](#user-stories-and-traceability)
- [Quick start](#quick-start)
- [Project structure](#project-structure)
- [REST API](#rest-api)
- [Tests](#tests)
- [Agile process](#agile-process)
- [Git workflow](#git-workflow)
- [Team and roles](#team-and-roles)

## Features

| Screen | What it does |
| --- | --- |
| Dashboard | Student, course and grade counters, general average, top performers, grade distribution, latest grades. |
| Students | Register a student, browse the records, search by name / number / email, edit a record. |
| Courses | Create, update and delete courses (a course with grades cannot be deleted). |
| Grades | Record a grade for a student in a course, remove an erroneous grade, inspect the recent results. |
| Transcripts | Weighted average, credits and mention for one student, printable. |

## User stories and traceability

| ID | User story | Priority | Points | Sprint | Endpoint | Screen |
| --- | --- | --- | --- | --- | --- | --- |
| US01 | As an administrator, I want to add a student so that student information is recorded. | High | 5 | 1 | `POST /api/students` | Students |
| US05 | As an administrator, I want to manage courses so that courses remain organised. | Medium | 5 | 1 | `GET/POST/PUT/DELETE /api/courses` | Courses |
| US03 | As a teacher, I want to add grades so that student results can be managed. | High | 8 | 1 | `POST /api/grades` | Grades |
| US04 | As a student, I want to view my grades so that I can monitor my results. | High | 5 | 2 | `GET /api/transcripts/{id}` | Transcripts |
| US02 | As an administrator, I want to modify student information so that records stay up to date. | Medium | 3 | 2 | `PUT /api/students/{id}` | Students |
| US06 | As a user, I want to search for a student so that I can quickly find information. | Low | 3 | 2 | `GET /api/students?q=` | Students |

The full backlog, sprint plans, daily Scrum notes and retrospective are in
[`docs/scrum/`](docs/scrum/). The ClickUp export is in
[`docs/clickup/`](docs/clickup/).

## Quick start

Requirements: Python 3.10 or newer. Nothing else.

```bash
git clone https://github.com/<team>/student-management-system.git
cd student-management-system
python3 run.py
```

Open <http://127.0.0.1:8000>. The first start creates `data/sms.db` and seeds it with
10 students, 5 courses and 24 grades.

Useful options:

```bash
python3 run.py --port 8080     # another port
python3 run.py --reset         # recreate the demonstration database
python3 run.py --db /tmp/demo.db
```

## Project structure

```text
student-management-system/
├── run.py                     HTTP server, static files and JSON API
├── student_ms/
│   ├── core.py                validation, errors, router
│   ├── db.py                  schema and seed data
│   └── features/              one vertical slice per user story
│       ├── overview.py        dashboard indicators
│       ├── us01_students.py   register a student
│       ├── us02_edit_student.py
│       ├── us03_grades.py
│       ├── us04_transcripts.py
│       ├── us05_courses.py
│       (US06 extends us01_students.py with the search filter)
├── static/
│   ├── index.html             application shell
│   ├── css/style.css
│   └── js/                    core.js + one file per story
├── tests/                     38 unit tests (standard unittest)
├── docs/
│   ├── scrum/                 backlog, sprints, daily notes, review, retrospective
│   ├── clickup/               CSV export of the ClickUp list
│   ├── pull-requests.md       pull-request log and reviews
│   └── img/                   screenshots
└── scripts/screenshot.py      WebDriver documentation screenshots
```

## REST API

All responses are JSON. Errors use `{"error": "message", "field": "optional-field"}`
with status `400`, `404`, `405` or `409`.

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/health` | Liveness check. |
| GET | `/api/stats` | Dashboard indicators, ranking and distribution. |
| GET | `/api/students?q=` | List or search students; each row carries its average. |
| GET | `/api/students/{id}` | One student. |
| POST | `/api/students` | Register a student (`student_no`, `first_name`, `last_name`, `email`, `program`, `year`). |
| PUT | `/api/students/{id}` | Partial update; omitted fields are preserved. |
| GET | `/api/courses` | Course catalogue with average and number of grades. |
| POST | `/api/courses` | Create a course. |
| PUT | `/api/courses/{id}` | Update a course. |
| DELETE | `/api/courses/{id}` | Delete a course that has no grade. |
| GET | `/api/grades?student_id=&course_id=&limit=` | Recent grades, optionally filtered. |
| POST | `/api/grades` | Record a grade (`student_id`, `course_id`, `score`, `semester`). |
| DELETE | `/api/grades/{id}` | Remove a grade. |
| GET | `/api/transcripts/{student_id}` | Grades, credits, weighted average and mention. |

Example:

```bash
curl -s http://127.0.0.1:8000/api/students?q=boudjemaa | python3 -m json.tool
curl -s -X POST http://127.0.0.1:8000/api/grades \
     -H 'Content-Type: application/json' \
     -d '{"student_id":1,"course_id":5,"score":16.5,"semester":"S1"}'
```

## Tests

```bash
python3 -m unittest discover -t . -s tests -v
```

The suite covers the six user stories: validation, uniqueness, score bounds, the
weighted average, search escaping and deletion rules.

```text
Ran 38 tests in 0.111s

OK
```

## Agile process

- **Product Owner**: Mamen Ala Eddine — vision, backlog, priorities.
- **Scrum Master**: Student B — facilitation, impediments, ClickUp hygiene.
- **Developers**: Student C and Student D — implementation, tests, reviews.
- **Sprints**: two one-week sprints; 29 story points in total.
- **Definition of Done**: code reviewed, tests green, documentation updated, task
  moved to *Done* in ClickUp and the Pull Request merged into `main`.

See [`docs/scrum/`](docs/scrum/) for the artefacts and
[`docs/pull-requests.md`](docs/pull-requests.md) for the review log.

## Git workflow

- `main` is protected: no direct push, one approving review, tests must pass.
- One branch per user story: `feature/us01-student-registration`, ...
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`).
- Every branch is integrated through a Pull Request merged with `--no-ff`, so the
  history keeps the feature boundary visible.

```bash
git switch -c feature/us01-student-registration
git add .
git commit -m "feat(students): register a student with unique number and email"
git push -u origin feature/us01-student-registration
# open the Pull Request, get one review, then:
git switch main
git merge --no-ff feature/us01-student-registration
```

## Team and roles

| Role | Member | Responsibility |
| --- | --- | --- |
| Product Owner | Mamen Ala Eddine | Vision, backlog ordering, acceptance |
| Scrum Master | Student B | Events, impediments, ClickUp workflow |
| Developer | Student C | Backend slices, validation, tests |
| Developer | Student D | Front end, UX, code review |

Academic year 2026/2027 — Module *Agile Management Methods* — Dr. Ouaar Hanane,
Department of Computer Science, Mohamed Khider University of Biskra.
