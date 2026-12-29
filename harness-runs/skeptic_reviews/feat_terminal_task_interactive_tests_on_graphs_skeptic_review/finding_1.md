### 1. A mark of `E` set while a tester is out leaves the dev server running after the run ends

**File:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (`_run_table`) — "drive(RESOLVED_NARRATION.format(flow=phase.flow))"
**Class:** Wrong behaviour
**Failure:** If the user marks `E` as `[-]` or `[x]` while a tester is out, then the run goes on to its end and the dev server it started is still running after `action: done`.

The task prompt requires: "No server the run started is left running when a round is over, while the user is asked something, or when the run stops."

**Why it happens.** While a tester is out, the server outlives the call on purpose. Three places stop it, and none is reached here:

- `host/interactive_tests_run.py` → `_Row.run` stops it in its `finally`, but the row does not run: `_resolved` answers true through `_tests_marked_by_hand`, since the walk is saved at `test`, which is not one of `_OWN_TICK_NODES`.
- `host/test_round_functions.py` → `_conclude` is a node of that same row.
- `commands/terminal_run.py` → `terminal_call` stops it at a `run` only. The session goes on with `returned`, and every later call of the run is a `returned` too, unless a question comes.

**Why it is reachable.** The branch supports the mark: `engine_run.py`'s docstring says that a mark at `E` the user set "resolves the interactive-tests row whatever walk is saved", and `docs/flow-graph-walker.md` says that the user ends the tests by marking `E` by hand. `test_a_run_that_sends_no_tester_stops_a_cut_sessions_server` covers the mark only for a cut session, whose next call is a `run`.

**Proof.** A probe drove the planted task run of `devscene-flow-host/tests/task_planning_run.py` with two open tests. It marked `E` and committed the ledger while the first tester was out:

```
mark [-] -> done None None | starts 1 | alive at the end 1
mark [x] -> done None None | starts 1 | alive at the end 1
```

Run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_probe.py`.

**A second effect, confirmed by reading only.** The tester's return stays owed in the drive's record, because no row takes it. `host/terminal_drive.py` → `_TerminalSignals` answers no STOP and no PAUSE while `holds_signals` finds an owed member, so the rows after the tests do not see either file in that call. Read: `TerminalDrive.holds_signals`, `set_starts`, `_is_over` and `_TerminalSignals`. A probe of it did not finish in its time.

**Fix.** End the tests where the engine passes the resolved row over.

- [ ] In `engine_run.py`, add beside `_tests_are_not_run`:

```python
async def _end_marked_tests(
    request: EngineRequest, state_dir: str, drive: Callable[[str], None]
) -> None:
    """Ends what a tester that is still out leaves once `E` is marked: the dev server, which only
    the row or the next `run` stops otherwise, and the return the drive still waits for."""
    if request.terminal is None:
        return
    left = await stop_dev_server(request.worktree, state_dir, request.branch)
    if left is not None:
        drive(left)
    if request.terminal.resumes(INTERACTIVE_TESTS_PHASE.flow):
        request.terminal.abandon()
        request.observations.abandon_sessions()
```

- [ ] In `_run_table`, in the branch `if _resolved(...)`, before `index += 1`, add:

```python
            if phase.flow == INTERACTIVE_TESTS_PHASE.flow:
                await _end_marked_tests(request, state_dir, drive)
```

- [ ] Import `stop_dev_server` from `devscene_flow_host.host.dev_server_record`. With no recorded server it does nothing, so the usual pass over a ticked `E` is unchanged.
- [ ] In the module's docstring, end the bullet that opens "A mark at `E` the user set" with: "When the row is passed over, the dev server is stopped, and a tester still out is forgotten."
- [ ] In `devscene-flow-host/tests/test_terminal_tests_server.py`, add one case: two open tests, `E` marked `[-]` and committed through `while_out={1: ...}`, as `test_a_run_that_sends_no_tester_stops_a_cut_sessions_server` marks it. Assert that the action is `done` with no next entry, that one server was started, that `servers.alive()` is `()`, and that only test 1 was sent out.
