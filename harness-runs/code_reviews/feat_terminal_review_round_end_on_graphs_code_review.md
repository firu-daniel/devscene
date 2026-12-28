# Code Review: feat_terminal_review_round_end_on_graphs

## Context

**Branch:** `feat_terminal_review_round_end_on_graphs`
**Date:** 2026-12-28
**Reviewed:** the whole branch diff against `origin/dev`: the flow host's two last round rows with a terminal, the rule for which round is at work, the guard on the user's changes, the removed `put-back` verb and digest module, the shipped scripts and state-directory texts, the plugin's flow files, and the documentation. 43 run-artifact files excluded from the reviewed diff.

No behaviour defect was found in the flow host's code. The five findings are two citations of a deleted file, text that still gives the round's end to the session, and repeated test cases. Run for this review, all passing: fourteen `devscene-flow-host` test files covering the round's end, the round at work, the closing files, the layers and the boundary (599 tests), with that package's lint and typecheck; the whole `devscene-run-report` suite (263 tests); and eight `cli` test files over the changed texts and scripts (199 tests). The rest of the flow host's suite and of the `cli` suite were not run here. The Pass 0 sweep had no hits, and every new exported function has a caller outside its own module. `phases.parity` is `false`. There was no per-unit review to reconcile: the folder the dispatch names does not exist.

- **`devscene-run-report`** — clean: the import boundary, the exit-status scheme and the one stderr line after the verb's removal, the usage text and its cases, the README's command line, and the docstrings that name each line's writer.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Drop the two citations of the deleted digest module _(layer: general)_
2. [x] **Finding 3** — Correct the two docstrings that give the round's end to the session _(layer: devscene-flow-host)_
3. [x] **Finding 5** — Drop "Before Phase D" from the interactive tests' fork _(layer: cli, plugin)_
4. [ ] **Finding 2** — Correct the profile text on who runs the run-summary script _(layer: cli, general)_
5. [ ] **Finding 4** — Cut the repeated cases of the two row suites _(layer: devscene-flow-host)_

---

## Must Fix

### 1. Two documents still cite the deleted digest instruction module
→ [finding_1.md](feat_terminal_review_round_end_on_graphs_code_review/finding_1.md)

---

## Should Fix

### 2. The shipped permission profile still says a terminal session runs `run-summary.sh`
→ [finding_2.md](feat_terminal_review_round_end_on_graphs_code_review/finding_2.md)

### 3. Two flow host docstrings still give the round's end to the session
→ [finding_3.md](feat_terminal_review_round_end_on_graphs_code_review/finding_3.md)

### 4. The two row suites repeat the user's-change proof over a full product of three choices
→ [finding_4.md](feat_terminal_review_round_end_on_graphs_code_review/finding_4.md)

---

## Nice to Have

### 5. The interactive tests' fork still limits a rule to the time "Before Phase D"
→ [finding_5.md](feat_terminal_review_round_end_on_graphs_code_review/finding_5.md)
