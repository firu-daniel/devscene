### Task 16 — Hand a failed round's fixes to the session

**Goal:** `flow-walker.sh run` and `returned` print the testers, the waits and the questions of the interactive tests. After a failed round they print where its findings are, so that the session can fix them. A new `run` never leaves an older server of the run behind.

**Depends on:** Task 15: the engine's outcome is `handed_off` with `next_entry` `E` exactly when a failed round's findings wait. Task 3: `read_test_round(...).fixing` names their index. Task 5: `stop_dev_server` never raises, does nothing without a record, and answers a line when something is left.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_terminal_task_run.py`

**Work:**

- [ ] `action: done` with `next: E` gains a third line, `findings: <absolute path of the round's merged index>`. No other `next:` has one.
- [ ] A `run --engine task` calls `stop_dev_server` before anything else it does, so also when STOP is present, when it answers `ask` with nothing driven, and when `E` is resolved. Its line, if any, is a `note:`. A `returned` never does: its tester's server is still in use.
- [ ] `action: wait` for a server that is still starting: `waiting_for:` carries `DevServerStarting`'s line.
- [ ] Both docstrings: what the calls drive between the reviews and the gates, the one hand-over and its new line, and which starts stop a server. `flow_walker.py`'s text on the hand-over at a task run's open `E` says what is handed over.
- [ ] `test_terminal_task_run.py`: a tester's block, with its heartbeat and prompt; the call that commits a pass and hands out the next tester; the hand-over's three lines; the `run` after the last fix, which starts round 2; the wait; each of the four questions of the tests; and the pass of the last test, whose call goes on to the gates. The cases that ended in a bare `next: E` are changed to these. `_HASHED_FLOWS` gains `task_interactive_tests` between `task_skeptic_review` and `task_run_gates`, since the new row is part of the engine's digest.

**Verification:**

- `run` typed again while fixes are open prints the same three lines, starts nothing and commits nothing.
- With a question open, `run` stops a server a cut session left and then prints the question.
- `docs` and `user_review` calls print what they did.

**Deviations from plan:**

- **Assumption:** a hand-over at `E` with no open finding is a fault with one line, not a `next: E` without `findings:`. The engine never ends so. Reversible: one condition in `_done`.
- Evidence downgrade: "`docs` and `user_review` calls print what they did" rests on reading: the stop is made only on the `task` engine and `findings:` is printed only for `E`. Their suites were not run, since this task does not edit them: deferred to the Run gates phase.
- Evidence downgrade: that a `run` stops a server is proven with the suite's fake of `stop_dev_server`. Task 21 proves it with a real one.
