# Skeptic Review: feat_terminal_review_round_interactive_test_fixes_on_graphs

## Context

**Branch:** `feat_terminal_review_round_interactive_test_fixes_on_graphs`. **Date:** 2026-12-30. Reviewed adversarially: the branch diff against `origin/dev`, first of all the flow host's `host`, `records` and `commands` modules, the new graph, and the plugin's instruction files with the two that were deleted. The documentation was read for what it tells an operator to do. The suites were read lightly, for what they cover and not case by case. 47 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (7 findings, all fixed on the branch) and the committed architecture review (no findings); there is no parity review, since `phases.parity` is `false`. The task plan files hold no recorded assumption. The planning rounds left two incidental findings: the first was fixed as code review finding 3, and the second concerns only what a plan file cites. No suite and no probe was run for this review: its conclusions come from reading the code and from searches.

Headline: no wrong behaviour was found in how the fixes run. The new row is wired from the phase table to its runner, its resolved check and its turns with the tests' row. The label of a finding carries its test round and its user-review round, and it decides which answers, recorded units and reviews count. The record of a started fix lasts until a headless run has restored the run copy. One net-new defect is left, in an instruction file: rules on pausing written for a session that no longer opens that file.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Drop the pause rules no session reads from the ledger module _(layer: plugin)_

---

## Must Fix

### 1. The ledger module gained pause rules for a session that never opens it
→ [finding_1.md](feat_terminal_review_round_interactive_test_fixes_on_graphs_skeptic_review/finding_1.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

These are not fixes and are not in the list above. They are for the user to confirm.

- **Intentional divergence: an earlier session's note is replaced by the derived entry, details included.** Where a session of an earlier version noted that a fix needed three or more reviews, that the layer review changed nothing, that commits held no work file or that a finding was closed without a fix, the observations step keeps only the note's hypothesis (`devscene-flow-host/src/devscene_flow_host/host/round_closing_observations.py` → `reported_note_headings`). The derived entry does not repeat everything such a note held: whether each review's findings were new or raised again, how many fixes the review passed, and the category `tooling-gap` for a fix a refused command stopped. The committed reviews and commits still hold the facts these came from. Task 7 of the plan decided this, so that each problem is reported once. It affects only rounds already under way at the upgrade.
