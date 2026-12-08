# Code Review: chore_gate_6a_report_only

## Context

**Branch:** `chore_gate_6a_report_only`
**Date:** 2026-12-08
**Reviewed:** the whole branch diff against `origin/dev`. The diff has three parts:

- Task 1 (`general`): `scripts/run-gates.sh` gains the new `gate_report` helper, the `6a)` arm now calls it, and `reported_list` feeds the closing `run-gates:` line on both the exit-0 and exit-1 paths. `scripts/lib/gate-round-lib.sh` gains the `REPORT` form of `gr_gate_line`, and its records paragraph now states that `REPORT` is a line status only. The `scripts/check-machine-paths.sh` header wording changes.
- Task 2 (`cli`): `cli/test/run-gates-report-gate.test.mjs` is new; `cli/test/gate-round-lib.test.mjs` gains the `REPORT` line case; the `cli/test/no-container-home-paths.test.mjs` header changes.
- Task 3 (`general`): `docs/development.md` §5 restates gate 6a's contract.

9 run-artifact files excluded from the reviewed diff.

**Tests.** Every behaviour this branch adds has an accompanying test:

- the byte-exact `REPORT` line form;
- `gate_report`'s three outcomes, run under `set -u` through the suite's bash driver: printed output records `ok` and is pushed onto neither array, silent output passes, and a repeated unit is listed once;
- a source assertion that the `6a)` arm calls `gate_report` and that no `gate_silent "6a` call remains.

The new suite's header says it deliberately does not cover the closing-line assembly. This review ran no suite; the Run gates phase establishes whether the tests pass.

**Story risks.**

- *A new status word reaching `<label>.gates.tsv`*: this does not happen. `gate_report` always sets `unit_status=ok`, `REPORT` never reaches `gr_record`, and both strict readers (`gr_*`'s previous-round reader and `run-analytics.jq`) see only `ok`.
- *Bash 3.2 and an empty array under `set -u`*: this is avoided, because the report list is a scalar.

**Gate-log consumers.** No plugin asset or shipped script parses `run-gates.sh`'s per-gate lines by status word. `test-fix-plan-writer` reads the log only after a failed round and lists failures, and a `REPORT` line states on its own face that it never fails the round.

**Pass 0 sweep.** `review-sweep.sh` exited `0` with 0 hits, so 0 findings came from it. The new-exported-symbol caller check found no new export under any layer path. The one new shell function, `gate_report`, has its caller in the `6a)` arm.

**Two-pass mode.** The supplied `per_task_findings_root` (`harness-runs/task_plan_point_reviews/chore_gate_6a_report_only_task_plan/`) does not exist, so Pass 2 had nothing to reconcile.

**Other inputs.** The planning rounds carry no `## Incidental findings (not gating)` section. The task plans record no `**Assumption:**` line.

**Parity.** `phases.parity` is `false`, so no parity cross-check applies.

**Result.** One finding, a Should Fix: a third copy of the "6a is red" rationale, which the branch rewrote in the other two places it appears but missed in the 6e script's own header.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Restate the 6a clause of `check-eval-artifacts.sh`'s `WHY 6a DOES NOT COVER IT.` header as report-only _(layer: general)_

---

## Must Fix

_None._

---

## Should Fix

### 1. `check-eval-artifacts.sh`'s header still says 6a is red and its hits invisible, a rationale this branch rewrote everywhere else
→ [finding_1.md](chore_gate_6a_report_only_code_review/finding_1.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from, and this section is empty.
