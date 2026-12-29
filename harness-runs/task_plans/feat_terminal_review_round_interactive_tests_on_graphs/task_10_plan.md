### Task 10 — Print a round's tests, its fixes' list and its report

**Goal:** `flow-walker.sh run` and `returned` with `--engine user_review` print the testers, waits and questions of the interactive tests, name the list the session has to have fixed, leave no older server of the run behind, and tell the user at the round's end what stayed blocked.

**Depends on:**

- Task 9: the engine's outcome is `handed_off` with `next_entry` `R4` exactly when a failed test round's findings wait.
- Task 2: `read_review_test_round(repo_root, state_dir, branch, review_round).fixing`, the repo-relative list.
- Task 4: `report_lines(repo_root, state_dir, branch, review_round) -> tuple[str, ...]`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`
- `devscene-flow-host/tests/test_terminal_review_round.py`

**Work:**

- [ ] `action: done` with `next: R4` gains a third line, `findings: <absolute path of the merged list>`. The round is `ledgers_round`'s. A hand-over with no open list is a fault with one line. No other action has the line.
- [ ] A `run --engine user_review` calls `stop_dev_server` before anything else, as a task `run` does: also with STOP present, with a question open and with `R4` resolved. Its line, if any, is a `note:`. A `returned` never does, since its tester or its wait still uses the server.
- [ ] A call that hands off with no entry open adds `report_lines` of the ledger's round to its `note:` lines, a later `run` of the finished round included. An error reading them is one `note:` line and changes nothing else.
- [ ] Both docstrings: what the calls drive between the update and the gates, the one kind of hand-over and its new line, which starts stop a server, and the report.
- [ ] `test_terminal_review_round.py`: a tester's block with heartbeat and prompt; the call that commits a pass and hands out the next tester; the hand-over's three lines, the same again when `run` is typed with fixes open, and the `run` after the last fix, which starts the next test round; the wait for a server; the server a cut session left, stopped by `run`; the notes at the round's end. The cases that ended in a bare `next: R4` or ticked `R4` for the session are changed to these.

**Verification:**

- The `run` typed while fixes are open starts no server and no tester and commits nothing.
- What `docs` and `task` calls print has no change in the code that builds it.
