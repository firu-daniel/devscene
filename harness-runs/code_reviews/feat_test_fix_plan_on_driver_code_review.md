# Code Review: feat_test_fix_plan_on_driver

## Context

**Branch:** `feat_test_fix_plan_on_driver`
**Date:** 2026-12-11
**Reviewed:** the whole branch diff, based on `origin/dev`, because a run copy carries no local `dev`. It covers:
- the grown `task_run_gates` graph (Task 1);
- the `ExecutionConfig.scriptDrivenPlanning` doc comment, the schema and `docs/config.md` §5 (Tasks 2 and 16);
- the core's Phase G driver paragraph and `AUTONOMOUS_FLOW.md` (Task 3);
- in `devscene-flow-host`, the test-fix path and log records, `MAX_GATE_ROUNDS` and `gate_answer_pairs`, `FixPlanPromptBuilder` with its `gate_templates/`, `FixPlanExecutor`, `gate_park`, the grown `RunGatesFunctions`, `run_gates_row` and the engine's hand-over of session fields (Tasks 4–9, 12 and 13);
- the agreement, literal-hold and drive suites (Tasks 10, 11 and 14);
- the flow-host README (Task 15);
- `docs/flow-graph-walker.md` and `docs/watcher.md` (Task 17).

28 run-artifact files were excluded from the reviewed diff.

Every new module under `devscene-flow-host/src/devscene_flow_host/` ships with its own test file opening on its rule: `tests/test_fix_plan_executor.py`, `tests/test_fix_plan_prompts.py` and `tests/test_gate_parks.py`. Every edited module's suite is extended. Whether the suites pass is for the Run gates phase to establish; this review ran none.

The `gate_templates/` writer, revision and gate prompts were read against `### G.2 Write and review the test fix plan` and match it byte for byte. The graph's routes match G.2 and G.3, with one exception: the prompt builder's cache crosses a `rerun` (Finding 1).

**Pass 0:**
- The grep sweep (`review-sweep.sh`) exited `0` with no hits, so it produced no findings.
- The caller check found a call site outside the defining file for every new public symbol: `gate_answer_pairs`, `earlier_gate_logs`, `gate_log_path`, `test_fix_findings_dir`, `test_fix_review_folder`, `clear_untracked`, `launch_reason`, `gate_park`, `is_gate_park_raiser`, `FixPlanPromptBuilder`, `FixPlanExecutor` and `RunGatesFunctions.consumed_answers`.

**Parity:** `phases.parity` is `false`, so no parity check ran.

**Pass 2:** the `per_task_findings_root` the caller passed, `harness-runs/task_plan_point_reviews/feat_test_fix_plan_on_driver_task_plan/`, does not exist, so Pass 2 was a no-op.

**Leads checked:**
- No task plan records an `**Assumption:**` line.
- The two planning-round incidental leads are about the plan's revision-note process, not the diff, so neither became a finding.

**Probes:** both Must Fix findings were confirmed by a probe through `scripts/python-service.sh … probe`. Each finding file says what was executed and what was established by reading only.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 3** — Name all four of the driver's hand-offs at `G` in `AUTONOMOUS_FLOW.md`'s Run gates row _(layer: plugin)_
2. [ ] **Finding 1** — Key `FixPlanPromptBuilder`'s prompt cache on the round, so a later round never gets an earlier round's prompt _(layer: devscene-flow-host)_
3. [ ] **Finding 2** — Keep the test fix plan index out of the Run gates row's function-failure parks _(layer: devscene-flow-host)_

---

## Must Fix

### 1. `FixPlanPromptBuilder` returns an earlier round's cached prompt to a later round's equal dispatch
→ [finding_1.md](feat_test_fix_plan_on_driver_code_review/finding_1.md)

### 2. The Run gates row's function-failure parks quote the test fix plan index, so answer mode binds their pairs to it
→ [finding_2.md](feat_test_fix_plan_on_driver_code_review/finding_2.md)

---

## Should Fix

### 3. `AUTONOMOUS_FLOW.md`'s Run gates row lists two of the driver's four hand-offs at `G`
→ [finding_3.md](feat_test_fix_plan_on_driver_code_review/finding_3.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.
