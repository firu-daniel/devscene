### Task 3 — Hand agents out to a session and replay their results

**Goal:** Build `TerminalDrive`, the one object that makes a GraphScene run stop when it needs an agent and go on, in a later process, with that agent's return, under the same attempt, overload, STOP and PAUSE rules as a headless run.

**Depends on:** Task 1, whose `judge_agent_result(text, contract, cwd)` returns `result`, `return_document` and `reply`; and Task 2, whose `TerminalRecord`, `HandOut`, `StoredResult`, `TerminalRecordStore`, `return_file` and `place_digests(repo_root, state_dir, branch, flow)` it uses.

**Where this task stops.** It does not change a row or the engine. Task 4 makes the rows pass a `TerminalDrive` in, and Task 7 the engine.

**Why results are replayed.** GraphScene keeps a node's attempts and the overload count in memory for one `start_run` / `continue_run` call. A step's earlier results are therefore given back in order at the next call, so GraphScene counts them again itself and no rule is copied.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_drive.py` (new)
- `devscene-flow-host/tests/test_terminal_drive.py` (new)

**Work:**

- [ ] `TerminalExecutor(contracts, prompt_builder, usage_sink, cwd, drive)`, the counterpart of `ClaudeExecutor`. With the node's return file present, it judges the file's text, records one `SessionUsage` in the sink (`stream` one `{"type":"result","result":<reply>}` JSON line, so `session_stream.reply_text` reads it; no session id, cost or tokens), removes the file and returns the result. Without it, it builds the prompt, registers `(node, agent, prompt)` with the drive, gives way to the event loop once so that every member started with it registers too, then raises `AgentsNeeded`. A dispatch with no contract, and a builder returning a blank prompt, raise as in `ClaudeExecutor`.
- [ ] `TerminalDrive.wrap(executor)`, put outside a row's whole executor. For a dispatch it first returns the node's stored results in order. After them it runs the inner executor and stores the result before returning it. A step is over once GraphScene has settled every handed-out node: a `Completed`, an `agent` failure, or an `infra` failure on the last attempt, read from the `Launch` rows. The next dispatch then starts a new step with nothing stored. A fresh `undelivered` result waits `run_control.backoff_seconds()` before it is returned, except when it is the one that reaches `UNDELIVERED_LIMIT`.
- [ ] The wrappers a row needs around its own parts. `limits(limits)`: the same limits with no backoff, so a replayed failure never waits. `signals(inner)`: STOP and PAUSE are not asked while a stored result or a return is still to be taken, and are the inner signals' from then on, so an agent's answer is kept before a STOP is honoured, as in a headless run. `counter(inner)`: a dispatch already counted when it was handed out is not counted again.
- [ ] `TerminalSessions`, a `NodeSessions` subclass a row builds in its place. It keeps `return_document`, `launch_result` and `exhausted_attempts` as the parent does, narrates a failed attempt that will be tried again as one line, writes no stream, manifest or log file, and starts no formatter. A replayed `Launch` restores its state and narrates nothing. `drive.narrate` drops the lines a row repeats while it runs again towards an answer it already announced.
- [ ] `resumes(flow) -> bool`, `row_state() -> Mapping[str, object]` and `hold(flow, state, *, checklist: str | None)`, the last writing the record with a new `step`, the given `checklist` digest and the walk's and the progress file's digests as `place_digests` gives them, for the row to call when `AgentsNeeded` passes it. `hold` also sets the record's `users_paths`, at every hand-out and anew each time: the paths `records/git_tracked.py` → `uncommitted_changes(repo_root)` gives at that moment, before the command prints the agents. It takes them itself, so no row passes them. Task 5 reads the field when the agents' returns are taken, and puts none of those paths back. Before hand-out, a return file left at the node's path is removed. `pending()` gives the registered `(node, agent, prompt)` items in set order for the command to print.

**Verification:**

- `test_terminal_drive.py` drives a small planted graph through `start_run` and `continue_run` with a new `TerminalDrive` per call, as separate processes would:
  - one agent, answered, moves the walk on, and its prompt equals the prompt builder's text;
  - two unreadable returns then a good one succeed, a third unreadable one is recorded as `error` with the detail GraphScene words for three attempts, and each hand-out repeats the same prompt;
  - three overload returns end in `Halt("undelivered")`; `PD_BACKOFF_SECS` is `0` in every case;
  - a STOP or a PAUSE placed while the agent is out is honoured only after its answer is recorded;
  - the same node asked for twice in a row by two steps, with no other agent between, does not see the first step's result;
  - the dispatch counter rises by one per hand-out and not on the answering call.
- A planted round of three gates is handed out in one call. One bad return and two good ones hand out only the bad gate again, and the round then closes with all three verdicts.
- `users_paths`, over a planted repository with one commit: with an edited tracked file and an untracked one there at the first hand-out, the record on disk names exactly those two; with a third file added before the second hand-out, the new record names all three; with a clean tree, it is `()`.
- No case starts an agent or a script; `git`, which `hold` reads the uncommitted paths through, is the only process.

**Deviations from plan:**

- The plan starts a new step at the next dispatch once every handed-out node is settled. Implemented at the next set GraphScene clears, which `signals` sees by its STOP check. A set larger than `max_concurrent_dispatches` starts its last members after the first ones settle; a new step there would drop the first members' results and hand them out again without end. For a set within the limit the two are the same. A row must therefore always pass its signals through `drive.signals`.
- The plan has `TerminalExecutor` take any return file that is present. Implemented for a file whose return the record says is owed, so a file left from an earlier run is not taken for a fresh hand-out.
- **Assumption:** `TerminalDrive(repo_root, state_dir, branch, *, narrate)` takes the line sink once, and rows are given `drive.narrate` through the command's narrator; reversible, since only Task 9 builds a drive.
- **Assumption:** `TerminalSessions` writes no observation and no run report, and takes no `run_reports`; reversible, since a docs run keeps no observations file and none of its agents reports.
- **Assumption:** the attempt lines of `exhausted_attempts` carry the dispatch count (`#1`), where `NodeSessions` has its stream number; reversible, a text only.
- That a fresh `undelivered` result waits, except the one that reaches the limit, is checked by reading only: the plan sets `PD_BACKOFF_SECS` to `0` in every case.
