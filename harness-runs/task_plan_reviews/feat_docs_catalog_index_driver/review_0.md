# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **Story index (`feat_docs_catalog_index_driver_story_plan.md`) — the scope register misses one corpus target of the plan.**
   `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `` ## Final entry — `INDEX` `` is Task 4's target and has no row. Neither derivation entry reaches it: re-running the command lists the 24 files of rows 1 to 24 and not this one. Task 4 already plans the work, so nothing is left undone.
   **Fix:** add a row with disposition `change`, Task 4, and widen the command by one alternative, `Final entry — `, so the pattern ends `…|endOfRunChecks|end-of-run check|Final entry — `. Run over the same path set, that alternative reaches this file alone.

2. **`task_1_plan.md` — `stopped: unfinished` over a finished checklist with no check configured is still `completed`.**
   The driver answers `unfinished` only when it left an entry open. The checklist on disk can still read as finished then: `CatalogCommits.save` ticks the box, the commit is refused twice, and the attempt to open the box again fails, which is only logged (`host/catalog_commits.py` → `save`, *"was not opened again"*). Until now the open `INDEX` hid this case; once the `INDEX` is the last box, the watcher would report a run as completed whose index no commit holds. It needs a refused commit and a failed file write together. Confirmed by reading `save`, `run_catalog_row` and `classify_run_exit`, not by a run.
   **Fix:** in `classify_run_exit`, treat a `docs` run's `stopped: unfinished` as `unfinished` whatever the checklist on disk says and whatever checks are configured, with a detail that names the driver's stop, and add that case to the suite.

## Nice to Have

1. **`task_4_plan.md`** — in the first Work bullet, the sentence *"Where it exists" is needed because `docs-writer` returns a `blocker` …* follows "State beside it:" and can be read as text for the instruction file. The task's last Verification bullet excludes reasons, so mark that sentence as background for the implementer.
