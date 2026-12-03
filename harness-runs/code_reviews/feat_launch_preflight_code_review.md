# Code Review: feat_launch_preflight

## Context

**Branch:** `feat_launch_preflight`
**Date:** 2026-12-03
**Reviewed:** the whole branch diff against `origin/dev`, 49 files. In it: the new `task_setup` graph and its `OUTER_LOOP_SCRIPTS` row (Task 1); the graph-hash sentence in `plugin/instructions/autonomous_pause_and_ledger.md` (Task 2); `read_current_branch` and `read_open_questions` (Task 3); the per-flow walk store and the legacy-layout discard (Task 4); the `cli` walker-suite path moves (Task 11); `SETUP_TABLES` and `SetupFunctions` (Task 5); core agreement and check 15 over the setup graph (Task 6); `run_setup` (Task 7); the branch check and setup rows in `run_engine` (Task 8); the flow-host README and the developer docs (Tasks 9 and 10). 23 run-artifact files excluded from the reviewed diff.

**Tests.** Every new module ships its own suite: `tests/test_setup_run.py`, `tests/test_setup_functions.py` and `tests/test_worktree_branch.py`. Each opens with its *"The rule this file exists to enforce"* header and plants its records under `tmp_path`. The engine, store, graph-change, clarification, call-failure, phase and core-agreement suites were extended for the new behaviour. `test_engine_run.py` covers the branch mismatch, the detached HEAD, the missing-prompt park before the ledger is read, and the once-only graph-change park on a ledger that recorded the planning graph alone. No new test reads a tree of files, so no `treeGuards` entry is owed. This review ran no suite; whether the suites pass is for the Run gates phase to establish.

**Pass 0.** The grep sweep (`review-sweep.sh`) exited `0`, with 0 hits and so 0 findings. The new-exported-symbol caller check found every new public name under `devscene-flow-host/src/` called outside its defining file, or used inside it as the module's own helper (`task_prompt_path`, `PRESENT_OUTCOME`, `BRANCH_MISMATCH`, `TASK_SETUP_PHASE`). No feature is unwired.

**Parity.** `phases.parity` is `false`, so this review did no reference-implementation cross-check and the call-out section is empty.

**Leads checked.** The task-plan reviewer's round-2 incidental findings named four statements on the walk-store path. `devscene-flow-host/README.md` was updated on this branch. `docs/remote-execution.md` → **The walker state.** and `cli/templates/scripts/README.md` ("one file per branch") are still stale, and they are Finding 2. The `docs/flow-graph-walker.md` decision records are dated, and the branch's new **Changed 2026-12-03 (`feat_launch_preflight`)** record supersedes them.

**Outside this review's remit.** `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` still gives the walk file as `<stateDir>/.flow_walker_state/<quote(branch, safe="")>.json`. It is a conventions document and no task may edit it, so the story plan's scope register (row 1) leaves it for a supervised `/devscene:analyze` re-run or a hand edit.

**Pass 2.** The per-unit findings root `harness-runs/task_plan_point_reviews/feat_launch_preflight_task_plan/` does not exist, because per-unit review was off. Nothing was carried over.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Say the walker state holds one walk file per flow and branch _(layer: cli, general)_
2. [ ] **Finding 1** — Point the missing-prompt park's local route at a commit in the run copy, not the inbox _(layer: devscene-flow-host)_

---

## Must Fix

### 1. The missing-prompt park tells a local run to drop the prompt into the inbox, which the watcher refuses while that run is parked
→ [finding_1.md](feat_launch_preflight_code_review/finding_1.md)

---

## Should Fix

### 2. Two documents still say the walker state holds one walk file per branch
→ [finding_2.md](feat_launch_preflight_code_review/finding_2.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
