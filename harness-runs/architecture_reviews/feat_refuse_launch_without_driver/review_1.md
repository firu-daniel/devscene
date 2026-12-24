# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_9_plan.md` — the `jq` check does not say where its registry fixture lives.** The Verification bullet "Run both changed `jq` filters over a registry fixture holding a paused, a plain failed, a refused and a completed record" names no location, and no target file holds the fixture. Name a file under `harness-runs/scratch/`, or pass the JSON inline to `jq`, so that nothing is planted in the source tree. Source: `plugin/instructions/probe_route.md` → `## The route`; `.claude/context/conventions.md` → `## The testing bar`.
2. **`task_11_plan.md` — the live-status list in `docs/watcher.md` is not assigned.** Task 7 makes the cleanup sweep treat a `failed` record with a non-empty `launch_refused` as live. The **When it is removed.** paragraph of `docs/watcher.md` lists the live statuses as `running`, `parked`, `park_loop` or `paused`, and Task 11's "elsewhere" bullet does not name that paragraph. Add it. Source: `.claude/context/conventions.md` → `### Where a new responsibility goes` (a decision of record goes in `docs/`).
3. **`task_1_plan.md` — a further copy of the driver and plugin planting.** `cli/test/watcher-planning-driver.test.mjs` → `pilotFixture` already plants the environment, the `installed_plugins.json` row and the per-engine plugin files. Once the shared helper owns this, state whether that suite imports the helper's per-engine file list, or why it keeps its own. Source: `.claude/context/conventions.md` → `### Where a new responsibility goes` (**Before adding a copy of anything, grep for it**).

## Nice to Have
1. **`task_7_plan.md` — the second list of live statuses.** `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_registry_foreign_copy_var` keeps its own list of the four live statuses, as evidence of local mode for `launch-sandboxed-gates.sh`. Task 7 widens only `cleanup-merged-worktrees.sh` → `live_runs`. State that the library's list stays as it is, so that the two differ on purpose. Confirmed by reading only; no failing case was found.
2. **`task_7_plan.md` — the new suite's header.** `cli/test/watcher-refused-launch.test.mjs` must open with the rule it exists to enforce and name what it leaves uncovered. The task lists its cases but not the header. Source: `.claude/context/conventions.md` → `## The testing bar`.
