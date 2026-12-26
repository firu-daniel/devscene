### Task 9 — Open `run` and `returned` to a user-review round

**Goal:** `devscene-flow-walker run` and `returned` with `--engine user_review` drive a round up to its committed fix plan and print the one action the session carries out.

**Depends on:**

- Task 7: `run_engine` with a terminal on `user_review`, whose `handed_off` outcome carries `next_entry`, `None` when no entry is open, and `already_finished`.
- Task 8: `end_call(…, engine=…)`.

**Where this task stops.** The third verb, `observations`, is Task 10. No end-of-run check runs for a round.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/arguments.py`
- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/records/run_reports.py`
- `devscene-flow-host/tests/test_arguments.py`
- `devscene-flow-host/tests/test_terminal_review_round.py` (new)

**Work:**

- [ ] `arguments.py` takes `--engine user_review` for both verbs. An engine outside `ENGINES` keeps its refusal, and the *not yet run* refusal goes.
- [ ] `terminal_run.py`: a `user_review` drive binds its observations as a task drive does, with that engine's closing label, notes the agents it starts, ends the call through `end_call`, commits the run reports, and archives exactly `TerminalDrive.consumed()`, so that a pair a later phase raised stays for the session. It never calls `end_drive`, also when no entry is open.
- [ ] The actions: the heartbeat is the graph node's with its iteration; `graph-change` is a `stopped` reason here too; `done` prints `next: <entry>`, `R3` after a fresh plan, or, with none open, `summary:` when `HEAD` holds the round's section.
- [ ] `unsafe`: the screen covers several files in a round. `go_on:` names each file whose park is open, read from the park's `Screened file:` line, whose form is `cli/templates/scripts/prompt-injection-screen.sh`'s. A park without that line names the round's review file.
- [ ] `records/run_reports.py` gains `REVIEW_ROUND_HEADING`, `## User-review round {number}`; Task 17 has the run report package import it. The number is the active round's. Update the docstrings of all three modules.

**Verification:**

- `test_arguments.py`: the three engines for both verbs, and an unknown one.
- `test_terminal_review_round.py`, through the command's `main`: the first `run` hands out the reviewer, the next calls the writer and the gate; `done` with `next: R3`; a round with no findings, the same; a round already planned, `done` in one call with its first open entry; a finished round, `done` with its `summary:` and the note that it was already finished.
- The same suite, for what is asked and what stops: a missing review file and a modified source file are asked and go on once answered; an unsafe review file and an unsafe task prompt are each `stopped` naming that file; a graph change answered `stop`; STOP, PAUSE and the kill switch name their file; three overloaded returns are `undelivered`.
- An answered question of the fixes phase, left by a headless run, is still at the top level after the call.
- Without an agent CLI on `PATH` every case still passes: the command starts no session.
