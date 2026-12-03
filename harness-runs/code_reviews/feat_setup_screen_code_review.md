# Code Review: feat_setup_screen

## Context

**Branch:** `feat_setup_screen`
**Date:** 2026-12-03
**Reviewed:** the whole branch diff against `origin/dev`: 35 files, 3079 insertions and 141 deletions. 21 run-artifact files excluded from the reviewed diff. The review covers the `task_setup` graph template and its self-adopted copy (Task 1 and Task 9); the plugin's screen and ledger instructions (Task 2); the new flow-host modules `host/screen_calls.py`, `host/screen_record.py`, `records/worktree_status.py`, `host/screen_functions.py` and `host/screen_dispatch.py`, plus `--path` on `commit_artifact` and `reply_text` in `session_stream` (Tasks 3–6); the dispatching `run_setup` and the `engine_run` plumbing (Task 7); check 10's `PROMPT_SOURCE_DOCUMENTS` and the flow-host README (Task 8); and `docs/flow-graph-walker.md` and `docs/watcher.md` (Task 9). The tests that ship with them are included.

**Headline.** The screen is built as the story index decided. The graph is a fixed cycle. Every function node's `error` edge parks at `<ask>` and resumes at itself (check 12). The reviewer's reply reaches the script's verdict file through `ScreenReplySink`. `SAFE` pairs are written under `P0` and committed as `ledger-flip --entry P0`. Passed edits are committed as `rescreened-input` with `--push`. `<screen_park>` parks are left only once no top-level question is open, and `screen_park` checks before it writes. The writer-pair filter drops both the screen origin and the setup origin (`host/planning_entry.py`). The `cli/templates/scripts/flows/task_setup.graph.json` and `scripts/flows/task_setup.graph.json` copies are byte-identical. Every accompanying test the conventions documents require is present: one module-docstring-headed suite per new module, drive cases in `tests/test_setup_run.py` for the owed paths, and check 10's planted cases. This review ran no test suite; whether the tests pass is for the Run gates phase to establish. No `<state_dir>/lessons.md` entry is breached.

**Pass 0.** (a) `review-sweep.sh` exited `0`: no hits, so no findings came from the sweep. (b) Every new exported symbol is called from outside its defining file, across every layer path: `run_plan`, `run_park`, `run_verdict`, `screen_script_path`, `verdict_file_path` and `SCREEN_ORIGIN`; `ScreenFunctions`, `ScreenState` and `SCREEN_FUNCTIONS`; `ScreenPromptBuilder` and `ScreenReplySink`; `append_screened_line` and `SCREEN_ENTRIES`; `modified_tracked_paths`; `reply_text`; `graph_contracts`; and `PROMPT_SOURCE_DOCUMENTS`. None is dead.

**Parity.** `phases.parity` is `false`, so no parity cross-check runs and the call-out section is empty. **Pass 2:** the per-unit review folder `harness-runs/task_plan_point_reviews/feat_setup_screen_task_plan/` does not exist (per-unit review was off), so nothing was carried over. **Planning-round leads:** the one incidental note (architecture round 1, about the real-graph suites staying red from Task 1 until Task 8) is checked and stale. Task 8 landed check 10's widening, and `test_the_real_setup_graph_agrees_with_the_real_documents` asserts no violation.

The four findings below are all Should Fix. There are none in Must Fix or Nice to Have.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 4** — Correct the plugin's driver paragraph: only a failed reviewer dispatch is the screen-origin halt _(layer: plugin)_
2. [ ] **Finding 3** — Name the run driver as a caller and reader in the screen script's header, both copies _(layer: cli, general)_
3. [ ] **Finding 2** — State in `ScreenFunctions`' docstring that the cycle ends only for an engine with a screen entry _(layer: devscene-flow-host)_
4. [ ] **Finding 1** — Make `SetupFunctions`' `main_repo` required, so the screen never falls back to the run copy _(layer: devscene-flow-host)_

---

## Must Fix

None.

---

## Should Fix

### 1. `SetupFunctions` defaults `main_repo` to the run copy, against the screen functions' own "never the run copy" rule
→ [finding_1.md](feat_setup_screen_code_review/finding_1.md)

### 2. The docs engine, which records nothing, would re-screen its checklist without end in the cycle `ScreenFunctions` says it supports
→ [finding_2.md](feat_setup_screen_code_review/finding_2.md)

### 3. `prompt-injection-screen.sh`'s header still names the orchestrating session as its only caller and verdict writer
→ [finding_3.md](feat_setup_screen_code_review/finding_3.md)

### 4. The plugin says the driver's fail-closed halt is "step 0's park, raised as step 0 raises it", but a failed script call parks as `task_setup <node>`
→ [finding_4.md](feat_setup_screen_code_review/finding_4.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
