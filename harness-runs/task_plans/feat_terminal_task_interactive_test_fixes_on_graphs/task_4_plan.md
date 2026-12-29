### Task 4 — Let the loop run a round's list in a typed run

**Goal:** Make `run_entry_loop` fit a row that owns no ledger entry and comes back once per failed round: an interrupted finding of an older round is never taken for this round's, a list that cannot be read is asked about, and the count of started agents goes on.

**Depends on:** Task 3, which defines `test_round_fix_row(number) -> LoopRow`, a row with `ledger_entry=None`, no generator and no findings folder, and `names_test_round_fix(number) -> Callable[[str], bool]`, which tells round `number`'s units by name.

**Where this task stops.** The engine sets the two new request fields in Task 7. For every existing row both keep their defaults and nothing changes.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py`
- `devscene-flow-host/tests/test_terminal_loop.py`
- `devscene-flow-host/tests/test_loop_entry.py`

**Work:**

- [ ] `LoopRequest` gains `own_unit: Callable[[str], bool] | None = None`. `run_entry_loop` hands it to `TerminalLoop`, which hands it to `TaskFiles` as that class's existing `own_unit`. A recorded unit it does not accept is not open, so what an earlier round's finding changed and committed is neither undone nor asked about in this round. It is read with a `terminal` alone.
- [ ] `LoopRequest` gains `keeps_dispatch_count: bool = False`. With `True`, `_run_walk` does not reset `FileDispatchCounter`, but creates it at 0 when its file is absent, as `host/interactive_tests_run.py` does. The tests and their fixes are one phase, and the numbers the user sees must not start again in the middle of it.
- [ ] `decide_loop_entry`: for a row with no generator and `ledger_entry` `None`, an index on disk that `read_readiness` cannot read is `StartLoop(PICK_NODE)`. `pick` then reports it and the graph asks, where today the `RecordError` would end the call as a fault. For every other row the error propagates as before.
- [ ] Update the rule in each of the three module docstrings.
- [ ] Tests:
  - `test_terminal_loop.py`: over `test_round_fix_row(2)`, a record that still names Finding 1 of round 1 as open, together with an edit of the user's in a file that finding had changed, starts round 2's Finding 1 with no question and leaves that edit out of its commit; and a row that keeps the count goes on from the number on disk.
  - `test_loop_entry.py`: the unreadable list starts at `pick`, and a row that owns a ledger entry still raises.

**Verification:**

- Both test files pass.
- `git grep -n "keeps_dispatch_count\|own_unit" -- devscene-flow-host/src` shows no existing caller of `run_entry_loop` that sets either field.
