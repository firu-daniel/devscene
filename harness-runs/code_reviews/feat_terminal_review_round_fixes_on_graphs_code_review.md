# Code Review: feat_terminal_review_round_fixes_on_graphs

## Context

**Branch:** `feat_terminal_review_round_fixes_on_graphs`
**Date:** 2026-12-27
**Reviewed:** the whole branch diff against `origin/dev`: the flow host's fix row for a user-review round typed in a terminal, with its suites; the shipped script header and READMEs with this repository's copies; the plugin's instruction and flow documents; and `docs/`. 34 run-artifact files excluded from the reviewed diff.

A typed round now walks `user_review_fixes` up to the tick of `R3`, and the review found no defect in the Python that drives it. The three findings are all in the plugin's instruction text. Finding 1 is the one with an effect on a run: after a headless run has taken a round over, the session starts reading the round's history too late and loses observations of the earlier fixes. Findings 2 and 3 remove text its reader does not act on.

**Tests:** each new behaviour has cases, including agreement between the two routes, interruptions, the user's own changes, observations and round starts. This review read which cases exist and ran no suite, so whether they pass is for the Run gates phase. The `devscene-flow-host` lint passed. **Sweep:** `review-sweep.sh` exited 0 with no hits. The branch adds no exported symbol under a layer path that lacks a caller. **Per-unit reviews:** the per-unit findings folder does not exist, so nothing was carried over.

Layers with no finding:

- `devscene-flow-host`: import direction, constants and name patterns kept in `records`, module docstrings, test-file headers, the main checkout's commit wrapper, no fixture in the checkout, and README entries for the new names came back clean.
- `cli`: the `flow-walker.sh` header and the three template READMEs match what the command does, and no graph file changed.
- `general`: this repository's copies of the shipped files equal their templates, and `docs/` describes the new hand-over point.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 3** — Remove the statement that asks for nothing from step 3 of the session's part _(layer: plugin)_
2. [ ] **Finding 2** — Remove two reasons the session does not act on from Override I _(layer: plugin)_
3. [ ] **Finding 1** — Take the round's first ledger write as `<ledger_hash>`, not the newest one _(layer: plugin)_

---

## Must Fix

### 1. `<ledger_hash>` is the newest ledger write, so fixes made before a takeover drop out of the round's observations
→ [finding_1.md](feat_terminal_review_round_fixes_on_graphs_code_review/finding_1.md)

### 2. `## Override I` gains two reasons its session does not act on
→ [finding_2.md](feat_terminal_review_round_fixes_on_graphs_code_review/finding_2.md)

### 3. Step 3 of the session's part gains a statement that asks for nothing
→ [finding_3.md](feat_terminal_review_round_fixes_on_graphs_code_review/finding_3.md)
