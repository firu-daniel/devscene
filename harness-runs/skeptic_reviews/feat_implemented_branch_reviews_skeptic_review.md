# Skeptic Review: feat_implemented_branch_reviews

## Context

**Branch:** `feat_implemented_branch_reviews`
**Date:** 2026-12-07
**Reviewed:** the whole branch diff against `origin/dev`: 48 files, +3246 / −296. The skeptic pass concentrated on what the review rows do at run time across drives:

- the `devscene-flow-host` host modules: `entry_loop.py`, `loop_entry.py`, `loop_exits.py`, `loop_prompts.py`, `loop_answers.py`, `call_failures.py`, `loop_run.py`, `loop_rows.py`, `phases.py` and `commit_points.py`;
- the two shipped review graphs;
- the watcher's readiness for pending review entries;
- the core's driver-path notes.

35 run-artifact files excluded from the reviewed diff.

**De-duplicated against:**

- `harness-runs/code_reviews/feat_implemented_branch_reviews_code_review.md` and its three findings. Finding 3 is the `PASS`-left-index route at `pass_flip`, whose fix (`e1398587`) moved that breach to the `generate` dispatch.
- No implemented-branch parity review exists: `phases.parity` is `false`.
- No implemented-branch architecture review index exists: `A2g` / `A2f` resolved on a clean `PASS`.
- The planning rounds' one incidental lead (`architecture_reviews/…/review_2.md`, Task 17's `**Depends on:**`) has no counterpart in the diff and was dropped.
- The task plans record no `**Assumption:** ` line, and the diff carries no deferred-work marker.

**Verified and clean:**

- Check 1, caller wiring: `commit_review_file`, `open_unit`, `origin_node`, `default_branch` and the `generate` budget lines each have a live caller, and `_ROW_RUNNERS` / `_resolved` cover every `LOOP_ROWS` flow.
- Check 2, the composed paths: the index, findings-folder and detail templates match `plan_orchestration_instructions_core.md` → `## Setup`, and `unit-commit-lib.sh` maps both review directories to a review kind.
- Check 3, the core's driver-path citations against the graphs.
- The watcher's `- [ ] <id>.` match against the ledger template.

**Headline.** One net-new Must Fix. The `generate` escalation picks its unit by whether the index file exists, and `restore-run-copy.sh` never clears `<stateDir>/`. So a reviewer stop that leaves an index behind names a fix-loop unit, and the answer never reaches the reviewer. A probe confirmed this. Code-review finding 3's recovery premise — that the drive-start restore removes the untracked index — does not hold. The part of that problem that needs a decision is in this review's return `questions`.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Name the review, not a fix unit, on every `generate` escalation _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A `generate` escalation names a fix-loop unit whenever a review index is on disk, so its answer never reaches the reviewer
→ [finding_1.md](feat_implemented_branch_reviews_skeptic_review/finding_1.md)

---

## Should Fix

_None._

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false` in `devscene.config.json`, so no reference-implementation divergence applies. No divergence marked intentional on this branch needed check 4's two-leg test.
