# Skeptic Review: feat_terminal_review_round_run_gates_on_graphs

## Context

Branch `feat_terminal_review_round_run_gates_on_graphs`, reviewed 2026-12-27 against `origin/dev`. 39 run-artifact files excluded from the reviewed diff. The changes to the flow host's source, the plugin's instructions and `docs/` were read from their hunks, with the callers and the unchanged modules they rely on. Of the new test suites only the header of `test_terminal_round_observations.py` was read, the diff of `devscene-flow-host/README.md` was not read through, and no suite was run. De-duplicated against the committed code review (one finding, on two docstrings) and architecture review (one finding, on the test for a test fix's name). Parity is off. The new code is wired: the engine runs the round's gates row in a typed round, hands over at an open `R4` before any gate starts, and passes the ledger's round and the call's time limit to the row. One net-new finding: a typed round no longer records that its gates failed three or more times, which a headless round does. The planning rounds' two incidental leads gave no finding: the code review already fixed the first, and the second concerns only a plan's target list.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Record gates that failed three or more times in a typed round's observations _(layer: plugin, general)_

## Must Fix

### 1. Record gates that failed three or more times in a typed round's observations

→ [finding_1.md](feat_terminal_review_round_run_gates_on_graphs_skeptic_review/finding_1.md)
