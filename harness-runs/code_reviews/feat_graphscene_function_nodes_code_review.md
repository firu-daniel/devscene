# Code Review: feat_graphscene_function_nodes

## Context

**Branch:** `feat_graphscene_function_nodes`
**Date:** 2026-12-01
**Reviewed:** the whole branch diff against `origin/dev`, 111 files. 27 run-artifact files were left out of the reviewed diff. The review was done in seven segments:

- **GraphScene model:** `FunctionNode`, `FunctionDeclaration`, `Call`, `FunctionHost`, `CallRun`, `CallSink`, `BeforeCall` and `atomic_with_predecessor`.
- **GraphScene adapters:** the format-6 schema branch, the builder and the version-3 walk-state codec.
- **GraphScene engine:** the reference, vocabulary and static checks, the transitions and `Walker.next` at a `Call`, `clear_set`'s PAUSE exemption and dispatch-only cap, `execute_set`'s call path, and `run_loop`'s function binding check.
- **GraphScene public surface and README.**
- **The shipped format-6 planning graph** and its self-adopted copy.
- **The flow host:** `PlanningFunctions`, the driver's `_CallPassages`, the capped-round commit in `act_on_exit`, the saved-call entry, step mode's `pass_calls` with the `carried` printed-reads record and rendering, and check 11 `function-bound`.
- **The catch-all documents:** `docs/`, `ROADMAP.md`, `schemas/README.md`, `package.json` and `scripts/run-gates.sh`.

**The sweep.**
- Half (a): `review-sweep.sh` exited `0` with 0 hits, so no finding came from it.
- Half (b), the new-exported-symbol caller check over every layer path: every new public GraphScene name has a caller in `devscene-flow-host`, and every new flow-host entry point has a caller outside its defining file. No dead feature was found.

**Tests.** The required accompanying tests are present:
- every new GraphScene fixture is wired into `validate:graphscene-schema` / `validate:graphscene-schema:negative`, `_FIXTURE_NAMES`, `_SCHEMA_NEGATIVES` / `_VOCABULARY_NEGATIVES` and `_NEGATIVES`;
- every new public name has its `_EXPECTED` and `_DEFINED_IN` entries;
- the `call` action has its walk-state round-trip states;
- `host/calls.py` and `host/planning_functions.py` each have their own suite with the required header.

No tree-reading test was added. This review ran no suite, so whether the tests pass is for the Run gates phase to establish.

**Other checks.**
- **Pass 2 did nothing.** The per-task findings root `harness-runs/task_plan_point_reviews/feat_graphscene_function_nodes_task_plan/` does not exist.
- **Parity:** `phases.parity` is `false`, so no parity check ran.
- **The one incidental lead from planning,** `current_step` staying lock-free and write-free, holds. The command's `current` writes only through `record_outcome` when the saved step is a `Call`.
- **Out of scope:** `.claude/context/graphscene.md` and `.claude/context/conventions.md` still state format 5 and walk-state version 2. The story index's scope register records this as corpus staleness, so it belongs to a supervised `/devscene:analyze` re-run. It is not a finding here.

**Result:** what remains is two stale docstrings and one constant whose defining module no longer reads it. One decision is returned to the maintainer as a question rather than filed as a finding.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Drop the retired harness-hooks example from `run_loop.py`'s docstring _(layer: graphscene)_
2. [ ] **Finding 1** — Point `PlanningExecutor`'s docstring at `planning_functions.commit_round` as the clear's owner _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — Move `UI_TEST_SLOT` into `run_exits.py`, its only reader _(layer: devscene-flow-host)_

---

## Must Fix

_None._

---

## Should Fix

### 1. `PlanningExecutor`'s docstring still names `host/planning_run.py` as the module that clears a closed round's kept findings
→ [finding_1.md](feat_graphscene_function_nodes_code_review/finding_1.md)

### 2. `run_loop.py` still offers "the harness's round and ledger hooks" as its example, but the harness no longer has any hooks
→ [finding_2.md](feat_graphscene_function_nodes_code_review/finding_2.md)

---

## Nice to Have

### 3. `UI_TEST_SLOT` is still defined in `planning_functions.py`, which no longer reads it; its only reader is `run_exits.py`
→ [finding_3.md](feat_graphscene_function_nodes_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section has no call-outs.
