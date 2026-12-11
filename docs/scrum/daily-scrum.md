# Daily Scrum notes

Fifteen minutes, standing, same question for everybody: *what did I do yesterday,
what will I do today, what is blocking me?* The Scrum Master writes one line per
person in ClickUp and updates the board immediately after the meeting.

## Sprint 1 — 30 November → 4 December 2026

### Day 1 — Monday 30 November

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | — | Schema `students`, `courses`, `grades`; router skeleton | None |
| Student D | — | Application shell, sidebar and design tokens | Needs the JSON shape of `/api/students` |
| Student B | — | ClickUp workspace, statuses, branch protection | GitHub organisation not created yet |
| Mamen (PO) | — | Confirm the acceptance criteria of US01 and US03 | None |

**Action:** Student C published the JSON contract in the PR description before lunch;
Student D unblocked in the afternoon.

### Day 2 — Tuesday 1 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | Schema and router | `POST /api/students`, validation, 8 tests | None |
| Student D | Shell and CSS | Students table + registration modal | Modal focus scrolls the page (fixed later) |
| Student B | ClickUp and protection | First Pull Request review checklist | None |
| Mamen (PO) | Acceptance criteria | Test the registration form | None |

### Day 3 — Wednesday 2 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | US01 merged | Course CRUD and delete rule | Delete must refuse a course with grades |
| Student D | Students screen | Course catalogue screen | None |
| Student B | Review of PR #1 | Refinement of US04 and US06 | None |
| Mamen (PO) | Reviewed US01 | Prioritise US04 over US02 | None |

### Day 4 — Thursday 3 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | Course CRUD | Grade entry, uniqueness rule, tests | Duplicate grade returned 500 before the explicit check |
| Student D | Courses screen | Grade entry form and recent grades | Needs the course list endpoint (available) |
| Student B | Refinement | Test the three screens end to end | None |
| Mamen (PO) | — | Prepare the Sprint Review scenario | None |

### Day 5 — Friday 4 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | Grade entry | Fix the 409 mapping, run the full suite | None |
| Student D | Grade screen | Prepare the demonstration data set | None |
| Student B | End-to-end test | Sprint Review and Retrospective facilitation | None |
| Mamen (PO) | Review scenario | Accept or reject the Increment | None |

**Sprint 1 result:** 18/18 committed points accepted, 22 tests green, 3 Pull Requests
merged.

## Sprint 2 — 7 → 11 December 2026

### Day 6 — Monday 7 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | — | Transcript query with weighted average | None |
| Student D | — | Transcript screen (GPA ring, print) | Needs the transcript JSON contract |
| Student B | — | Create the Sprint 2 ClickUp list and burn-down | None |
| Mamen (PO) | — | Confirm that the average is weighted by credits | None |

### Day 7 — Tuesday 8 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | Transcript endpoint | `PUT /api/students/{id}` partial update | None |
| Student D | Transcript screen | Edit modal through the table hook | Edit button must not duplicate |
| Student B | Sprint 2 board | Review PR #4 | None |
| Mamen (PO) | — | Test the transcript of a student without grades | None |

### Day 8 — Wednesday 9 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | Partial update | Search filter with escaped `LIKE` | `%` acts as a wildcard |
| Student D | Edit modal | Search box with debounce and empty state | None |
| Student B | Review of PR #5 | Check that `main` is still green | None |
| Mamen (PO) | Tested US02 | Validate search on number and email | None |

### Day 9 — Thursday 10 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | Search merged | Documentation of the API table | None |
| Student D | Search screen | Final visual pass and screenshots | None |
| Student B | Green `main` | Prepare the demonstration script | None |
| Mamen (PO) | — | Review the backlog for leftovers | None |

### Day 10 — Friday 11 December

| Member | Yesterday | Today | Impediment |
| --- | --- | --- | --- |
| Student C | Documentation | Full test suite and tag `v0.2.0` | None |
| Student D | Screenshots | Demonstrate the five screens | None |
| Student B | Demo script | Sprint Review and Retrospective | None |
| Mamen (PO) | — | Accept the Increment | None |

**Sprint 2 result:** 11/11 points accepted, 38 tests green, 3 Pull Requests merged.
