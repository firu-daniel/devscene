### Task 9 — Run the round's tests between its update and its gates

**Goal:** A typed `user_review` drive goes from the UI-test plan update through the interactive tests to the gates in the same drive. It hands over to the session at `R4` only when a failed test round's findings wait for their fixes.

**Depends on:**

- Task 7: `run_interactive_tests_row(request, *, call_ends, scope)`, which answers `handed_off` both when `R4` is ticked and when a list waits.
- Task 3: `round_qa(number)`. Task 8: `REVIEW_INTERACTIVE_TESTS_PHASE`.
- Task 2: `read_review_test_round(repo_root, state_dir, branch, review_round).fixing`, the list whose fixes are open, or `None`.

**Where this task stops.** What the command prints is Task 10's. A task run's tests, and the row of its fixes, keep their code paths.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] The row's runner: `_ROW_RUNNERS` maps the flow to one that takes the ledger's round, as `_run_review_gates_row` does, and passes `call_ends` and `round_qa(number)`. The flow joins `_LEDGER_ROUND_FLOWS`.
- [ ] The resolved check over `R4`: `_function_row_resolved` with a saved `Call` counting as open, and `_tests_marked_by_hand` taking the entry. A mark the user committed resolves the row unless the walk is saved at `tick` or `tick_push`. A typed start already takes back a mark of `R4` that no commit holds. When the row is passed over, `_end_marked_tests` stops the dev server and forgets a tester still out, as at `E`.
- [ ] The hand-over: the row picked again in the same pass with `R4` open hands off with `next_entry` `R4` while `fixing` names a list, after `require_screened_fixes`. With no such list it is step 8's fault. A hand-over at an open `R4` before any test ran is gone, and so is step 7's hand-off, since no entry of a round is left without a row. An entry with no owner is a fault on both engines.
- [ ] A headless drive never runs the row: an open `R4` is the fault an open `E` is, and a marked one is passed over whatever walk is saved. The setup row still marks an open `R4` skipped, also in a round whose session had begun the tests.
- [ ] The docstrings say all this. In `test_engine_run.py` the cases that hand over at `R4` with nothing tested run over a stand-in for the row; new cases: the goal's two ends, the fault without a list, a committed `[-]` with a tester out, and an open `R4` in a headless drive.

**Verification:**

- No `task` or `docs` case changes.
- With `R4` at `[-]`, as with `phases.qa` off, a drive goes from the update to the gates and starts no server.

**Deviations from plan:**

- **Assumption:** a list or UI-test plan that cannot be read when the row is picked again is its `RecordError`, not step 8's fault and not a further run of the row; the row's own `resolve` read both files just before, and the choice is one function, `_rounds_fixes_wait`.
- The two existing cases of an open entry with no owner in a round now also run typed, since that drive handed over there before.