# Sprint Retrospective — 4 December 2026

Format: *Start / Stop / Continue*, followed by two improvements with an owner and a
date. The Scrum Master facilitates; the Product Owner listens.

## What went well (Continue)

- **Vertical slices.** Each story delivered its schema change, endpoint, test and
  screen in one branch; reviews were short because the diff had a single purpose.
- **A shared validator.** `core.py` centralised trimming, length, range and email
  checks, so US02 reused US01 instead of copying it.
- **Early integration.** Branches lived less than two days; `main` was never broken.
- **A real Definition of Done.** “Tests green + reviewed + ClickUp updated” prevented
  the usual end-of-sprint documentation rush.
- **The daily Scrum stayed at 15 minutes** because impediments were written in the
  board instead of being discussed at length.

## What did not go well (Stop)

- **A 500 error instead of a 409** on duplicate grades: the database constraint was
  doing the validation. Stop relying on SQLite errors for user-facing rules.
- **`index.html` conflicts.** Two branches adding a script tag at the same place
  produced a trivial but annoying conflict. Stop editing the shell in parallel.
- **Estimates without a reference.** US03 was estimated at 4 then took 8; the team
  had no reference story for multi-entity work.
- **Screenshots taken by hand** produced inconsistent documentation. Stop manual
  capture; script it (`scripts/screenshot.py`).

## What to improve (Start)

1. **Reference stories for estimation.** Keep US02 (3 points) as the reference and
   split anything larger than 8 points.
2. **Contract-first UI work.** Publish the JSON shape in the Pull Request before the
   front end starts, so the two Developers never block each other.
3. **Automated screenshots** at the end of each sprint, from the running application.

## Action items

| Action | Owner | Due |
| --- | --- | --- |
| Write the JSON contract in every PR description | Student C | Sprint 2, day 1 |
| Add a “duplicate reference” checklist item to the PR template | Student B | 7 December |
| Replace manual screenshots by `scripts/screenshot.py` | Student D | 11 December |
| Split US03 into API and UI tasks in ClickUp | Mamen (PO) | 7 December |

## Follow-up at the end of Sprint 2

All four actions were completed. The conflict on `index.html` disappeared because
Sprint 2 branches touched different files, and the two estimation errors were
absorbed by the contingency. The weighted-average remark from the review confirmed
that the Product Owner must see a running Increment, not a document.
