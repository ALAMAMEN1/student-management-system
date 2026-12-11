# Sprint 1 Review — 4 December 2026

**Attendees.** Mamen Ala Eddine (Product Owner), Student B (Scrum Master),
Student C and Student D (Developers).

**Increment.** Tag `v0.1.0` on `main` (merge commits of PR #1, #2, #3).
**Goal.** Demonstrate the chain *register a student → create a course → record a grade*.

## Demonstration script

| # | Step | Expected result | Verdict |
| --- | --- | --- | --- |
| 1 | Open the Students screen | 10 seeded students with their averages | Accepted |
| 2 | Register `202335269999 / Karim Zeroual` | Toast, row appears immediately, counter 11 | Accepted |
| 3 | Submit the same number again | Field error “already registered”, no duplicate | Accepted |
| 4 | Create course `GL404 / Software Project Management / 4 credits` | Row appears in the catalogue | Accepted |
| 5 | Try to delete `GL401` | Refused: the course already has 10 grades | Accepted |
| 6 | Record `16.5` for Karim in `GL404` | Grade listed with the student and course names | Accepted |
| 7 | Record the same grade twice | Refused with an explicit message | Accepted (after fix) |
| 8 | Record `25` | Refused, score must be between 0 and 20 | Accepted |

## Product Owner decision

US01, US05 and US03 are **accepted**. 18 of 18 committed points are Done.

## Feedback that changed the backlog

| Feedback | Consequence |
| --- | --- |
| “A transcript must show a credit-weighted average, not the mean of the course averages.” | US04 rewritten with an explicit acceptance criterion; weighted formula tested. |
| “I could not find a student quickly once the list grew.” | US06 promoted to Sprint 2 and estimated at 3 points. |
| “A student with no grade should still have a readable transcript.” | Empty-transcript case added to US04 and to the tests. |
| “Errors must say which field is wrong.” | API errors now carry a `field`; the modal highlights it. |

## Metrics

| Indicator | Value |
| --- | --- |
| Committed / accepted points | 18 / 18 |
| Pull Requests merged | 3 |
| Tests at the end of the sprint | 22 |
| Defects found during the review | 3 (modal scroll, duplicate grade 500, delete rule) |
| Defects fixed before acceptance | 3 |
| Velocity | 18 points |
