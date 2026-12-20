# Code Review: feat_user_review_setup_driver

## Context

**Branch:** `feat_user_review_setup_driver`
**Date:** 2026-12-20
**Reviewed:** the whole branch diff against `origin/dev`: the new `RU` ledger entry and the split of Phase QA, the `user_review_setup` graph, the flow host's round ledger, checks, restart rules and held answers, the watcher's launch of the driver for rounds, and the documentation and tests that ship with them. 29 run-artifact files excluded from the reviewed diff.

The driver does what the task prompt asks of a round's start, and one Must Fix concerns behaviour: the Done summary can report that the UI-test plan had nothing to add when it was updated. The other two Must Fix findings are repeated text in plugin files. **Tests:** every required accompanying test is present. Four flow-host test files were run and passed: `test_user_review_setup_drive.py` (11), `test_core_agreement.py` (119), `test_engine_run.py` (90) and `test_setup_run.py` (36). The other suites, the `cli` suite, lint and type checks were not run here; the Run gates phase covers them. **Sweep:** one hit, `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`, *Commit wrapper resolved outside its owner*; it is a name in a docstring, so it became no finding. Every new exported symbol has a caller outside its defining file, and the self-adopted copies of the watcher, the run library and the new graph are byte-identical to their templates. No per-unit findings folder exists for this branch, so nothing was carried over.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Delete the sentence in the round's command that restates the Phase QA split _(layer: plugin)_
2. [x] **Finding 3** — Cut the observations module's driven-round text to its one new rule _(layer: plugin)_
3. [x] **Finding 1** — Bound the Done summary's UI-test plan search by the round's own flips _(layer: plugin)_
4. [x] **Finding 6** — Correct the setup functions' docstring on who pushes the ledger commit _(layer: devscene-flow-host)_
5. [ ] **Finding 5** — Add the header forms and the screened line to the ledger readers table _(layer: general)_
6. [ ] **Finding 4** — Name a round's start, not planning, in the watcher's log line and pause notification _(layer: cli, general)_

---

## Must Fix

### 1. The Done summary's UI-test plan rule stops at a commit a relaunch can make again
→ [finding_1.md](feat_user_review_setup_driver_code_review/finding_1.md)

### 2. The round's command restates the Phase QA split the core already states
→ [finding_2.md](feat_user_review_setup_driver_code_review/finding_2.md)

### 3. The observations module restates its own write rules for a driven round
→ [finding_3.md](feat_user_review_setup_driver_code_review/finding_3.md)

---

## Should Fix

### 4. The watcher says a user-review round is "driving its planning"
→ [finding_4.md](feat_user_review_setup_driver_code_review/finding_4.md)

### 5. The list of ledger readers leaves out what `records/ledger.py` now reads
→ [finding_5.md](feat_user_review_setup_driver_code_review/finding_5.md)

### 6. The setup functions' docstring names a push a user-review round does not have
→ [finding_6.md](feat_user_review_setup_driver_code_review/finding_6.md)
