# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_7_plan.md` describes the interval-only record as it was before this round's revision** — its last Work bullet says "a launch that ran no session still adds its interval to an existing record, so it is committed too". `task_3_plan.md` now also writes a record holding the interval and an empty `sessions` array when no record exists, so the sentence for `docs/watcher.md` covers only one of the two cases. The text only describes the tool and no step fails because of it, so this is not a Must Fix. Source: `.claude/context/conventions.md` → `### Where a new responsibility goes` (a measured fact or a decision of record lives in `docs/`).
   **Fix:** have the bullet say that such a launch adds its interval to the record, and that a record with no session is created when there is none yet.
2. **`task_7_plan.md` leaves the new log file out of the watcher document's file table** — `docs/watcher.md` → **Where its output goes.** lists a run's `<branch>.log` and `<branch>.stream.jsonl`. `task_1_plan.md` makes the watcher write `<branch>.work-intervals.jsonl` beside them, but Task 7's Work stays inside `### Run analytics`, and the story index's scope register has no row for the table. The table is descriptive, so this is not a Must Fix. Source: `.claude/context/conventions.md` → `### Where a new responsibility goes`.
   **Fix:** add a Work bullet to Task 7 for a `<branch>.work-intervals.jsonl` row in that table, and a matching row in the index's scope register.
