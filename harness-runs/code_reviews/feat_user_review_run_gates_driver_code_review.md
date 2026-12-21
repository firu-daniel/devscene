# Code Review: feat_user_review_run_gates_driver

## Context

**Branch:** `feat_user_review_run_gates_driver`
**Date:** 2026-12-21
**Reviewed:** the whole branch diff against `origin/dev`, 70 files across the `devscene-flow-host`, `cli`, `plugin` and `general` layers (Tasks 1–18 and architecture-review finding 1). In `devscene-flow-host`: the new modules `records/round_parks.py`, `host/open_review_gates.py`, `host/review_gates_run.py` and `host/review_gates_exits.py`; the gate-key and entry parameters added to `RunGatesFunctions`, `GatesPromptBuilder`, `GatesExecutor` and `gates_park`; the `REVIEW_RUN_GATES_PHASE` row with its `_ROW_RUNNERS` runner and `_resolved` check; `reopen_uncommitted_tick` and `unfinished_gate_paths` in the drive start; and the suite. In `cli`: the `user_review_run_gates.graph.json` template and its `OUTER_LOOP_SCRIPTS` row, the watcher's hand-off prompt, plugin-file check and narration, and the README and state-dir text. In `plugin`: the hand-off prose. In `general`: the docs, the schema description, `validate:graphscene-schema`, and the self-adopted copies under `scripts/`. 32 run-artifact files excluded from the reviewed diff.

**Headline.** The row does what the task prompt's `## Done when` asks, as far as this review can check by reading:
- **Pass.** It ticks `RG` and hands off after `RG`.
- **Fail.** It writes, checks and commits the round's test fix plan, then hands off at `RG` on the `fix` arm.
- **`in-session`.** It hands off at `RG`.
- **Parks.** A plan with nothing fixable and a fail at the round cap park through the task run's own park texts. The not-fixable park now names `RG`.
- **Isolation.** Each park carries `Run gates: user-review round <N>` and is read back by round, so another round's park, an engine session's and the task run's never hold the row.
- **Interrupted drives.** An `RG` tick on disk alone is reopened, and the round's plan paths are left out of the tree check while `RG` is open in `HEAD`.
- **Task run.** Its Run gates keep their defaults.

Every module, engine row and flow graph brings what `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires: docstrings with *"The rule:"*, `PHASE_TABLES`, `_ROW_RUNNERS` and `_resolved` entries, `CORE_FOR_FLOW` and `_FUNCTION_TABLES` rows, and the graph's load in `test_core_agreement.py`. Every new test file opens with its rule.

**Tests.** This review ran no suite. Whether the tests pass is the Run gates phase's to establish.

**Pass 0 sweep.** `review-sweep.sh` exited `1` with one hit: `devscene-flow-host/tests/test_review_gates_exits.py:127: Machine path`. That is the fictional `home="/home/someone"`, the same value `test_ui_test_plan_exits.py` already uses, so 0 findings came from the sweep. The new-export caller check found one public name with no caller outside its defining file (Finding 3).

**Leads from planning.** The planning rounds left one incidental lead, about `test_user_review_setup_drive.py`'s `RG` ledger. It was checked: that suite's drives stop at an open `R1`, before the new row. `phases.parity` is `false`, so no parity cross-check applies.

**Pass 2.** The per-unit findings root, `harness-runs/task_plan_point_reviews/feat_user_review_run_gates_driver_task_plan/`, does not exist on disk, so Pass 2 had nothing to reconcile.

**Clean layer.** In `plugin`, the hand-off text in `branch-start-user-review-fix-autonomous.md`, `autonomous_pause_and_ledger.md` and the two autonomous forks is clean:
- every addition is a direct instruction its agent acts on;
- citations are `${CLAUDE_PLUGIN_ROOT}`-rooted;
- the `Raised by: user_review_run_gates` origin was added to every fork that lists the driver's origins.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Make `launch_failure` private again and drop it from the module rule _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Say `flip` ticks `RG` in the round's Run gates graph description _(layer: cli, general)_
3. [ ] **Finding 1** — Stop the round's hand-off prompt claiming its Run gates ran _(layer: cli, general)_

## Should Fix

### 1. The engine session's hand-off prompt says the round's Run gates are done, also when the launcher answered `in-session` and no gate ran
→ [finding_1.md](feat_user_review_run_gates_driver_code_review/finding_1.md)

### 2. The round's Run gates graph says `flip` ticks `G`, but for a round it ticks `RG`
→ [finding_2.md](feat_user_review_run_gates_driver_code_review/finding_2.md)

### 3. `launch_failure` was made public, but nothing outside `run_gates_run.py` calls it
→ [finding_3.md](feat_user_review_run_gates_driver_code_review/finding_3.md)

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
