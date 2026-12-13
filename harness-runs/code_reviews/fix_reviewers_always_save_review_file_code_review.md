# Code Review: fix_reviewers_always_save_review_file

## Context

**Branch:** `fix_reviewers_always_save_review_file`
**Date:** 2026-12-13
**Reviewed:** the whole branch diff against `origin/dev`, 105 files: the saving and verdict rule's new owner `plugin/instructions/review_files.md`, the reviewer definitions, return schemas and flow instructions that follow it, the run driver's one commit route for a review in `devscene-flow-host/`, the three review graphs and `commit-on-branch.sh` in `cli/templates/scripts/`, the run-artifact READMEs, the documents of record, and the tests that ship with them. 45 run-artifact files excluded from the reviewed diff.

The change does what the task prompt asks. In the driver, a clean review and a failed one take the same commit route, the index's readiness entries decide whether there is anything to fix, and a leftover from a killed drive is returned to its committed state before the reviewer runs again. Each behaviour under the prompt's **Done when** that concerns the driver has a case that drives it with stubbed agents. This review read those tests and ran none of them; whether they pass is the Run gates phase's to establish.

**Sweep:** `review-sweep.sh` exited 0 with no hits, so none became a finding. This checkout has no local `dev` branch, so the sweep document was read from `origin/dev`. **Callers:** the new exported names, `committed_files`, `VERDICT_OUTCOMES` and `FINDINGS_FILE_FIELD`, each have a caller outside their defining file. **Per-unit findings:** the folder the dispatch named does not exist, so there was nothing to carry over. **Parity:** `phases.parity` is `false`.

**Read but not confirmed by command:** that each live README under `harness-runs/` is byte-identical to its template. The comparison commands were refused in this session.

**Layers with no finding:**

- `cli`: the wrapper's `--extra` on `ui_test_pass` is refused before the tick when it names no regular file, its header states the new behaviour, and its cases run against a throwaway fixture repository. The new corpus test opens with its rule and runs each check on bad samples.
- `general`: the superseded decisions are kept and answered by dated entries, and the two new `treeGuards` entries name a test that the single-file `cli` command can run.

The three findings are all Should Fix: one place where a clean review meets a meta-review rule its author is not told about, and two sentences the change left out of date.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Add `committed_files` to the two lists of `records` readers in the flow host's README. _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Correct the supervised fix-plan hand-off's reason for an absent plan-gate folder. _(layer: plugin)_
3. [ ] **Finding 1** — Have `branch-reviewer` write a clean-pass line for each touched layer with no finding. _(layer: plugin)_

---

## Should Fix

### 1. A clean branch review is never told to write the per-layer clean-pass rationale its meta-review requires
→ [finding_1.md](fix_reviewers_always_save_review_file_code_review/finding_1.md)

### 2. The supervised fix-plan hand-off still says a gate that passed first time leaves no folder
→ [finding_2.md](fix_reviewers_always_save_review_file_code_review/finding_2.md)

### 3. The flow host's README does not list the new `committed_files` reader
→ [finding_3.md](fix_reviewers_always_save_review_file_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
