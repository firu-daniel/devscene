# Architecture review — round 1

verdict: PASS
review_mode: full

Full review of the story index and `task_1_plan.md` … `task_9_plan.md`. Each task file sits in the layer its `_(layer: …)_` tag names:
- `host/ledger_creation.py`, the `host/screen_*` pair, `host/setup_functions.py`, the `host/*_run.py` drive and `commands/run_driver.py` are `devscene-flow-host`.
- The shipped graph and the watcher template are `cli`.
- The three contracts are `plugin`.
- `docs/` and the self-adopted `scripts/` copies are `general`.

Every planned import points down (`commands` → `host` → `records`): `run_driver.py` reads `REMOTE_SKIPPABLE` from `host/ledger_creation.py`, `setup_functions.py` reads `records/config.py` and `records/graph_hash.py`, and `engine_run.py` reads `records/ledger.py` → `ledger_path`. No task crosses a layer boundary.

The accompanying set is planned:
- each new function node gets its table row (check 11) and its `error` edge to a park resuming at itself (check 12);
- `commit_ledger` gets its `_OWED_PARK` row (check 14);
- the new module gets its docstring rule and its own suite;
- the new driver flag gets its `devscene-flow-host/README.md` command line and the watcher header's argv entry.

Every **Verification:** bullet runs only a test file its own task edits.

## Should Fix

1. **`task_3_plan.md` / `task_4_plan.md` / `task_5_plan.md` — the shipped graph gains `write_ledger` one task before the drive can feed it.** Rule: `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` (*"Contract before consumer, always"*), which the story index's `## Context` says it follows.
   - Task 3 leaves `setup_run.py` building `SetupFunctions` with no `graph_files` (*"Until then `setup_run.py` constructs `SetupFunctions` without them"*).
   - Task 4 then routes `check_task_prompt` → `write_ledger` in `cli/templates/scripts/flows/task_setup.graph.json`.
   - So between Task 4 and Task 5, every walk of the real graph fails at `write_ledger` with `no graph files to hash for the ledger's graph-hash line`. Task 4 says so itself: *"Those suites go red between this task and Task 5 and are not this task's to run or fix."*
   - The current code confirms the gap: `host/setup_run.py` → `run_setup` builds `SetupFunctions(repo_root=…, state_dir=…, branch=…, main_repo=…, engine=…, screen_state=…)`, while `EngineRequest.graph_files` already carries `table_graph_files(invocation.flows, setup + table)` (`commands/run_driver.py`).

   This is unchanged from round 0. It stays a Should Fix because ship order is plan structure, not layer placement. Under `finding_grades.md` → `## Calibration` (*"A task breaks an existing test it does not edit"*), it is the plan-structure gate's to grade.
   **Fix:** move into Task 3 the plumbing bullets of Task 5's `setup_run.py` and `engine_run.py` work: `SetupRequest.graph_files` / `remote_skipped`, `EngineRequest.remote_skipped`, and passing them through to `SetupFunctions`. Leave the gate move in Task 5. Task 5 keeps that move and the real-graph suites.

2. **`task_1_plan.md` and `task_2_plan.md` — the ledger marks are spelled as literals instead of imported from their owner.** Rule: `.claude/context/devscene-flow-host.md` → `## Shared code and constants` (*"fixed in-record literals are module-level `Final` constants in the module that reads or writes them, and another module imports them from there"*).
   - `records/ledger.py` defines `OPEN_MARK`, `DONE_MARK` and `SKIPPED_MARK`, and `host/screen_record.py` already imports all three.
   - Task 1's **Seeding** bullet (*"Rewrite `- [ ] <id>.` to `- [-] <id>.`"*) and Task 2's **The flip** bullet (*"rewritten to `- [x] <id>.`"*) name none of them.

   **Fix:** in both Work bullets, say the rewrite builds its old and new prefixes from `records/ledger.py` → `OPEN_MARK` / `SKIPPED_MARK` / `DONE_MARK`.

3. **`task_1_plan.md` — a fifth private copy of the atomic ledger replace.** Rule: `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"A responsibility that already has a home does not get a second one"*; *"Before adding a copy of anything, grep for it"*).
   - `create_ledger` is told to write *"the way `host/screen_record.py` → `_replace` does"*: `mkstemp`, prefix `.progress.`, mode `0o644`, `os.replace`.
   - Private `_replace` bodies with that prefix already exist in `host/screen_record.py`, `host/graph_change.py` and `host/commit_points.py`, and `host/observations.py` has a fourth.

   **Fix:** reuse one existing helper from `create_ledger`, or add one shared `host` helper in their place. If a fifth copy is kept on purpose, say why under the module docstring's *"Deliberately not covered"*.

4. **`task_1_plan.md` — a second parser for the §1.3 task-engine block in the suite.** Same rule as item 3.
   - `devscene-flow-host/tests/core_agreement.py` already defines `LEDGER_DOC`, `_TEMPLATES_HEADING` and `_TASK_ENGINE`, and slices the section through `_between` (used by `_template_ids`).
   - Task 1's alignment case plans its own extraction (*"Take the first ```` ```markdown ```` fence after the line starting `**Task engine**`, inside `### 1.3 Templates`"*).

   **Fix:** import `LEDGER_DOC` and the slicing from `core_agreement` by module name (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, *"A test-support module"*). Make the two heading constants public there rather than retyping the literals.

5. **`task_1_plan.md` — the unresolvable-phase `RecordError` is worded without the file it concerns.** Rule: `.claude/context/devscene-flow-host.md` → `## Errors` (*"`RecordError` … with a one-line message naming the file and the cause"*).
   Task 1's **Failures** bullet fixes the message as *"naming `phases.<name>` and saying the ledger records only `true` or `false`"*, with no file. A reader of the park cannot tell that the value to fix is in `devscene.config.json`.
   **Fix:** have the message name `records/config.py` → `CONFIG_FILENAME` beside `phases.<name>`, and have Task 1's **Refusals** case and Task 5's **Failing write** case assert that exact text.

## Nice to Have

1. **`task_1_plan.md` / `task_6_plan.md` — `none` has two owners.** Task 1's `render_ledger` writes `none` for an empty `remote_skipped`, and Task 6 adds `REMOTE_SKIPPED_NONE: Final = "none"` in `commands/run_driver.py` for the argv value. They are two wires, so this is acceptable. A `Final` for the ledger-side token in `host/ledger_creation.py`, beside `REMOTE_SKIPPABLE`, would make the pairing visible.
