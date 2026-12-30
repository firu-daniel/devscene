# Code Review: fix_user_review_findings_after_504_series_every_run_on_graphs

## Context

**Branch:** `fix_user_review_findings_after_504_series_every_run_on_graphs`
**Date:** 2026-12-30
**Reviewed:** the whole branch diff against `origin/dev`: the workflow park question, the push before the summary and the blocked-test wording (`devscene-flow-host`), the summary's readers and rendering (`devscene-run-report`), the instruction changes (`plugin`), the corpus test (`cli`), and the tree-guard entries and docs (`general`). 20 run-artifact files excluded from the reviewed diff.

All seven fixes the task prompt asks for are in place, and each one made in code has a test. One regression was found in the summary's disposition reader (Finding 1), confirmed by a probe. Five changed or new suites of `devscene-run-report` (133 tests) and five of `devscene-flow-host` (156 tests) were run and pass. The `cli` corpus test, the other changed suites, lint and typecheck were not run here. The deterministic sweep had no hits, and every new function has a caller outside its own file. No per-unit review files exist for this branch, so nothing was carried over. Parity is off.

- `cli`, no finding: the test header, the byte-exact literals and the read-only use of tracked files came back clean.
- `plugin`, no finding: the literals shared across files, the direct-instruction bar, the placeholder vocabulary and the tree guards for the newly read files came back clean.
- `devscene-flow-host`, Finding 4 only, which its conventions document does not require: checked by reading, these rules came back clean: the docstring rule and the no-bash-reader statement of `records/blocked_tests.py`, `records/workflow_change.py` and `merged_indices`; the two `RecordError` cases of `read_workflow_change`, each with its exact message asserted; the new question texts as `.md` templates named by a `Final`; the push in `push_waiting_commits` going through `push_branch`, which kills and awaits its child on cancellation; and imports pointing down only. `merged_indices` and `listed_causes` are called only from `devscene-run-report`; they sit here beside the owners of the path and the wording they read, `merged_indices` by architecture finding 2.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Add the push before the summary to `push-branch.sh`'s callers in `docs/watcher.md` _(layer: general)_
2. [x] **Finding 4** — Add three missing names to the flow host README's table _(layer: devscene-flow-host)_
3. [ ] **Finding 1** — Read dispositions without the UI-test plan _(layer: devscene-run-report)_
4. [ ] **Finding 2** — Look up a blocked test's cause in earlier rounds' entries _(layer: devscene-run-report)_

---

## Must Fix

### 1. An unreadable UI-test plan blanks a task run's dispositioned units
→ [finding_1.md](fix_user_review_findings_after_504_series_every_run_on_graphs_code_review/finding_1.md)

---

## Should Fix

### 2. A blocked test's cause noted in an earlier user-review round is never looked up
→ [finding_2.md](fix_user_review_findings_after_504_series_every_run_on_graphs_code_review/finding_2.md)

### 3. `docs/watcher.md` leaves the push before the summary out of `push-branch.sh`'s callers
→ [finding_3.md](fix_user_review_findings_after_504_series_every_run_on_graphs_code_review/finding_3.md)

---

## Nice to Have

### 4. The flow host README's name table misses three names this branch adds
→ [finding_4.md](fix_user_review_findings_after_504_series_every_run_on_graphs_code_review/finding_4.md)
