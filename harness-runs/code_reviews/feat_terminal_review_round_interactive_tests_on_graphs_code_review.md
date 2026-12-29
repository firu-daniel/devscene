# Code Review: feat_terminal_review_round_interactive_tests_on_graphs

## Context

**Branch:** `feat_terminal_review_round_interactive_tests_on_graphs`. **Date:** 2026-12-30. Reviewed: the whole branch diff against `origin/dev`, in segments: the flow host's records, its `host` modules and commands, its suites, the shipped graph with the `cli` texts and suites, the plugin's instructions and flow documents, and the catch-all layer's documents, manifest and self-adopted copies. 45 run-artifact files excluded from the reviewed diff. The diff meets the task prompt's behaviour as far as it was read and run, and no finding is a Must Fix: what is left is text that still describes the old way, and one helper written three times.

**Tests run for this review:** 22 suites of `devscene-flow-host` (1,066 and 421 cases, all passed), ten `cli` suites (308 cases: 306 passed, none failed, 2 skipped), `bash scripts/typecheck.sh` (passed, which settles the type errors Tasks 12 and 13 left to later tasks) and `npm run validate:graphscene-schema` (every graph valid). The full suites were not run: that is the Run gates phase's. No real session, browser or dev server was used, so how a live session follows the shortened fixes fork is confirmed by reading alone.

**Sweep:** `review-sweep.sh` exited `0` with no hit. Every new exported symbol of the flow host that was checked has a caller outside its file. No per-unit review file exists for this branch, so there was nothing to carry over. The recorded assumptions were checked against the diff: each is implemented as stated, and the one Task 1 left without an owner is Finding 2.

- `graphscene`, `docs-retrieval`, `devscene-run-report`: not touched by the diff.

The conventions documents this branch makes stale are returned to the caller, since the story keeps them out of its edits.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 5** — Open the tester dispatch module's docstring with both graphs _(layer: devscene-flow-host)_
2. [x] **Finding 4** — Name the validated graphs in `schemas/README.md` by their folder _(layer: general)_
3. [x] **Finding 2** — Say in the shipped scripts README that the flow host runs a round's tests and ticks `R4` _(layer: cli)_
4. [x] **Finding 3** — Read a round's commits in one place in the new suites _(layer: devscene-flow-host)_
5. [x] **Finding 1** — Take the ledger-flip steps out of the pause and ledger module _(layer: cli, plugin)_

## Should Fix

### 1. Take the ledger-flip steps out of the pause and ledger module

→ [finding_1.md](feat_terminal_review_round_interactive_tests_on_graphs_code_review/finding_1.md)

### 2. Say in the shipped scripts README that the flow host runs a round's tests and ticks `R4`

→ [finding_2.md](feat_terminal_review_round_interactive_tests_on_graphs_code_review/finding_2.md)

### 3. Read a round's commits in one place in the new suites

→ [finding_3.md](feat_terminal_review_round_interactive_tests_on_graphs_code_review/finding_3.md)

## Nice to Have

### 4. Name the validated graphs in `schemas/README.md` by their folder

→ [finding_4.md](feat_terminal_review_round_interactive_tests_on_graphs_code_review/finding_4.md)

### 5. Open the tester dispatch module's docstring with both graphs

→ [finding_5.md](feat_terminal_review_round_interactive_tests_on_graphs_code_review/finding_5.md)
