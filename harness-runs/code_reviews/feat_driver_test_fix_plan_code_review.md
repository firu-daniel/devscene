# Code Review: feat_driver_test_fix_plan

## Context

**Branch:** `feat_driver_test_fix_plan`
**Date:** 2026-12-11
**Reviewed:** the whole branch diff against `origin/dev`: 36 files, 2969 insertions, 235 deletions. Segments:
- **plugin:** the core's G.2 split into `### G.2`, `### G.2.1` and `### G.2.2`; the `fixable: 0` park's routes; the Phase G driver paragraph; the `architecture-reviewer` and `AUTONOMOUS_FLOW.md` repoints (Task 1).
- **cli:** the extended `task_run_gates.graph.json` and the `run-gates-park-answer` source guard (Tasks 2 and 13).
- **devscene-flow-host:**
  - the round, path and pair readers (Task 3);
  - `host/gates_dispatch.py` and `host/gates_parks.py` with `host/gates_templates/` (Tasks 4 and 5);
  - `RunGatesFunctions`' `answer` arm, round cap and `commit_test_fix_plan` (Task 6);
  - `run_gates_row`'s dispatches, parks and pairs (Task 7);
  - `run_engine`'s agent fields and held pairs (Task 8);
  - the core-agreement checks (Task 9) and the end-to-end drives (Task 10).
- **general:** the `docs/flow-graph-walker.md` record (Task 11) and `docs/watcher.md` (Task 12).

27 run-artifact files excluded from the reviewed diff.

**Tests.** Every new host module ships its own suite:
- `tests/test_gates_dispatch.py` and `tests/test_gates_parks.py` cover the two new modules.
- The changed modules' suites carry the new cases: `test_gate_rounds.py`, `test_review_park.py`, `test_run_gates.py`, `test_run_gates_run.py`, `test_run_gates_drive.py` and `test_engine_run.py`.
- Every falsified case the round-0 and round-1 task-plan reviews named was rewritten. The `answer` arm, the `not_fixable` park and the cap hand-off each have their own drive.
- `tests/core_agreement.py` and `tests/test_run_gates_agreement.py` hold the graph's heartbeats, `promptSource` blocks, the cap of 5, `MAX_GATE_ROUNDS`, the Setup paths and the two route bullets to the core.
- No new test reads a tree of files, so no `treeGuards` entry is owed.

Whether the suites pass is for the Run gates phase to establish; this review ran no suite.

**Pass 0.**
- The main checkout's `scripts/review-sweep.sh --repo <repo_root>` exited `0`: no hits, so none became findings.
- The new-exported-symbol caller check found every new public function and class wired outside its defining file: `GatesPromptBuilder`, `GatesExecutor` and `GatesMemory` from `run_gates_run.py`; `gates_park` from `run_gates_run.py`; `pairs_naming_index` from `gate_rounds.py`; `gate_log_path`, `test_fix_findings_dir` and `test_fix_review_folder` from `gates_dispatch.py`; `MAX_GATE_ROUNDS` from `run_gates.py`.
- `gates_templates/` ships: `cli/src/flowHost/layout.ts` → `isShippedPythonFile` stages every file under `src/`.

**Other checks.**
- **Pass 2.** `per_task_findings_root` (`harness-runs/task_plan_point_reviews/feat_driver_test_fix_plan_task_plan/`) does not exist, so there was nothing to reconcile.
- **Recorded assumptions.** No `**Assumption:** ` line is recorded in any per-task file.
- **Parity.** `phases.parity` is `false`, so no parity cross-check ran.
- **Graph routes.** Every route was walked against the core: fresh `fail`; `fixable: 0` with and without the clause; answer-mode questions; the arch cap; landed-wrong and nothing-to-commit re-runs; the round-cap seam. Each matches G.0–G.3.
- **Docs record.** Every evidence file `docs/flow-graph-walker.md` cites is tracked, with the `Park answer consumed:` lines, the `## Superseded` section and the `[x]` entries it claims.
- **Planning-round leads.** Two of the three leads were confirmed and became Findings 1 and 2. Of round 1's three Should Fix leads, the falsified-tests lead is resolved; the README lead became Finding 3, widened to **Check 14.**; and the Scope register's citers lead is a planning artifact, not a branch defect.

What remains is three Should Fix items, all in the flow-host layer.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker:** the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. `[ ]` markers anywhere else, such as sub-step bullets inside per-finding files, are informational only, and the commit step never touches them.

Each entry resolves to a self-contained `harness-runs/code_reviews/feat_driver_test_fix_plan_code_review/finding_<K>.md` file through its `**Finding K**` reference. Entries run from the smallest, safest change to the widest.

1. [x] **Finding 3** — Bring `devscene-flow-host/README.md`'s `host` row, `host` bullet and Check 14 up to the new Run gates modules _(layer: devscene-flow-host)_
2. [x] **Finding 1** — Render the configured `stateDir` in the `fixable: 0` park's STOP sentence _(layer: devscene-flow-host)_
3. [x] **Finding 2** — Hold the park's two copied core sentences to the core in check 8 _(layer: devscene-flow-host)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The `fixable: 0` park tells the person to stop the run through a literal `<state_dir>/STOP`
→ [finding_1.md](feat_driver_test_fix_plan_code_review/finding_1.md)

### 2. The two sentences the `fixable: 0` park copies from the core are not held to it by any check
→ [finding_2.md](feat_driver_test_fix_plan_code_review/finding_2.md)

### 3. `devscene-flow-host/README.md` still describes the Run gates host as it stood before this branch
→ [finding_3.md](feat_driver_test_fix_plan_code_review/finding_3.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

This section is empty: `phases.parity` is `false`, so there is no reference implementation to diverge from.
