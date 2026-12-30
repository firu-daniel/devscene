### Task 9 — Drop the hand-over from what a call prints

**Goal:** Have `run` and `returned` drive a user-review round to its end with no `next:` and no `findings:` line, and hold what they print on the way through these fixes.

**Depends on:** Task 5, after which no drive sets `EngineOutcome.next_entry`; Task 8, whose stand-in helpers `reviews_test_round_fix` and the passing reviewer the suite can use.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py` — the docstring
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` — `EngineOutcome` and `_hand_off`
- `devscene-flow-host/tests/test_terminal_review_round.py`

**Work:**

- [ ] Remove `EngineOutcome.next_entry` and its parameter of `_hand_off`, with the sentences on it in the docstrings. In `terminal_run.py` remove `FINDINGS_LINE`, `NO_OPEN_FINDING`, `_open_findings`, the argument of `_done`, the two tests of `next_entry` and the imports only these used. `NEXT_LINE` stays `run_driver.py`'s. A `handed_off` outcome now always ends the table, so the end-of-run checks and the round's report follow every one.
- [ ] Bring the docstring of `terminal_run.py` in line: one call goes from a failed test round's commit to the first implementer, each call that takes a passed review of the last layer commits the fix and hands out the next implementer, and the call that commits the last one starts the next test round. No engine hands an entry over, and `action: done` has `summary:` or nothing.
- [ ] Do the same in `flow_walker.py`'s paragraph on `run` and `returned`.
- [ ] `test_terminal_review_round.py`: replace the case of a failed test round that is handed over until it is fixed. The call that commits the list prints the implementer of its first finding, with the heartbeat `[QA · Finding 1 · <layer> · iter 0] → layer-implementer  (#<n>)`, whose number goes on from the testers'; then comes the reviewer's; then the call that takes its pass prints the commit's `note:` and hands out the next test round's tester. No dev server is alive while an agent of the fixes is out. Bring the header in line.

**Verification:**

**Deviations from plan:** `_hand_off` had no `next_entry` parameter left to remove: Task 5 had already dropped it. Only the field and its docstring sentence were removed from `engine_run.py`.

- `test_terminal_review_round.py` passes, and the package's typecheck finds no use of a removed name in `src/`.
- `git grep -nE "next_entry|FINDINGS_LINE|NO_OPEN_FINDING" -- devscene-flow-host/src/devscene_flow_host/commands devscene-flow-host/src/devscene_flow_host/host/engine_run.py` prints nothing.
