### Task 9 — Add the `run` and `returned` verbs to `devscene-flow-walker`

**Goal:** Give the terminal session its two calls: `run` starts a docs catalog run or takes it up again, and `returned` hands back what the agents returned. Each runs the flow host until the next agent, question or end, and prints one action.

**Depends on:** Task 2 (`TerminalRecordStore`, its `lock()`, `return_file`, and `refusal_of(record, *, step, repo_root, state_dir, branch, reentry_command) -> str | None`, which decides whether a `returned` call may go on), Task 3 (`TerminalDrive`, `AgentsNeeded`, `pending()`), Task 7 (`EngineRequest.terminal`, `end_drive`) and Task 8 (`unsafe_parks`, `questions_to_ask`, `retire_unsafe_parks`, `archive_answered`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/arguments.py`
- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py` (new)
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_terminal_run.py` (new)
- `devscene-flow-host/tests/test_arguments.py`

**Work:**

- [ ] `arguments.py`: `run --engine <engine> --branch <branch> --plugin-dir <dir> --main-repo <dir> --flows <dir>`, and `returned` with the same flags and `--step <token>`, all required. `--engine` takes `docs` alone; `task` and `user_review` are refused as not yet run this way. The four existing verbs, their flags and their refusal texts do not change.
- [ ] `terminal_run.py`, `run`: under the record's lock, clear the record, then, unless the kill switch or STOP is present, retire the unsafe parks and, with a question still open, answer `ask` with nothing driven. Otherwise drive `run_engine` on the `docs` engine with a fresh `TerminalDrive`, no observations file, a scratch directory and run-reports target as the run driver builds them, then `end_drive` with `users_checkout=True`. Whatever the drive ended in, but not on a fault, archive the pairs that were answered when it began.
- [ ] `returned`: under the record's lock, read the record and call `host/terminal_record.py` → `refusal_of` with `REENTRY_COMMANDS`' docs row. A cause it answers is the refusal line, with exit `1` and nothing changed; this module makes no check of its own and hashes no file. On `None`, go on as `run` does after its start.
- [ ] Print one action on stdout, after one `note: <line>` per narrated line, and exit `0`:
  - `action: dispatch`, then per agent `node:`, `agent: <plugin>:<agent>`, `heartbeat:` with the dispatch count, `return_file: <absolute path>`, and `prompt: <<<token>` with the prompt's own lines and `<token>` alone on the last line, the token random per call, so no line of a prompt can end it; then `then: <the returned command>`;
  - `action: ask`, then `question:` and `answer_file:` per open question, as absolute paths; then `then: <the run command>`;
  - `action: stopped`, `reason:` one of `pause`, `undelivered`, `stop`, `kill-switch`, `unfinished`, `unsafe`, then `go_on:` one sentence that names the file to delete or edit by its absolute path, if any, and the command to type (`REENTRY_COMMANDS`); `unsafe` also has its `question:` lines;
  - `action: done`, then `summary: <path>` when `HEAD` holds the run's section.
  A `then:` command is the called `flow-walker.sh`, found beside `--flows`, with every value quoted for a shell and no `$`.
- [ ] `flow_walker.py` hands the two verbs over and keeps its status scheme: `0` an action, `1` a refusal, `2` a fault, one `flow-walker: <cause>` line. A call that finds the lock held is a refusal. Update its docstring, which says that the walk is reached only through the three step-mode entry points: that stays the rule for the four other verbs.

**Verification:**

- `test_terminal_run.py`, over the planted repository of the docs drive suites, each action asserted as literal lines: the first `run` handing out the screen's reviewer; a full pass to `done`; every `stopped` reason; a held push asked, answered and gone on from; an unsafe checklist, unchanged and then edited; a missing checklist as exit `2`; a stale step, a missing return file and a changed walk as exit `1` with every file unchanged; two calls at once; and a prompt containing `action: done`, which stays inside its block.
- `test_arguments.py`: each new refusal, and the old ones unchanged.

**Deviations from plan:**

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`, not a listed target: `_graph` and `_remove_scratch` are now `phase_graph` and `remove_scratch`, so `terminal_run.py` uses them instead of a copy. Nothing else in it changes.
- `then:` commands leave out `--flows` and `--main-repo`: Task 12's `flow-walker.sh` appends both from where it stands. A caller of `main` without that script, as Task 10's stand-in is, adds them itself.
- **Assumption:** a value with a `$` in any flag of the two verbs is a usage refusal, since a quoted `then:` command would otherwise hold one; reversible, one check in `arguments.py`.
- **Assumption:** the drive is given no `HARNESS_JOB_DEADLINE_EPOCH`, since the plan lists no `budget` reason and only a GitHub job has a deadline; reversible, one filter in `terminal_run.py`.
- **Assumption:** the run driver's drive-end commit of the run reports record is not made, since no agent of a docs run adds to that record; a record another run left uncommitted stays as it is. Reversible, one call.
- **Assumption:** `note:` lines carry no phase prefix, `summary:` is an absolute path, and the screen's heartbeat, which no headless drive prints, says `iter 0`; reversible, texts only.
- *Two calls at once* is tested with the lock held by the test's own process, not by a second process.
