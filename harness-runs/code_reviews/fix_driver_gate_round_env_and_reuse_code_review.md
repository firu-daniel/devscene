# Code Review: fix_driver_gate_round_env_and_reuse

## Context

**Branch:** `fix_driver_gate_round_env_and_reuse`
**Date:** 2026-12-12
**Reviewed:** the whole branch diff against `origin/dev`, 19 files: the verdict reuse and the kept log in the template `run-test-suite.sh` with its two suites (Tasks 1 and 2), the plugin's statements of the reuse (Task 3), the environment the driver starts the gate launcher with (Task 4), and the developer docs (Task 5). 13 run-artifact files excluded from the reviewed diff.

Each of the prompt's four **Done when** items has a test in the diff. This review ran no suite. Task 1 records that most of its new cases in `cli/test/run-test-suite.test.mjs` had no result read, so the Run gates phase is their first full check. A probe of the template script in a throwaway repository confirmed the reuse after a state-directory commit, a fresh run after a staged, a committed and a mode-only change outside it, and the kept files under `replaced/`. The bubblewrap arm was read, not executed. The mechanical sweep ran with no hits, and the diff adds no exported symbol without a caller. `phases.parity` is `false`, so no parity check applies. No per-unit review files exist for this branch, so there was nothing to carry over.

The script, the environment fix and the docs hold up. The two Must Fix findings share one cause: a verdict now survives more commits, and only the round-cap escalation tells the user how to get a fresh run.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries top to bottom, and only the committing role flips one to `[x]`. `[ ]` markers anywhere else are informational only. Each entry resolves to `harness-runs/code_reviews/fix_driver_gate_round_env_and_reuse_code_review/finding_<K>.md`.

1. [x] **Finding 3** — Name the device-link residual in the reuse header _(layer: cli)_
2. [x] **Finding 2** — Tell the supervised flows' user how to get a fresh run after an outside fix _(layer: plugin)_
3. [x] **Finding 1** — Say in G.2's `questions` park when an answer alone runs no gate _(layer: plugin, devscene-flow-host)_

---

## Must Fix

### 1. An answered `questions` park from G.2 collects the old `fail` again, and nothing tells the user how to get a fresh run
→ [finding_1.md](fix_driver_gate_round_env_and_reuse_code_review/finding_1.md)

### 2. The supervised flows tell the user to re-run the phase after a `fail`, but the re-run collects the old `fail` when the cause was outside the branch
→ [finding_2.md](fix_driver_gate_round_env_and_reuse_code_review/finding_2.md)

---

## Should Fix

### 3. The reuse header does not say that an untracked link to a device passes as a sandbox placeholder
→ [finding_3.md](fix_driver_gate_round_env_and_reuse_code_review/finding_3.md)

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.
