### Task 2 — Record what a typed run's agents did

**Goal:** `TerminalSessions` adds to the observations what `NodeSessions` adds for the same event, as far as a typed run can know it, and never twice for one return.

**Depends on:** Task 1, whose `Observations` keeps a typed drive between calls and offers:

- `hand_out(node, agent) -> int`, which puts a session in the table as `running` under a number that is unique in the drive and counted on across calls; a node with a session still running keeps that one;
- `running_session(node) -> int | None`, the number of the session the node has out, also when an earlier call handed it out;
- `abandon_sessions()`, which ends the rows still `running` as `abandoned`.

**Why not `Launch.seq`.** It is the dispatch counter's number, and the planning row and every loop row set that counter back to 0 when they start. One typed drive crosses several of these rows, so the same number comes back for another agent.

**What a typed run cannot know:** a session's duration, its cost and its refused tool calls. The row shows `-` for the first two, and there is no refused-calls entry.

**Where this task stops.** The object passed in is still unbound in every typed run until Task 8 binds it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_drive.py`
- `devscene-flow-host/tests/test_terminal_drive.py`

**Work:**

- [ ] `node_sessions.py`: move the observations of one launch out of `_observe` into a method both classes call. It takes the launch, the number shown and the return document. It covers the stale items of `PLAN_WRITER`, a failed attempt that is tried again, a session that ended in error, and an undelivered dispatch below the limit. Narration, refused calls and run reports stay where they are. What a headless drive writes does not change by a byte.
- [ ] `terminal_drive.py`: for a fresh `Launch`, `TerminalSessions.record` ends the agent's row with `Observations.session_ended`, as `<number> <node> <agent> <attempt>/<max> <outcome> - -`, and then calls that method with the same number as the number shown. `<number>` is `running_session(node)`; with none running, as after a record that could not be read, it is what `hand_out` gives at that moment, so the return still gets a row of its own. A replayed launch adds nothing, as it reports nothing today.
- [ ] `terminal_drive.py`: `TerminalDrive.note_started(observations)` calls `hand_out` for each agent of `pending()`. Task 8 calls it once a call has ended in `AgentsNeeded`. The dispatch number stays in the heartbeat and in the attempt lines, which keep `Launch.seq`; no row is found by it.
- [ ] The module docstring's *"Observations, which `NodeSessions` writes: none is added here"* goes, and the rule says what is added, when, and what stays unknown.

**Verification:**

- `test_terminal_drive.py`, over a bound `Observations`: a hand-out and its return in two calls give one ended row; three attempts of which two failed give the two entries a headless run has and one row per attempt; an undelivered set, a final error and a plan writer's stale items give their entries once.
- One drive that hands out agents, has `FileDispatchCounter.reset` called, and hands out others whose `Launch.seq` starts at 1 again: every agent has one row, ended by its own return, and no earlier row changes. The same with two agents out at once, one of which returns first: the other stays among the running ones.
- The same return replayed in a third and a fourth call adds nothing.
- In `node_sessions.py` the moved lines keep their order, categories, problems, evidence and cost texts, and the order of the calls in `_observe` is as before.
