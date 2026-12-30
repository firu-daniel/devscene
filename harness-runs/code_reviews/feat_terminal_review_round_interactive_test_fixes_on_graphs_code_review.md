# Code Review: feat_terminal_review_round_interactive_test_fixes_on_graphs

## Context

**Branch:** `feat_terminal_review_round_interactive_test_fixes_on_graphs`. **Date:** 2026-12-30. **Reviewed:** the whole branch diff against `origin/dev`: the graph `user_review_interactive_test_fixes` and its two shipped copies, the flow host's row, turns, takeover, observations and printed actions, their suites, the two deleted instruction files with the texts that cited them, and the documentation. 38 run-artifact files excluded from the reviewed diff. The review found no wrong behaviour in how the flow runs; two findings concern text in instruction files, and the rest a missing comparison test and stale text. Every accompanying test the conventions documents require is present. This review ran no suite: whether they pass is the Run gates phase's to establish. The Pass 0 sweep reported no hits, and no new exported function, class or row is without a caller. The planning round's two incidental findings were checked: the first is Finding 3, and the second concerns only the wording of a plan file, so nothing in the diff follows from it. No per-unit findings exist for this branch, so nothing was carried over.

- `cli`: the graph has its row in `OUTER_LOOP_SCRIPTS`, its place in `validate:graphscene-schema` and its case in `cli/test/outer-loop-scripts.test.mjs`, and the self-adopted copies of the graphs and of `flow-walker.sh` equal the templates.
- `devscene-flow-host`: the new modules sit in their layers with a rule docstring, imports point down only, and the new row has its `PHASE_TABLES`, `_ROW_RUNNERS`, `CORE_FOR_FLOW` and `_FUNCTION_TABLES` entries.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 5** — Say in `host/test_observations.py` that an earlier version's session used the heading _(layer: devscene-flow-host)_
2. [x] **Finding 4** — Drop the citation of the deleted §2.5 from a test comment _(layer: cli)_
3. [x] **Finding 6** — Drop autonomous forks from the README of the instruction files _(layer: plugin)_
4. [ ] **Finding 7** — Drop the undefined `<n+1>` from the round command _(layer: plugin)_
5. [ ] **Finding 2** — Drop the note about untaken session notes from the session's part _(layer: plugin)_
6. [ ] **Finding 3** — Compare the new graph with the canonical loop block _(layer: devscene-flow-host)_
7. [ ] **Finding 1** — Cut the pause section of the ledger module down to its one rule _(layer: plugin, general)_

---

## Must Fix

### 1. The pause section of the ledger module now describes the flow host instead of instructing its reader
→ [finding_1.md](feat_terminal_review_round_interactive_test_fixes_on_graphs_code_review/finding_1.md)

### 2. The session's part names a note about "a session's notes" that no call prints
→ [finding_2.md](feat_terminal_review_round_interactive_test_fixes_on_graphs_code_review/finding_2.md)

---

## Should Fix

### 3. No test holds the new graph to the canonical loop block it copies
→ [finding_3.md](feat_terminal_review_round_interactive_test_fixes_on_graphs_code_review/finding_3.md)

### 4. A test comment cites the deleted §2.5 of the ledger module
→ [finding_4.md](feat_terminal_review_round_interactive_test_fixes_on_graphs_code_review/finding_4.md)

### 5. `host/test_observations.py` still says a session is told which heading to use
→ [finding_5.md](feat_terminal_review_round_interactive_test_fixes_on_graphs_code_review/finding_5.md)

### 6. `plugin/instructions/README.md` still lists autonomous forks
→ [finding_6.md](feat_terminal_review_round_interactive_test_fixes_on_graphs_code_review/finding_6.md)

---

## Nice to Have

### 7. The round command still uses `<n+1>` after its `<n>` was removed
→ [finding_7.md](feat_terminal_review_round_interactive_test_fixes_on_graphs_code_review/finding_7.md)
