### Task 12 — Plant the closing entries in the round drive harnesses, and derive their flows from the tables

**Goal:** Keep the existing round drive suites on their own subject once a round has closing entries and a statistics row. Their planted ledgers carry the five closing lines, their recorded graph hash follows the phase tables, and a drive past a passing gate round hands off at the docs entry instead of dispatching the new writer.

**Depends on:** Task 4, whose round template block gives the closing lines after `RG.`, in order: `R5d. Docs phase resolved …`, `R5s. Post-user-review statistics resolved …`, `R5o. Improvement observations resolved …`, `R5c. Clarification digest resolved …`, `R5. Round complete …`. The driver hands off at an open ledger entry that precedes a row's first entry and that no row owns (`host/engine_run.py`, step 7). So with `R5d` open, a drive past a passing gate round hands off `next: R5d`, before Task 13's row exists and after.

**Where this task stops.** It adds no case and changes no source. Task 13 adds the statistics row to `PHASE_TABLES["user_review"]`. The flows these harnesses record their graph hash over then change, so they must be read from the tables, not listed. Task 14's statistics drive suite builds on `review_gates_drive_run.py` and plants `R5d` through the parameter added here. The fix, UI-test plan and fix-planning drives still hand off `next: RG` and are not edited.

### Targets

- `devscene-flow-host/tests/fix_item_drive_run.py`
- `devscene-flow-host/tests/review_gates_drive_run.py`
- `devscene-flow-host/tests/test_user_review_run_gates_drive.py`
- `devscene-flow-host/tests/test_user_review_run_gates_interruptions.py`

**Work:**

- [ ] **The recorded flows.** In both harness modules, `_ROUND_FLOWS` becomes the flows of `host/phases.py` → `SETUP_TABLES["user_review"]` and then `PHASE_TABLES["user_review"]`, in table order, which is the order the engine's `graph_files` hashes them in. Today's tuple is that list. Each module's docstring says why: the planted graph hash must be the one the drive computes, or the graph-change gate parks.
- [ ] **`fix_item_drive_run.py`'s ledger.** After `RG.`, the planted template carries the five closing lines, each `[ ]`. Write them in the harness's short entry-text style, as its `RU` and `R4` lines are.
- [ ] **`review_gates_drive_run.py`'s ledger.** `plant_round` gains the keyword `docs_mark: str = " "`, written as `R5d`'s mark, with `R5s`, `R5o`, `R5c` and `R5` open. The module docstring's *"and `RG` and `R5` open"* becomes `RG` and the round's closing entries open, `R5d` as `docs_mark` gives it.
- [ ] **The Run gates drive suites.** In `test_user_review_run_gates_drive.py` and `test_user_review_run_gates_interruptions.py`, every hand-off after a pass expected as `next: R5` becomes `next: R5d`, the constants renamed to match (`_NEXT_R5` → `_NEXT_R5D`), and their header lines say so. Assertions on `R5`'s own mark stay as they are.

**Verification:**

- `tests/test_user_review_run_gates_drive.py` and `tests/test_user_review_run_gates_interruptions.py` each pass on their own.
- `git grep -n "next: R5\\\\n" -- devscene-flow-host/tests/test_user_review_run_gates_drive.py devscene-flow-host/tests/test_user_review_run_gates_interruptions.py` prints nothing.
- Neither harness module spells a user-review flow name in `_ROUND_FLOWS`.

**Deviations from plan:**
- `test_user_review_run_gates_interruptions.py`'s header names no hand-off entry, so it gained no line: only its constant and its `next: R5d` literals changed. The drive suite's header line now says it hands off at `R5d`.
- The other suites built on the edited harness modules — `test_user_review_fixes_drive.py`, `test_user_review_fixes_interruptions.py`, `test_user_review_ui_test_plan_drive.py`, `test_user_review_ui_test_plan_interruptions.py` (through `ui_test_plan_drive_run.py`) — were not run: they are test files this unit did not edit (`unit_loop_core.md` → `## The test-run rule` point 1); deferred to the Run gates phase.
- Tree guard `test/no-container-home-paths.test.mjs` (covers `**/*.md`) was selected only by the untracked `harness-runs/improvement_observations/feat_user_review_statistics_driver.md`, which this unit did not write; skipped: neither `.claude/context/devscene-flow-host.md` nor `.claude/context/conventions.md` states a single-file command for a `cli/test/*.mjs` file.
