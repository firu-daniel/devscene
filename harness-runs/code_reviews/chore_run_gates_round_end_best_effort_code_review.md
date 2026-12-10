# Code Review: chore_run_gates_round_end_best_effort

## Context

**Branch:** `chore_run_gates_round_end_best_effort`
**Date:** 2026-12-10
**Reviewed:** the whole branch diff against `origin/dev`, 12 files. That covers the launcher header and its suite's liveness waits (Task 1, `cli`), the two Phase G sentences (Task 2, `plugin`), the new `GroupSignaller` seam in `host/gate_round.py` and the rewritten round-ending cases with `fake_launcher.start_supervisor` removed (Task 3, `devscene-flow-host`), the flow host's README and the run-gates suites' prose (Task 4, `devscene-flow-host`), and `docs/flow-graph-walker.md`, `docs/sandbox-record.md` and `docs/watcher.md` (Task 5, `general`). 13 run-artifact files excluded from the reviewed diff.

**Tests.** No test now starts a real supervisor, requires a process or group to be gone, or reads the host's process table:
- The STOP, kill-switch and PAUSE cases in `test_gate_round.py` inject a process table and a recording `_Signaller`. They assert `TERM` then the signal-`0` probe to the leader, plus the exact narration.
- New cases cover a refused `TERM`, a group still alive at the deadline, an unreadable table, a non-zero `ps` exit and two leaders. Each asserts `interrupted` and the `ROUND_NOT_ENDED_LINE` text.
- `_run` defaults to a signaller that fails the case if called, so a case cannot signal the host's groups unless it injects one.
- The launcher's `(w)` and `(sb1)` cases wait on the trap's effect (the stub's `exited` marker, the `TMPDIR` removal, the placeholder sweep), no longer on process or group death. `alive()` and `groupAlive()` are gone.
- `ROUND_ENDED_LINE`, `NO_ROUND_TO_END_LINE` and `ROUND_NOT_ENDED_LINE` are unchanged byte for byte.
- The launcher keeps its `--supervise "$target" "$label"` launch line, and `--stop` appears nowhere in it, so `test_the_supervisor_args_mirror_the_launcher` still holds.
- This review ran no suite. Whether the suites pass is for the Run gates phase to establish.

**Pass 0.** `review-sweep.sh` exited `0` with no hits, so no candidate became a finding. The caller check found one new exported symbol, `GroupSignaller`. It has callers outside its defining file (`devscene-flow-host/tests/test_gate_round.py`), and its default `os.killpg` serves the production path.

**Scope.** The story plan's derivation entries A and B were re-run over the whole tree. Every `change` row in the register now reads best effort. The two remaining promises are in the `gate_round.py` docstring, which no entry reaches (Finding 1). Two lesser leftovers are test function names (Finding 2).

**Lessons ledger.** The `harness-runs/lessons.md` → `## Unattended control loops` line taught by `feat_run_gates_round_driver` still says a halt "ends the detached work". The story plan records the reword as the owner's manual step, and no task may write the ledger. So it is outstanding, but it is not a finding against this diff.

**Per-unit review.** `per_task_findings_root` (`harness-runs/task_plan_point_reviews/chore_run_gates_round_end_best_effort_task_plan/`) does not exist, so Pass 2 had nothing to carry over.

**Other inputs.** The task plans record no `**Assumption:**` lines. No planning round has an `## Incidental findings (not gating)` section. `phases.parity` is `false`.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries below top to bottom, and the committing role flips each one to `[x]` as that fix lands. Each entry resolves to `harness-runs/code_reviews/chore_run_gates_round_end_best_effort_code_review/finding_<K>.md`.

1. [ ] **Finding 1** — Make `gate_round.py`'s module docstring say best effort in its opening line and in its reason clause _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Rename the three run-gates tests that still say the halt ends the round _(layer: devscene-flow-host)_

---

## Must Fix

_None._

---

## Should Fix

### 1. `gate_round.py`'s module docstring still promises the round ends, in its opening line and in the best-effort bullet itself
→ [finding_1.md](chore_run_gates_round_end_best_effort_code_review/finding_1.md)

---

## Nice to Have

### 2. Three run-gates test names still say the halt "ends the round", while each asserts that no round was in flight to end
→ [finding_2.md](chore_run_gates_round_end_best_effort_code_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.
