# Sprint 2 plan — results, corrections and retrieval

**Dates.** Monday 7 December 2026 → Friday 11 December 2026 (5 working days).

**Sprint Goal.** *A student can read a correct, credit-weighted transcript, the
administration can correct a record, and any student can be found in under three
seconds.*

**Origin.** US04 and US06 were promoted by the Product Owner after the Sprint 1
Review; US02 was already planned. The weighted average came from a review remark:
an arithmetic mean over courses of different weights is not an academic average.

## Capacity

| Member | Available days | Focus factor | Capacity (points) |
| --- | --- | --- | --- |
| Student C | 5 | 0.8 | 9 |
| Student D | 5 | 0.8 | 8 |
| Student B | 2 | 0.8 | — |
| **Team** | | | **11** |

## Sprint Backlog

| Task (ClickUp) | Story | Owner | Estimate | Status at review |
| --- | --- | --- | --- | --- |
| Transcript query with credit-weighted average | US04 | Student C | 3 | Done |
| Transcript screen with GPA ring and print styles | US04 | Student D | 2 | Done |
| `PUT /api/students/{id}` partial update | US02 | Student C | 2 | Done |
| Edit modal wired through the students-table hook | US02 | Student D | 1 | Done |
| Search filter on name, number, email and programme | US06 | Student C | 2 | Done |
| Search box, debounce, empty state | US06 | Student D | 1 | Done |
| Documentation, screenshots, final test pass | all | Student B | 1 | Done |
| **Total** | | | **12** | 11 accepted |

## Risks identified during planning

| Risk | Probability | Impact | Mitigation |
| --- | --- | --- | --- |
| `%` or `_` typed in the search box acts as a wildcard | Medium | Medium | Escape the term and test it (`test_special_characters_are_literal`) |
| Partial update overwrites untouched fields with `null` | High | High | Load the current row, replace only the keys present in the body |
| Edit button duplicated after every table refresh | Medium | Low | Hook array rendered with the row; listeners rebound on refresh |
| Printing the transcript includes the navigation | High | Low | `@media print` rules hide the shell |

## Sprint 2 outcome

11 of 11 points accepted. The Increment was demonstrated on 12 December 2026 in
front of the Product Owner; no story was returned to the backlog. Velocity dropped
from 18 to 11 because the sprint contained more documentation and review work than
new functionality, which is expected in the last sprint of the practical work.
