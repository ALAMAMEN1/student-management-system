# Git workflow

## Branches

```text
main
 ├── feature/us01-student-registration   (PR #1)
 ├── feature/us05-course-management      (PR #2)
 ├── feature/us03-grade-entry            (PR #3)
 ├── feature/us04-student-transcript     (PR #4)
 ├── feature/us02-edit-student           (PR #5)
 └── feature/us06-search-students        (PR #6)
```

`main` always contains a working Increment. A feature branch contains one story, its
tests and the screen that exposes it. Branches are merged in sprint order, so each
one is built on the previous Increment and the conflicts stay trivial.

## Commands used for each story

```bash
git switch main
git pull --ff-only origin main
git switch -c feature/us03-grade-entry

# ... implementation ...

git add student_ms/features/us03_grades.py tests/test_us03_grades.py
git commit -m "feat(grades): record a grade for a student in a course"

git add static/js/grades.js static/index.html student_ms/features/__init__.py
git commit -m "feat(grades): add the grade entry screen"

git push -u origin feature/us03-grade-entry
# GitHub -> New Pull Request -> request review -> merge (--no-ff)
```

## Rules enforced on GitHub

| Rule | Setting |
| --- | --- |
| No direct push to `main` | Branch protection |
| One approving review | Required reviewers |
| Tests must pass | Status check on the `tests` workflow |
| Linear merge history | “Merge commit” allowed, squash disabled |
| Branch deleted after merge | Automatic |

## Tags

| Tag | Content | Date |
| --- | --- | --- |
| `v0.1.0` | Sprint 1 Increment: US01, US05, US03 | 4 December 2026 |
| `v0.2.0` | Sprint 2 Increment: US04, US02, US06 | 11 December 2026 |
