# Code Review: feat_terminal_review_round_docs_phase_on_graphs

## Context

**Branch:** `feat_terminal_review_round_docs_phase_on_graphs`
**Date:** 2026-12-27
**Reviewed:** the branch diff against `origin/dev`: the flow host's docs row in a typed user-review round (Tasks 1 to 11), the run report's docstring (Task 12), the shipped texts and `cli` checks (Tasks 13, 18, 23), the plugin's instructions (Tasks 15 to 17, 19, 20) and the documentation (Tasks 14, 21, 22, 24, 25). 38 run-artifact files excluded from the reviewed diff.

This review ran no test suite; the Run gates phase does that. The new test suites were read by their headers, their case lists and selected cases, not line by line. The Pass 0 sweep had no hits, so none became a finding. `phases.parity` is `false`, so nothing was compared with a reference implementation. No per-unit review files exist, so nothing was carried over. The round at work, the hand-over after `R5d`, the clean-up that returns only the run's files, and the handling of an older round's answer about the switched-off phase match the task prompt as read in the code. The recorded assumptions in the task files hold against the diff. The three findings below concern what the session tells the user and one line of instruction text.

- `cli`: clean on the template and self-adopted copies of `flow-walker.sh` and the state-directory READMEs matching, and on the suite header rule.
- `devscene-flow-host`: clean on the import direction, one owner per constant and artifact name, the docstring rule, no commit subject written by the host, and a test file's header.
- `devscene-run-report`: clean on the docstring rule that names each line form's writer; it is the only change there.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Delete the filler line under the document dispatch heading _(layer: plugin)_
2. [ ] **Finding 1** — Show the user every docs-phase failure note, a stopped phase and an unreadable list included _(layer: plugin)_
3. [ ] **Finding 3** — Say that a document that still fails its review gets no note _(layer: general)_

---

## Must Fix

### 1. The session does not show the user that the docs phase stopped or that its list could not be read
→ [finding_1.md](feat_terminal_review_round_docs_phase_on_graphs_code_review/finding_1.md)

### 2. `docs_phase_instructions.md` gains a sentence that tells its reader nothing
→ [finding_2.md](feat_terminal_review_round_docs_phase_on_graphs_code_review/finding_2.md)

---

## Should Fix

### 3. `docs/cli.md` promises a note for a document that still fails its review, and none is printed
→ [finding_3.md](feat_terminal_review_round_docs_phase_on_graphs_code_review/finding_3.md)
