# Code Review: feat_clarification_digest_driver

## Context

**Branch:** `feat_clarification_digest_driver`
**Date:** 2026-12-14
**Reviewed:** the whole branch diff against `origin/dev`: 55 changed files in the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 25 run-artifact files excluded from the reviewed diff.

The driver writes, commits and ticks the digest as the task prompt asks, with one exception: a machine path outside the checkouts and the home directory survives in common Markdown shapes (Finding 1). The same scrub also damages quoted commands that use `/dev/null` (Finding 2).

**Tests run, all passing:** in `devscene-flow-host`, `test_clarification_digest.py` (30), `test_clarification_digest_step.py` (28), `test_clarification_digest_run.py` (7), `test_clarification_digest_drive.py` (8), `test_core_agreement.py` (109) and `test_engine_run.py` (59), with that package's lint and typecheck; in `cli`, `watcher-planning-driver.test.mjs` (48). The other changed suites and the full gate run were not run here.

**Probe:** 20,000 generated sets of three questions, their text built from markers, block headings and code fences, gave no hidden block, no skipped block and no change on a second write.

**Pass 0 sweep:** one hit, no finding. `machine_paths.py` names `/home/feed`, a fictional route in a docstring. Every new exported symbol has a caller outside its own file, or is a constant its own module or the tests use.

**Parity:** `phases.parity` is `false`, so no parity check ran. There were no per-unit review files to reconcile.

Layers with no finding:

- `cli`: the graph's `OUTER_LOOP_SCRIPTS` row and its `WALKER_FILES` test entry, the watcher's mirrored entry list and its test, the model's description matching the schema's, and the state-directory README came back clean.
- `plugin`: citations, the single owner of the skip rule, placeholder use, the unchanged wire literals, and the absence of text saying the driver hands off at `Dc` came back clean.
- `general`: the schema-validation listing, the `docs/config.md`, `docs/development.md` and `docs/watcher.md` statements, and the dated record in `docs/flow-graph-walker.md` came back clean.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Scrub a machine path after Markdown emphasis, `@`, a curly quote or a flag _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Leave `/dev/null` and the other standard device files in quoted text _(layer: devscene-flow-host)_

---

## Must Fix

### 1. The digest keeps a machine path that follows Markdown emphasis, `@`, a curly quote or a compiler flag
→ [finding_1.md](feat_clarification_digest_driver_code_review/finding_1.md)

---

## Should Fix

### 2. `/dev/null` in a quoted command is rewritten as a machine path
→ [finding_2.md](feat_clarification_digest_driver_code_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.
