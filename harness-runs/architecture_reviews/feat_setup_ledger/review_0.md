# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_4_plan.md` / `task_5_plan.md` — the shipped graph gains `write_ledger` one task before the drive can feed it.** Rule: `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` (*"Contract before consumer, always"*), which the story index's `## Context` says it follows.
   Task 4 routes `check_task_prompt` → `write_ledger` in `cli/templates/scripts/flows/task_setup.graph.json`. Task 3 leaves `setup_run.py` building `SetupFunctions` with no `graph_files`, so until Task 5 every walk of the real graph fails at `write_ledger` with `no graph files to hash for the ledger's graph-hash line`. Task 4 says so itself: *"Those suites go red between this task and Task 5 and are not this task's to run or fix."* The drive's plumbing (`SetupRequest.graph_files` / `remote_skipped`, `EngineRequest.remote_skipped`, `run_setup` → `SetupFunctions`) is the contract here and the graph is its consumer, so the order is backwards. This is graded Should Fix only because ship order belongs to plan structure more than to layer placement.
   **Fix:** move the plumbing bullets of Task 5's `setup_run.py` and `engine_run.py` work (the new fields and passing them through, not the gate move) into Task 3. Both are `devscene-flow-host` `host` modules. Then no commit has a shipped graph whose `write_ledger` cannot run. Task 5 keeps the gate move and the real-graph suites.

2. **`task_1_plan.md` and `task_2_plan.md` — the ledger marks are spelled out rather than imported from their owner.** Rule: `.claude/context/devscene-flow-host.md` → `## Shared code and constants` (*"fixed in-record literals are module-level `Final` constants in the module that reads or writes them, and another module imports them from there"*).
   `records/ledger.py` already defines `OPEN_MARK`, `SKIPPED_MARK` and `DONE_MARK`, and `host/screen_record.py` imports them. Task 1's **Seeding** bullet (*"Rewrite `- [ ] <id>.` to `- [-] <id>.`"*) and Task 2's **The flip** bullet (*"rewritten to `- [x] <id>.`"*) describe the change with literals and name none of those constants.
   **Fix:** in both Work bullets, say that the rewrite builds its old and new prefixes from `records/ledger.py` → `OPEN_MARK` / `SKIPPED_MARK` / `DONE_MARK`.

3. **`task_1_plan.md` — a fifth private copy of the atomic-replace helper.** Rule: `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"A responsibility that already has a home does not get a second one"*, *"Before adding a copy of anything, grep for it"*).
   `create_ledger` is told to write *"the way `host/screen_record.py` → `_replace` does"*. Private `_replace` bodies already exist in `host/screen_record.py`, `host/graph_change.py`, `host/commit_points.py` and `host/observations.py`.
   **Fix:** have `create_ledger` reuse one existing helper, or put one shared `host` helper in place of them. If a fifth copy is kept on purpose, the module docstring's *"Deliberately not covered"* should say why.

4. **`task_1_plan.md` — a second parser for the §1.3 task-engine block in the suite.** Same rule as item 3.
   `devscene-flow-host/tests/core_agreement.py` already reads `LEDGER_DOC` → `_TEMPLATES_HEADING` / `_TASK_ENGINE` through `_between` (used by `_template_ids`). Task 1's alignment case plans its own extraction (*"Take the first ```` ```markdown ```` fence after the line starting `**Task engine**`, inside `### 1.3 Templates`"*).
   **Fix:** import `LEDGER_DOC` and the heading constants from `core_agreement`, the suite's support module, by module name (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, *"A test-support module"*), and reuse its section slicing. Do not re-derive the heading literals.

## Nice to Have

1. **`task_1_plan.md` / `task_6_plan.md` — `none` has two owners.** Task 1's `render_ledger` writes `none` for an empty `remote_skipped`, and Task 6 adds `REMOTE_SKIPPED_NONE: Final = "none"` in `commands/run_driver.py` for the argv value. These are two different wires, so this is acceptable. Defining the ledger-side token as a `Final` in `host/ledger_creation.py` beside `REMOTE_SKIPPABLE` would make the pairing visible.
