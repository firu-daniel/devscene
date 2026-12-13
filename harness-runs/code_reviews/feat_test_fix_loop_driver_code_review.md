# Code Review: feat_test_fix_loop_driver

## Context

**Branch:** `feat_test_fix_loop_driver`
**Date:** 2026-12-13
**Reviewed:** the whole branch diff against `origin/dev`: the Run gates graph's fix loop and round-cap stop, the flow host's `host/` modules and their suites, the flow host README, the Phase G prose under `plugin/`, the schema and its model comment, and the pages under `docs/`. 27 run-artifact files excluded from the reviewed diff. No Must Fix. The driver fixes a committed plan's open findings one commit at a time, runs the next round's gates, resumes at the first open finding after a STOP or PAUSE, and raises the round-cap park itself; the launcher's `in-session` answer is the one hand-off left at `G`. Each *Done when* item has a driven case in `devscene-flow-host/tests/test_run_gates_drive.py`, or, for the other phases' `already_passing` park, a check on the shipped graphs in `devscene-flow-host/tests/test_run_gates_agreement.py`. That drive suite was run here and passed, 25 of 25; no other suite was run, which is the Run gates phase's job. Two Should Fix findings remain: one index shape faults the drive where it should park, and one park route has no driven test. The Pass 0 sweep exited 0 with no hits, so none became findings. Its document was read from `origin/dev`, because this checkout has no local `dev` branch. Every new export in the flow host has a caller outside its own module, or is a constant its own module uses. The one recorded implementer assumption (Task 4, an unreadable round is an agent failure) matches the code. Parity is off. The per-unit findings root does not exist, so there was nothing to reconcile.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** Only the committing role flips a marker. Each entry resolves to `feat_test_fix_loop_driver_code_review/finding_<K>.md`.

1. [x] **Finding 2** — Drive the fix loop's `no_work` park and the delivery of its answer in a test _(layer: devscene-flow-host)_
2. [x] **Finding 1** — Park, not fault, on a test fix plan index with no readiness heading _(layer: devscene-flow-host)_

## Must Fix

None.

## Should Fix

### 1. A test fix plan index with no readiness heading faults the drive instead of parking

→ [finding_1.md](feat_test_fix_loop_driver_code_review/finding_1.md)

### 2. No test drives the fix loop's `no_work` park or the delivery of its answer

→ [finding_2.md](feat_test_fix_loop_driver_code_review/finding_2.md)

## Nice to Have

None.

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
