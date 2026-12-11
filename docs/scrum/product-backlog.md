# Product Backlog — Student Management System

**Product vision.** Develop a simple and user-friendly Student Management System that
allows university staff to efficiently manage students, courses and grades.

**Product goal (2026/2027).** Replace the shared spreadsheet used by the department
with one traceable source of truth for registrations, course catalogue and results,
usable during a two-week Agile practical work.

**Definition of Ready.** A story is ready when it has an actor, a benefit, at least
one acceptance criterion, an estimate in story points and no unresolved dependency.

**Definition of Done.** A story is done when the code is reviewed in a Pull Request,
the automated tests pass, the screen works in the browser, the README/API table is
updated and the ClickUp task is in *Done*.

| ID | Product backlog item | Priority | Points | Sprint | Acceptance criteria | Status |
| --- | --- | --- | --- | --- | --- | --- |
| US01 | Register a student | High | 5 | 1 | Number and email unique; blank name, invalid email and year outside 1–5 refused; new record visible immediately | Done |
| US05 | Manage courses | Medium | 5 | 1 | Create/update/delete a course; unique code; 1–10 credits; S1/S2; a course with grades cannot be deleted | Done |
| US03 | Record a grade | High | 8 | 1 | Score 0–20; student and course must exist; one grade per student/course; duplicate refused | Done |
| US04 | View a transcript | High | 5 | 2 | Grades listed per course; average weighted by credits; credits and mention displayed | Done |
| US02 | Modify a student | Medium | 3 | 2 | Partial update; unchanged fields preserved; unique number/email still enforced | Done |
| US06 | Search a student | Low | 3 | 2 | Case-insensitive partial match on name, number, email or programme; empty result handled | Done |
| — | **Total** | | **29** | | Sprint 1 = 18, Sprint 2 = 11 | |

## Ordering rationale

1. **US01 first** — nothing can be graded before a student exists; it is also the
   walking skeleton of the architecture (validation → SQLite → REST → screen).
2. **US05 second** — grades need a course; it is the second half of the domain.
3. **US03 last in Sprint 1** — it closes the value chain *student → course → grade*
   and gives the Product Owner something meaningful to review.
4. **US04 opens Sprint 2** — it turns raw grades into the information the student
   actually needs; the credit-weighted average is the main review finding.
5. **US02 then US06** — corrections and retrieval become useful only once the data
   set is large enough; both are cheap and low risk.

## Estimation

Planning poker with the Fibonacci scale (1, 2, 3, 5, 8, 13). Reference story:
US02 = 3 points (one endpoint, one form, three validation branches). US03 = 8
because it crosses two aggregates, adds a uniqueness rule and drives two screens.
Velocity after Sprint 1: **18 points**. Sprint 2 commitments were sized accordingly
(11 points) to leave room for review feedback and the documentation.
