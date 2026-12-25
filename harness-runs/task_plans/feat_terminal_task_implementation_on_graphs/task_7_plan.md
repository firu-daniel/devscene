### Task 7 — Drive the implementation row from a terminal

**Goal:** `devscene-flow-walker run --engine task` and `returned --engine task` go on from the committed plan through every task, and end in `action: done` only once the ledger's `A` is ticked, with `next:` naming the first open entry after it.

**Depends on:**

- Task 6: `LoopRequest.terminal`. The row raises `AgentsNeeded` or `PromptEdited`, or returns its outcome.
- Task 5: `PendingAgent.heartbeat`, `""` where the row sets none.
- Task 3: `reopen_uncommitted_tick` takes the entries to judge, `IMPLEMENTATION_ENTRY` among them.

**Where this task stops.** The suites that drive a typed run's planning end to end over `tests/task_planning_run.py` still expect it to end at the committed plan. They are Task 8's, which carries them on.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_terminal_task_run.py`

**Work:**

- [ ] `terminal_run.py`: `_TABLES` for the task engine is `(PLANNING_PHASE, IMPLEMENTATION_PHASE)`. An agent's `heartbeat:` is `PendingAgent.heartbeat` when it is set, followed by its number, else what it is today.
- [ ] `engine_run.py`: the loop row's adapter passes `request.terminal`. `PromptEdited` out of either row is handled as today: the step is abandoned, the setup row screens and commits the prompt alone, and the table runs again in the same call. A drive that `resumes` the implementation row goes straight to the table.
- [ ] `engine_run.py`: on a fresh `task` drive with a `terminal` and a ledger, `reopen_uncommitted_tick` is called for `A` alone before the graph-change gate, since the gate and the setup row commit the ledger as it is on disk. A later entry's uncommitted tick is left as it is.
- [ ] Both module docstrings: what a typed task run drives, where it hands off, and that every row after `A` is the session's.
- [ ] `test_terminal_task_run.py`: the planted plan gets a readiness list, and its commit wrapper answers `--unit task`. New cases, each action as literal lines: the call that commits the plan hands out Task 1 in the same output; the implementer's block with its heartbeat and prompt; the last task's return ending in `done` with the next entry; a blocker asked and answered; a workflow park point's question; a run whose tasks are all committed handing out nothing; every `reason:` an implementation can stop with.

**Verification:**

- `test_engine_run.py`: the drive with a terminal over both rows; a resumed implementation row; an edited prompt; an `A` ticked on disk only, committed as `chore: Flow progress A for <branch>`; a later entry ticked on disk only, left alone with no commit.
- With every task ticked and `A` resolved, a review index and a findings file that a later step left uncommitted are byte for byte as they were after `run`.
- A headless drive's cases in `test_engine_run.py` do not change.

**Deviations from plan:**

- The plan asks that a later entry ticked on disk only is left alone with no commit. The tick is left alone, but the setup row's `commit_ledger` runs on every fresh drive and takes the ledger as it is on disk, so the tick lands in a `chore: Add flow-progress ledger for <branch>` commit. No `Flow progress` commit is made for it. `test_a_later_entry_ticked_on_disk_alone_stays_ticked` asserts this. Changing it means changing the setup row, which is outside this task's targets.
