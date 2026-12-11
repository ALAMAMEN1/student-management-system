# Sprint 1 plan — walking skeleton and grade entry

**Dates.** Monday 30 November 2026 → Friday 4 December 2026 (5 working days).

**Sprint Goal.** *An administrator can register a student, create a course and record
a grade; every rule of these three operations is enforced by the server and covered
by a test.*

**Why this goal.** At the end of the sprint the Product Owner must be able to replay
the whole value chain in the browser: student → course → grade. Anything that does
not serve that chain is excluded.

## Capacity

| Member | Available days | Focus factor | Capacity (points) |
| --- | --- | --- | --- |
| Student C (backend) | 5 | 0.8 | 10 |
| Student D (front end) | 5 | 0.8 | 8 |
| Student B (Scrum Master, testing) | 3 | 0.8 | included above |
| **Team** | | | **18** |

## Sprint Backlog

| Task (ClickUp) | Story | Owner | Estimate | Status at review |
| --- | --- | --- | --- | --- |
| Model students and the SQLite schema | US01 | Student C | 2 | Done |
| `POST /api/students` + validation | US01 | Student C | 3 | Done |
| Students screen and registration modal | US01 | Student D | 2 | Done |
| Course CRUD API and delete rule | US05 | Student C | 3 | Done |
| Course catalogue screen | US05 | Student D | 2 | Done |
| Grade entry API with uniqueness | US03 | Student C | 4 | Done |
| Grade entry form and recent grades | US03 | Student D | 2 | Done |
| Unit tests for US01, US05, US03 | all | Student C | 2 | Done |
| ClickUp board, branch protection, PR template | all | Student B | 1 | Done |
| **Total** | | | **21** | 18 accepted |

The sum exceeds the nominal capacity on purpose: 3 points were contingency for the
first contact with SQLite. They were not consumed; the team accepted 18 points.

## Risks identified during planning

| Risk | Probability | Impact | Mitigation |
| --- | --- | --- | --- |
| SQLite `UNIQUE` error surfaces as HTTP 500 | Medium | High | Check uniqueness before insert, map conflicts to 409 |
| Two Developers edit `index.html` simultaneously | High | Low | One script tag per story, merged sequentially |
| Grade score entered as text | Medium | Medium | Server-side cast + range check, HTML `type=number` |
| Demo database diverges from tests | Low | Medium | `--reset` option and seeded data |

## Definition of Done for Sprint 1

- [x] All acceptance criteria of US01, US05, US03 verified manually and by a test.
- [x] Pull Requests #1–#3 reviewed by a second Developer and merged with `--no-ff`.
- [x] `python3 -m unittest discover -t . -s tests` is green (22 tests at the end of Sprint 1).
- [x] ClickUp tasks moved to *Done* and the Sprint 1 burn-down updated.
- [x] README documents how to start the application and the new endpoints.
