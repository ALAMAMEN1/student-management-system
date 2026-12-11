# Pull Request log

Every user story was integrated through a Pull Request. `main` is protected: a
branch cannot be merged without one approving review and a green test run. The
merge is always `--no-ff` so that the branch boundary stays visible in the graph.

| PR | Branch | Title | Author | Reviewer | Review result |
| --- | --- | --- | --- | --- | --- |
| #1 | `feature/us01-student-registration` | feat(students): register a student | Student C / Student D | Student D | Changes requested → approved |
| #2 | `feature/us05-course-management` | feat(courses): manage the course catalogue | Student C / Student D | Student C | Approved |
| #3 | `feature/us03-grade-entry` | feat(grades): record a grade | Student C / Student D | Student D | Changes requested → approved |
| #4 | `feature/us04-student-transcript` | feat(transcripts): credit-weighted transcript | Student C / Student D | Student D | Changes requested → approved |
| #5 | `feature/us02-edit-student` | feat(students): partial update | Student C / Student D | Student C | Approved |
| #6 | `feature/us06-search-students` | feat(search): student search | Student C / Student D | Student D | Approved |

## Review comments that changed the code

### PR #1 — register a student

> **Student D:** `us01_students.py` validates the email with its own regular
> expression while `core.py` already exposes an `email()` helper. Two validators
> will drift. Please use the shared one.

**Resolution.** `email()` moved to `core.py` and used by US01 and US02; the tests for
an invalid address now exercise a single implementation.

> **Student D:** the modal scrolls the page to the first input.

**Resolution.** `focus({ preventScroll: true })` and a fixed modal root
(`#modal-root.modal-root`) corrected the layout.

### PR #2 — course management

> **Student C:** the course code should be normalised to upper case, otherwise
> `gl401` and `GL401` create two courses.

**Resolution.** `code.upper()` before the uniqueness check; covered by the duplicate
test.

### PR #3 — grade entry

> **Student D:** a duplicate grade answers 500 with “UNIQUE constraint failed”.
> The user must not see a database error.

**Resolution.** An explicit `SELECT` before the insert returns `409` with
`field = course_id`; the SQLite constraint remains as a second line of defence.

> **Student C:** should a grade be editable? The Product Owner only asked to add
> grades in Sprint 1.

**Resolution.** Kept US03 at “add + remove”; correction will be a new story.

### PR #4 — transcript

> **Mamen (PO):** the average must be weighted by credits. A 5-credit course cannot
> count as much as a 3-credit course.

**Resolution.** `Σ(score × credits) / Σ(credits)`, displayed with the weighted points
per row and tested on a hand-computed example.

> **Student C:** a student without grades divides by zero.

**Resolution.** `average = None`, `mention = "Not graded"` and an empty state in the
screen; test added.

### PR #5 — modify a student

> **Student C:** sending only `first_name` must not erase `last_name`.

**Resolution.** The endpoint loads the row, replaces only the keys present in the
body and re-validates the result; a test asserts that the untouched fields survive.

### PR #6 — search

> **Student D:** typing `%` returns every student because `LIKE` treats it as a
> wildcard.

**Resolution.** The term is escaped (`\`, `%`, `_`) and the query uses `ESCAPE '\'`;
`test_special_characters_are_literal` locks the behaviour.

## Merge protocol

```bash
git switch main
git pull --ff-only origin main
git merge --no-ff feature/us01-student-registration \
  -m "Merge pull request #1 from team/feature/us01-student-registration"
git push origin main
```

The merge commit message references the PR number, which makes the ClickUp link and
the GitHub timeline readable side by side.
