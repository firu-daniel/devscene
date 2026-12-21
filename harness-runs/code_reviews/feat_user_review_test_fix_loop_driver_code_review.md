# Code Review: feat_user_review_test_fix_loop_driver

## Context

**Branch:** `feat_user_review_test_fix_loop_driver`
**Date:** 2026-12-21
**Reviewed:** the whole branch diff against `origin/dev`, 48 files, Tasks 1–18 plus the two architecture-review fixes. The diff covers:
- In the `devscene-flow-host` layer: the new round fix row and its answer, review-limit, open-fix, drive-start and exit wiring (`host/fix_loop.py`, `fix_item_answers.py`, `open_fix.py`, `open_review_gates.py`, `review_gate_fixes.py`, `review_gates_run.py`, `review_gates_exits.py`, `loop_run.py`, `loop_exits.py`, `gates_dispatch.py`, `run_gates.py`, `engine_run.py`), and `records/test_fix_plans.py` → `test_fix_findings_root`.
- The round's Run gates graph, `cli/templates/scripts/flows/user_review_run_gates.graph.json`, and its byte-identical copy under `scripts/flows/`.
- The text in `cli/`, `plugin/`, `schemas/` and `docs/`.
- The suites that ship with all of it.

33 run-artifact files excluded from the reviewed diff.

**Headline.**
- **Tests.** Every new module and behaviour has its accompanying suite: `tests/test_review_gate_fixes.py` for the new module, new cases in `test_fix_loop.py`, `test_fix_item_answers.py`, `test_open_fix.py`, `test_open_review_gates.py`, `test_loop_exits.py`, `test_review_gates_run.py`, `test_review_gates_exits.py` and `test_engine_run.py`, and whole-drive cases in `test_user_review_run_gates_drive.py` and `test_user_review_run_gates_interruptions.py`. Between them, those cases cover every "Done when" bullet of the task prompt. Whether they pass is for the Run gates phase to establish; this review ran no suite.
- **Tree guards.** No new test reads a tree of files as text, so no `treeGuards` entry is owed.
- **Pass 0.** `bash /Users/daniel/Work/devscene/scripts/review-sweep.sh --repo /Users/daniel/Work/devscene-feat_user_review_test_fix_loop_driver` exited `0`, with 0 hits, so 0 findings. Every new exported symbol has a caller outside its defining module:
  - `REVIEWED_FIX_LOOP_NODES`, `review_gate_fix_row`, `names_review_gate_fix`, `pending_nodes`, `open_fix_callbacks` and `start_round_fixes` from `host/review_gates_run.py`;
  - `start_fix_drive` from `host/review_gate_fixes.py`;
  - `unfinished_gate_fix` from `host/engine_run.py`;
  - `test_fix_findings_root` from `host/fix_loop.py`.

  `FixLoopAnswers`, `ROUND_FIX_STOP_NODES` and `TEST_FIX_POINT_REVIEWS_DIRECTORY` are each used in their own module.
- **Parity.** `phases.parity` is `false`, so no parity check applies.
- **Assumptions.** No unit recorded an `**Assumption:** ` line.
- **Pass 2.** The supplied `per_task_findings_root`, `harness-runs/task_plan_point_reviews/feat_user_review_test_fix_loop_driver_task_plan/`, does not exist, so Pass 2 carried nothing over.
- **Planning leads.** Each lead in the planning rounds' incidental findings checked out against the diff: the new host-to-host imports form no cycle, `TEST_FIX_POINT_REVIEWS_DIRECTORY` is the only spelling of the folder name, and both graph copies are covered.

**What is left.** One Should Fix: a second hand-written list of the task run's loop-stop nodes.

**Layers with no finding:**
- `cli`: the graph is valid against the round's needs. Its fix arm routes to `pick`, and every fix-loop node has its function in the function table, an `error` edge resuming at itself, and park edges on `commit` and `fix_push`. The `cli/src/config/model.ts` doc comments match the schema description, and the template READMEs name the graph's new reach. No `{{token}}` was added to a copied script or graph.
- `plugin`: the one changed instruction line in `user_review_fixes_instructions_autonomous.md` is an action its reader takes, with no prose beyond it. Its `<test_fix_findings_dir>` and `<gate_key>` resolve from the core's `## Setup` step 2. The `AUTONOMOUS_FLOW.md` row change keeps the document's form.
- `general`: the schema description and `docs/config.md` row move together, and `docs/flow-graph-walker.md` records the decision as a dated entry that supersedes the earlier one by name, not by an edit. `docs/watcher.md`, `docs/remote-execution.md` and `docs/instruction-files.md` say where the engine session still takes over.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Build the round's fix-loop stop nodes from the task run's LOOP_STOP_NODES _(layer: devscene-flow-host)_

---

## Should Fix

### 1. `ROUND_FIX_STOP_NODES` is a second list of the task run's `LOOP_STOP_NODES`
→ [finding_1.md](feat_user_review_test_fix_loop_driver_code_review/finding_1.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
