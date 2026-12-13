# Skeptic Review: fix_reviewers_always_save_review_file

## Context

**Branch:** `fix_reviewers_always_save_review_file`
**Date:** 2026-12-13
**Reviewed:** the whole branch diff against `origin/dev`, from its hunks: the run driver's commit route, entry decision, saved-index checks and restore step in `devscene-flow-host/`; the three review graphs and `commit-on-branch.sh` in `cli/templates/scripts/`; the reviewer definitions, return schemas and flow instructions in `plugin/`; the run-artifact README templates, the corpus test and the dated decision entries. The driver suites' diffs were not read in full. 49 run-artifact files excluded from the reviewed diff.

**De-duplicated against:** the code review of this branch and its three findings. No branch-level architecture or parity review of this branch is on disk.

**Conclusion:** no Must Fix. By reading, the new routes are reached and consistent: both verdicts go through `commit_review`, the index's readiness entries decide whether a fix loop has work, and a leftover index is returned to its committed state before the reviewer runs. No test or probe was run, so this rests on the code alone; whether the suites pass is the Run gates phase's to establish. The three findings are sentences this change made false. Task 16's implementer recorded the first two under **Deviations from plan:** as left unedited, and no review picked them up. `phases.parity` is `false`, so the parity leg of the spec check did not apply.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Say in the QA folder's Setup row that the first test that passes or fails creates it. _(layer: plugin)_
2. [x] **Finding 2** — Replace the `noop:` sentence in both autonomous forks' `<commit_call>` notes with the exit 3 the call now gives. _(layer: plugin)_
3. [x] **Finding 3** — Quote the Done summary's renamed observations line in the user-review autonomous fork. _(layer: plugin)_

---

## Should Fix

### 1. The Setup table still says the QA-review folder is created only when QA finds issues
→ [finding_1.md](fix_reviewers_always_save_review_file_skeptic_review/finding_1.md)

### 2. Both autonomous forks still describe a `noop:` return that their QA call can no longer give
→ [finding_2.md](fix_reviewers_always_save_review_file_skeptic_review/finding_2.md)

### 3. The user-review autonomous fork quotes a Done-summary line this branch renamed
→ [finding_3.md](fix_reviewers_always_save_review_file_skeptic_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
