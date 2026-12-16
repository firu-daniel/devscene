# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **Register gap, disposition (ii): no derivation entry reaches the non-Markdown corpus sites (`fix_park_point_no_work_story_plan.md` → `## Scope register`).** This was raised in round 0. It was neither resolved nor recorded under `## Rejected findings`, so it is raised again.
   I re-ran E1, E2 and E3 verbatim. Every file they print is a row: E1 reaches rows 1–12 and 14, E2 reaches rows 1 and 15–20, and E3 reaches rows 6, 7, 9, 11, 13, 21 and 22. I re-walked P1 over `harness-runs/lessons.md`, and every rule its decision rule reaches is one of rows 23–31. All three command entries are limited to `-- '*.md'`, though, and the plan's targets include durable corpus text that is not Markdown. A strictly wider command reaches sites that no entry reaches today:
   `git grep -l 'already_passing' -- ':!harness-runs' ':!examples' ':!*.py' ':!*.md'`
   It newly reaches:
   - `cli/templates/scripts/flows/task_implementation.graph.json`, `task_parity_review.graph.json`, `task_architecture_review.graph.json`, `task_branch_review.graph.json`, `task_skeptic_review.graph.json` and `task_run_gates.graph.json`: Copy template, `change`, Task 1.
   - The same six files under `scripts/flows/`: Copy self-adopted, `change`, Task 5.
   - `plugin/schemas/layer-implementer.return.json`: `change`, Task 2.
   - `cli/templates/scripts/lib/unit-commit-lib.sh` → the `ucl_body_record` signature comment (Copy template), and `scripts/lib/unit-commit-lib.sh`, the same comment (Copy self-adopted): `no-change`. The wrapper is unchanged, and the no-work path already writes `mark <token> done — <set>`.

   Every site here that must change is already in a task's `### Targets`, so nothing would be built wrong. That is why this is a Should Fix. Add the wider command as a derivation entry, or widen E1 to it, and add the rows above, one row per mirrored copy.
