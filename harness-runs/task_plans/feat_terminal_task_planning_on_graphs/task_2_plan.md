### Task 2 — Run the task engine's setup row in a terminal

**Goal:** Make the `task_setup` row right for a session typed in a terminal: it leaves the interactive-test entry open, and it says which answered questions it used.

**Where this task stops.** `run_setup` already stops for the screen's reviewer and goes on with its return when `SetupRequest.terminal` is set. This task changes what differs for the `task` engine. The engine passes the terminal in Task 6.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/tests/test_setup_functions.py`
- `devscene-flow-host/tests/test_terminal_rows.py`

**Work:**

- [ ] `SetupFunctions` takes `skips_interactive_tests: bool = True`. `write_ledger` calls `skip_interactive_tests` only when it is true. `run_setup` passes `request.terminal is None`. A mark a headless run already set to `[-]` stays, and so does its `remote-skipped: qa`.
- [ ] `run_setup`, with a `terminal` and only when a walk ran, also counts as `consumed` every answered pair whose origin starts with `screen_calls.SCREEN_ORIGIN`: the screen has run again, so such an answer has nothing left to do. Without a terminal `consumed` stays as it is, because the run driver prints it.
- [ ] Update both docstrings: *"every drive is headless"* is no longer true, and the `consumed` rule has the terminal's addition.

**Verification:**

- `test_setup_functions.py`: with the flag false and `phases.qa` on, the new ledger has `E` `[ ]` and `remote-skipped: none`; with it true, the existing expectations hold; a ledger that already has `E` `[-]` is unchanged either way.
- `test_terminal_rows.py`, over the real `task_setup` graph: the row hands out the reviewer with the prompt a headless drive sends, passes on its return, and leaves `P0` `[x]` with the prompt's `screened:` line; a prompt edited while its reviewer is out is screened again; an answered screen halt is in `consumed`.

**Deviations from plan:**

- `host/ledger_skips.py` is not a target, but its docstring also said that every drive is headless. That clause is removed; no code there changed.
