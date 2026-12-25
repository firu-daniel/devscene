### Task 7 — Open `run` and `returned` to the task engine

**Goal:** `devscene-flow-walker run --engine task` and `returned --engine task` drive a task run's start and planning, print the same four actions a docs catalog run gets, and end in `action: done` with the ledger's next open step.

**Depends on:**

- Task 6: `run_engine` with a terminal on `task`, `table=(PLANNING_PHASE,)`, and `EngineOutcome.next_entry`.
- Task 1: `TerminalDrive.consumed()`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/arguments.py`
- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_drive.py`
- `devscene-flow-host/tests/test_arguments.py`
- `devscene-flow-host/tests/test_terminal_task_run.py` (new)

**Work:**

- [ ] `arguments.py`: `--engine` takes `docs` and `task` for the two verbs; `user_review` is refused with `the 'user_review' engine is not yet run with '<verb>': only 'docs' and 'task' are`.
- [ ] `terminal_run.py`: everything that names the docs engine comes from the invocation's engine, namely the re-entry command, the `then:` commands and the tables. For `task` the drive gets the setup table, `(PLANNING_PHASE,)`, the graphs of those rows and `graph_files` over the whole task table, and no bound observations. `end_drive` is not run for `task`; `commit_run_reports` is, whenever a drive ends in anything but needed agents or a fault.
- [ ] Heartbeats: `PendingAgent` carries the dispatch's `iteration` counter. A task agent's `heartbeat:` is its node's text with that number, `0` where the graph has no counter. A docs agent's stays as it is.
- [ ] Answers: for `task` a call archives exactly `terminal.consumed()`, also when it ends in needed agents. A pair another phase raised, which the session reads later, and one the writer has not answered to yet stay where they are. For `docs` archiving stays as it is.
- [ ] Endings for `task`: `action: done` with `next: <entry>`, the line left out when no entry is open, and no `summary:`; `unsafe` names the task prompt as the file to edit; an answer `stop` to changed graphs is `action: stopped`, `reason: graph-change`, with the outcome's detail as a `note:`, where the docs route's fault stays. Update both docstrings.

**Verification:**

- `test_arguments.py`: `task` parses for both verbs, and the new refusal text.
- `test_terminal_task_run.py`, each action as literal lines: the first `run` handing out the screen's reviewer; the writer; the three gates in one `action: dispatch`, numbered in order; `done` with `next: A`; a run whose planning is finished answering `done` with its first open step and handing out nothing once the prompt is screened; every `stopped` reason a task run can have; a writer's questions asked, answered and gone on from.
- A pair raised by `Phase B review questions` is still at the top level after `done`; the writer's answered pair is under `answered/` only once that writer returned.
- `cli/templates/scripts/flow-walker.sh` is not run here: Task 12 covers it.
