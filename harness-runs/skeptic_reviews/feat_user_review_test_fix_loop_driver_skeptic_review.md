# Skeptic Review: feat_user_review_test_fix_loop_driver

## Context

**Branch:** `feat_user_review_test_fix_loop_driver`
**Date:** 2026-12-21
**Reviewed:** the whole branch diff against `origin/dev`, 48 files, Tasks 1–18 plus the three committed review fixes. 36 run-artifact files excluded from the reviewed diff.

The diff covers:
- In the `devscene-flow-host` layer:
  - the round's reviewed fix loop in `host/review_gates_run.py` and `host/fix_loop.py`;
  - its answers, open-fix record, drive start and unfinished-fix test (`fix_item_answers.py`, `open_fix.py`, `review_gate_fixes.py`, `loop_run.py` → `start_fix_drive`, `open_review_gates.py` → `unfinished_gate_fix`, `engine_run.py`);
  - its exits (`review_gates_exits.py`, `loop_exits.py`) and `records/test_fix_plans.py` → `test_fix_findings_root`.
- Both copies of `user_review_run_gates.graph.json`.
- The plugin, CLI, schema and `docs/` text.

**De-duplicated against:**
- `harness-runs/code_reviews/feat_user_review_test_fix_loop_driver_code_review.md`: Finding 1, `ROUND_FIX_STOP_NODES`, fixed.
- `harness-runs/architecture_branch_reviews/feat_user_review_test_fix_loop_driver_arch_review.md`: Findings 1 and 2, the copied drive-start restore and the open-fix callbacks, both fixed.
- `harness-runs/lessons.md`.
- The planning rounds' incidental-findings leads: both architecture-review rounds' leads checked out against the code.

`phases.parity` is `false`, so no parity review exists and check 2's parity leg does not apply. No unit recorded an `**Assumption:** ` line.

**Checked and found sound:**
- **Wiring.** Every new entry point has its caller: `start_round_fixes`, `unfinished_gate_fix`, `open_fix_callbacks`, `names_review_gate_fix`, `ROUND_FIX_STOP_NODES` and `pending_nodes`.
- **Path assembly.** `review_gate_fix_row`'s paths compose to `<stateDir>/test_fix_point_reviews/<branch>_review_<n>_round_<j>/item_<N>/`, which matches the `<test_fix_findings_root>` rows of both plugin cores.
- **Exits.** Every escalating stop node of the graph routes to the loop's park, `fix_push`'s `branch_gone` to `act_on_exit`.
- **Drive start.** The drive-start choices match `loop_run`'s precedent for answered parks at `limit` and `advance`, at `commit`, at a dispatch node and at an unfinished fix.
- **Answers.** A park's round line does not hide its escalation line from `escalation_unit`, which scans every line.
- **Plugin text.** I checked the branch's two `plugin`-layer edits against `.claude/context/plugin.md`. Both are sound:
  - `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Per-run statistics / Done summary` adds `<test_fix_findings_dir>` and `<gate_key>`. Both resolve from `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2's table (the `<gate_key>` row `review_<n>` and the `<test_fix_findings_dir>` row), so the fork introduces no unresolved placeholder.
  - `plugin/docs/AUTONOMOUS_FLOW.md` → the **Unattended hands-on-review entry point** row now says the driver implements, reviews layer by layer and commits each test fix, and that the engine session starts at `RG` only when the gate launcher answered `in-session`. That matches `user_review_run_gates.graph.json`'s `description`: *"On G.0's fix arm the walk runs the reviewed unit loop over the plan's first open finding … The walk ends at gates_end only on a launcher answer of in-session"*.

**Headline.** One net-new Must Fix. A GitHub job's state bundle does not carry a round's uncommitted test-fix review files. As a result, a test fix that parks, stops, is killed or is halted by an overload in a job starts its layer review count again in the next job. The task prompt forbids exactly that, *"local or in a GitHub job"*. I confirmed the defect by reading `cli/templates/scripts/lib/harness-run-lib.sh` and did not probe the bundle functions. I did probe the fix's predicate and loop bodies, for branch names with and without a `/` (`harness-runs/scratch/round_dir_probe_2.py`).

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Carry a round's test-fix review folders in the GitHub job state bundle _(layer: cli, general)_

## Must Fix

### 1. A GitHub job does not carry a round's uncommitted test-fix review files, so the next job's review count starts again
→ [finding_1.md](feat_user_review_test_fix_loop_driver_skeptic_review/finding_1.md)

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, and no divergence was marked intentional.
