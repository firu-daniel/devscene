### 1. A blocked result outlives the tick of `E`, so a reopened `E` passes without running the test

**File:** `devscene-flow-host/src/devscene_flow_host/host/test_round_functions.py` (`TestRoundFunctions._tick`) — "outcome = commit_outcome(landed_wrong_reason(result, flip=None))"
**Class:** Wrong behaviour
**Failure:** If a user clears a blocked test's cause, sets `E` back to `[ ]` in the ledger, commits that and types the command, then the run ticks `E` again without starting a tester for the open test.

The round's results are removed only by `_commit_findings`, after a failed round. A round that passes keeps its record, `<stateDir>/.flow_walker_state/test_results/<branch>.json`. A `blocked` result has no files, so `standing_results` (`host/test_results.py`) finds nothing changed and lets it stand. No round failed, so the round number is the same too. `pick_test` then answers `done` for a test that is still open.

A probe over `TestRoundFunctions` showed it, with one open test and a stored `blocked` result: `conclude_test_round` was `passed` and `tick_interactive_tests` was `committed`, with the record still there. After `E` was set back to `[ ]` and committed, `resolve_test_round` was `run`, `pick_test` was `done` and `conclude_test_round` was `passed`. The probe was run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/branch_review_blocked_probe.py`.

The same record also counts for a later run of a branch with the same name in the same checkout. Today a session that finds `E` open runs every test that is still `[ ]`.

**Fix:** clear the record once the tick is committed. Replace the end of `_tick`:

```python
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome == COMMITTED_OUTCOME:
            if result.committed:
                log_landed(TICKED_LINE, QA_ENTRY, result, self._narrate, phase=QA_ENTRY)
            # A blocked result has no file to go stale, so it would count again if `E` is reopened.
            await asyncio.to_thread(self._store.clear)
        return outcome
```

A call killed between the commit and the clearing is safe: the saved `Call` at `tick` keeps the row unresolved, the function runs again, finds nothing to commit and clears the record.

Then:

- In the same module's docstring, end the `tick_interactive_tests` bullet with: "The record is cleared once that tick is committed."
- In `devscene-flow-host/README.md`, in the bullet that opens "`<stateDir>/.flow_walker_state/test_results/<percent-encoded branch>.json`", replace "It is removed once the merged index is committed." with "It is removed once the merged index is committed, and once `E` is ticked."
- In `devscene-flow-host/tests/test_test_round_functions.py`, add a case beside `test_e_is_ticked_in_one_commit_and_many_rounds_are_noted`: hold a `blocked` result for tests 1, 2 and 3, run `tick_interactive_tests`, and assert that `run.store.read()` is `None` and that `pick_test` then answers `Completed("next")`.
- In that file's `test_a_tick_that_landed_wrong_is_said`, hold the same results first and assert that they are still stored afterwards.
