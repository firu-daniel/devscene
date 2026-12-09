# Skeptic Review: feat_run_gates_round_driver

## Context

**Branch:** `feat_run_gates_round_driver`
**Date:** 2026-12-09

**What was reviewed.** The whole-branch diff against `origin/dev`: 51 files, +3965 / −158. 32 run-artifact files excluded from the reviewed diff. The segments were:

- the launcher's `--stop` form and its supervisor `TERM` trap;
- the `task_run_gates` graph;
- the lane reader `records/gate_lane.py`, checked against `run-test-suite.sh` → `wait_for_verdict`, `run_alive` and `emit_verdict`;
- G.0's port in `host/gate_rounds.py`, `records/test_fix_plans.py` and `clarifications.pairs_naming`, checked against `### G.0 Resolve the round` and the fork's `<park_answer_lookup>` row;
- the round runner `host/gate_round.py`;
- the function table `host/run_gates.py`;
- the row runner `host/run_gates_run.py`;
- the engine wiring in `host/engine_run.py` / `host/phases.py`, covering `_run_gates_resolved` and `_unowned_open_entry` against the ledger template's order;
- the exempt boundary rule in `host/time_budget.py`, against `FileRunSignals.pause_requested`;
- the watcher mirror;
- the core and fork paragraphs.

**De-duplicated against** `harness-runs/code_reviews/feat_run_gates_round_driver_code_review.md` and its one finding, `RunGatesRequest.scratch`. No parity review exists for this branch, since `phases.parity` is `false`, and no end-of-branch architecture review exists for it.

**Planning leads.** The `function_origin` bare-word lead (`task_plan_reviews/…/review_2.md`) was already closed by the code review. No `**Assumption:**` line exists under `task_plans/feat_run_gates_round_driver/`. Check 2's parity leg is inert. Its runtime-address leg found no host or region assembly on this branch.

**Leads checked and closed:**

- **Every new function, reader and runner is reached.** `RUN_GATES_PHASE` is in `PHASE_TABLES`, `_run_gates_row` is in `_ROW_RUNNERS`, and `RUN_GATES_EXEMPT` reaches `EverySet`.
- **The watchdog sees the long wait.** The driver narrates `pending` every 60 s into the run's own `--log`, which is the `log_path` that `check_stalled_runs` reads.
- **The kill switch cannot spin the walk.** `_Signals` reads the kill switch as STOP, so an `interrupted` round halts at `resolve` instead of relaunching.
- **The round cap holds.** G.0 never yields a round past `MAX_GATE_ROUNDS`, and the driver hands off on every `fail`.
- **A budget pause between `gates` and `flip` in a hosted job cannot strand the walk at `flip`.** The lane and the saved walk are both git-ignored (`.gitignore` → `harness-runs/test_run_logs/*`; `host/store.py` → `STATE_DIRECTORY`), so a fresh job starts the walk from `resolve`.

**Headline.** One net-new finding, a Should Fix. The new `--stop` form's header records the residual *"a session that issues the main checkout's `--stop` stops only its own branch's round"*, and `docs/watcher.md` says only the run driver issues it. Both are false: the excluded entry `bash <path>:*` admits the form from any session, and its target check accepts any registered run copy. Whether to close that exposure is a design decision. It is returned as a question, not filed as a fix.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Correct the `--stop` residual and the "only the run driver issues it" statements _(layer: cli, general)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The `--stop` residual says a session can stop only its own branch's round, but the form accepts any registered run copy
→ [finding_1.md](feat_run_gates_round_driver_skeptic_review/finding_1.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so no divergence from a reference implementation was graded. The branch marks no other divergence as intentional.
