# Code Review: feat_user_review_run_summary

## Context

Branch `feat_user_review_run_summary`, reviewed 2026-12-22 as the whole diff `origin/dev...HEAD`: 69 files across the `devscene-flow-host`, `devscene-run-report`, `cli`, `plugin` and `general` layers. 33 run-artifact files excluded from the reviewed diff. The branch does what the task prompt asks: a script writes each autonomous user-review round's section once, every figure is bounded by the round's own ledger write, a refused commit is put back, and the notification, the GitHub comment and `/devscene:branch-status` find the section by its whole heading line. No wrong behaviour was found; the four findings are one sentence in a command file, one incomplete list in a document, one duplicated helper and one formatting slip. Tests: this review ran `test_review_round_command.py` (16 passed), `test_review_round_phases.py` (39 passed), `test_open_round_summary.py` (7 passed) and `watcher-completed-summary.test.mjs` (14 passed), and lint and type check of both Python packages passed; every other suite was read or left to the Run gates phase, not run here. Sweep: one hit, `Machine path` at `devscene-run-report/tests/test_review_round_command.py`, which is a path planted under `tmp_path` to test the scrubbing, so none became a finding. Every new exported symbol has a caller outside its defining file or is used by its own module's public reader. No per-unit review folder exists for this branch, so there was nothing to carry over. The rules of `.claude/context/devscene-run-report.md` this branch makes out of date are reported as corpus staleness, not as findings.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 4** — Add the missing space in a `remote-deliver` test call _(layer: cli)_
2. [ ] **Finding 1** — State the summary exemption in the tree-state precondition as an instruction _(layer: plugin)_
3. [ ] **Finding 2** — Name the run summary among the files the round's working tree check leaves out _(layer: general)_
4. [ ] **Finding 3** — Share one checked git call instead of a second copy of its error _(layer: devscene-flow-host, devscene-run-report)_

---

## Must Fix

### 1. The tree-state precondition explains the summary exemption instead of instructing it

→ [finding_1.md](feat_user_review_run_summary_code_review/finding_1.md)

---

## Should Fix

### 2. `docs/watcher.md` lists what the round's working tree check leaves out, without the run summary

→ [finding_2.md](feat_user_review_run_summary_code_review/finding_2.md)

### 3. `put_back.py` copies the failed-git-call error that `read_delivery` already builds

→ [finding_3.md](feat_user_review_run_summary_code_review/finding_3.md)

---

## Nice to Have

### 4. A test call in `remote-deliver.test.mjs` lost the space after its title

→ [finding_4.md](feat_user_review_run_summary_code_review/finding_4.md)
