# Contributing

## Branches

| Prefix | Use | Example |
| --- | --- | --- |
| `feature/` | A user story | `feature/us03-grade-entry` |
| `fix/` | A defect found in review or testing | `fix/duplicate-grade-409` |
| `docs/` | Documentation only | `docs/sprint-2-report` |
| `chore/` | Tooling, dependencies, configuration | `chore/screenshot-script` |

Branch from an up-to-date `main`, keep the branch shorter than two days and rebase
on `main` before opening the Pull Request.

## Commits

Conventional Commits, imperative mood, one logical change per commit:

```text
feat(students): register a student with unique number and email
test(students): refuse a duplicate student number
fix(grades): return 409 instead of 500 on a duplicate grade
docs(readme): document the transcript endpoint
```

A commit must leave the test suite green. Do not commit `data/`, `__pycache__/` or
editor files (see `.gitignore`).

## Pull Request

1. Fill the PR template: story, what changed, how it was tested, screenshot.
2. Request a review from the other Developer.
3. Address every comment or explain why it is out of scope.
4. Merge with `--no-ff`; delete the branch.
5. Move the ClickUp task to **Done**.

## Definition of Done

- [ ] Acceptance criteria verified manually and by a test.
- [ ] `python3 -m unittest discover -t . -s tests` passes.
- [ ] One approving review.
- [ ] README / API table updated when the contract changes.
- [ ] ClickUp task in **Done**, PR linked.
