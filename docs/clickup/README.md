# ClickUp configuration

The project is managed in a ClickUp workspace named **Agile – Biskra 2026/2027**.

## Hierarchy

```text
Workspace: Agile – Biskra 2026/2027
└── Space: Agile Management Methods
    └── Folder: Student Management System
        ├── List: Product Backlog      (all six user stories + subtasks)
        ├── List: Sprint 1             (18 points, 30 Nov → 4 Dec 2026)
        ├── List: Sprint 2             (11 points, 7 → 11 Dec 2026)
        └── List: Impediments          (one task per blocker, with an owner)
```

## Statuses

`Backlog → To Do → In Progress → Testing → Done`

| Status | Meaning | Entry rule |
| --- | --- | --- |
| Backlog | Ordered but not committed | Has an estimate and acceptance criteria |
| To Do | Committed to the current sprint | Assigned, with a due date |
| In Progress | Branch created and work started | Branch name linked in the task |
| Testing | Pull Request opened | Tests written, review requested |
| Done | Merged and demonstrated | PR merged, test suite green, DoD met |

ClickUp *click apps* move a task automatically when the Pull Request link is added:
a task cannot reach **Done** without a merged PR link.

## Custom fields

| Field | Type | Values |
| --- | --- | --- |
| Priority | Drop-down | High / Medium / Low |
| Story Points | Number | 1, 2, 3, 5, 8 |
| Sprint | Drop-down | Sprint 1 / Sprint 2 |
| Assignee | People | Mamen, Student B, Student C, Student D |
| Due Date | Date | End of the sprint at the latest |
| Estimate | Number (hours) | 2–10 |

## Views used during the sprint

- **Board** grouped by status — the Daily Scrum board.
- **List** grouped by Sprint — the Sprint Backlog.
- **Burn-down** (ClickUp dashboard widget) — remaining story points per day.
- **Workload** — points per assignee, to check that nobody exceeds capacity.
- **Calendar** — due dates and the review.

## Import

`clickup_tasks.csv` contains every task and subtask with its status, assignee,
points, sprint, due date and description. Import it into the *Product Backlog* list
(ClickUp: **List menu → Import → CSV**) and map the columns to the custom fields
above. The file is also the versioned backup of the board required by the
deliverables.

> The board itself lives in ClickUp; this CSV and the figures in the report are its
> reproducible export.
