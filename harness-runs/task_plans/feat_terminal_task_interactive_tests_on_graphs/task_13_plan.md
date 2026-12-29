### Task 13 — Walk the interactive tests in a typed run

**Goal:** `run_interactive_tests_row` drives the graph `task_interactive_tests` for one call of a run typed in a terminal, from wherever the last call left it, and leaves a server running only while a tester is out or the server is still starting.

**Depends on:** Task 8 `TesterPromptBuilder`, `tester_heartbeat`, `clear_leftovers`, `TesterExecutor`. Task 11 `TestRoundFunctions`. Task 12 the park texts. Task 6 `DevServerStarting`. Task 5 `stop_dev_server`. The nearest existing row is `host/run_gates_run.py`; take `RowRequest` and `RowOutcome` from `host/single_row.py`.

**Where this task stops.** Task 15 calls the row and reads its outcome.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/interactive_tests_run.py` (new)
- `devscene-flow-host/tests/test_interactive_tests_row.py` (new)

**Work:**

- [ ] `run_interactive_tests_row(request, *, call_ends) -> RowOutcome`. Without a `terminal` it is a `ValueError`: a headless run never gets here. The entry, first match: an unanswered park of the flow is `park` with nothing run; a drive that `resumes` the flow continues the saved `Dispatch` or `Call`; an answered function park, and a saved `Call` at `commit_pass`, `commit_open_pass`, `commit_findings`, `tick` or a push node, continue there; anything else starts at `resolve`.
- [ ] A drive that does not resume first publishes what landed (`host/drive_start.py` → `publish_landed`) and takes back ticks that no commit holds, through `reopen_index_ticks`, in the UI-test index and in the last merged index.
- [ ] The agent goes through `TerminalExecutor`, `TerminalSessions` and `terminal.wrap`, and limits, signals and counter through the drive, as in the gates row. Before a prompt is built, `require_screened_prompt` runs. PAUSE waits for a passed test's commit; STOP and the kill switch are heard once an owed return is taken.
- [ ] The end of the call. `AgentsNeeded` holds the step and leaves the server running. `DevServerStarting` holds a wait, becomes `WaitNeeded` and leaves it too. Every other end, an exception included, awaits `stop_dev_server` and narrates its line when something is left. `End` is `handed_off`; `<fixes>` and `<tests_end>` need no telling apart, since the ledger does that. Each `<escalate>` stop and each function park writes its question once, raised by `task_interactive_tests <node>`. The answered pairs of this flow are given to `note_consumed`.
- [ ] The suite, over the real graph with a fake server and a fake tester: every edge of the graph once; each end of a call, and whether the server lives after it; each entry rule; an edited task prompt, which is `PromptEdited`; three overloaded returns, which are the self-pause; and STOP, the kill switch and PAUSE.

**Verification:**

- With no plan, or with every test ticked, no server is started, no tester goes out and `E` is ticked.
- After a park, a halt, a hand-over, the tick of `E` and an exception, no process of the run's is alive.
- Two tests that fail and one that passes give one commit for the pass, right after its return, and one for the findings, after the last return.

**Deviations from plan:**

- A drive that resumes at `test` with no test due does not continue the saved `Dispatch`: it abandons the hand-out and enters as a fresh drive at `resolve`. That is the call killed after it stored a result, which Task 8's note leaves to this row.
- **Assumption:** the stop `branch_gone` has the text of `function_failure_park`, since Task 12 gives it none. Its question says that an answer re-runs the push node, while the walk starts at `resolve`, whose drive publishes first. Reversible: one branch of `_question`.
- **Assumption:** a function node's `Interrupt` with neither an open question nor an answer starts at `resolve`, where the gates row answers `park`. It is left by a call killed before it wrote its question, and `park` would then wait for an answer nobody was asked for. Reversible: one condition in `_entry`.
- "No process of the run's is alive" is shown here with the fake server the plan asks for, not with a real process. Task 21 has the real one.
