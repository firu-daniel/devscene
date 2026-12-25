### Task 8 — Drive the four review rows from a terminal

**Goal:** `devscene-flow-walker run --engine task` and `returned --engine task` go on from the implemented plan through the parity, architecture, code and skeptic reviews with their fixes, and end in `action: done` only once the ledger's `C2f` is resolved, with `next:` naming the first open entry after it.

**Depends on:**

- Task 6: a review row runs with `LoopRequest.terminal`. It raises `AgentsNeeded` or `PromptEdited`, or returns its outcome, `users_files` included.
- Task 7: a fresh drive opens again the ticks no commit holds, up to `C2f`.

**Where this task stops.** The suites over `tests/task_planning_run.py` still expect a typed run to end at `A`. They are Task 9's, which carries them on.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_terminal_task_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `terminal_run.py`: `_TABLES` for the task engine gains `PARITY_REVIEW_PHASE`, `ARCHITECTURE_REVIEW_PHASE`, `BRANCH_REVIEW_PHASE` and `SKEPTIC_REVIEW_PHASE`, in the headless table's order. A review the configuration turns off has its entries at `[-]` and is passed over as in a headless run.
- [ ] `engine_run.py`: whatever still assumes two table rows. A drive that resumes a review row goes straight to the table. `PromptEdited` out of a review row is handled as out of the other two: the prompt is screened and committed alone, and the table runs again in the same call. A review that was under way then starts over whole, since its reviewers read the prompt.
- [ ] Both module docstrings: what a typed task run drives, that it hands off after `C2f`, and that every row after it is the session's.
- [ ] `test_terminal_task_run.py`: its commit wrapper answers `--unit review_item` and `--unit review_plan_file`. New cases, each action as literal lines: the call that commits the last task hands out the architecture reviewer in the same output; the block of each kind of reviewer with heartbeat and prompt; the last fix's return ending in `done` with the next entry; a reviewer's question, a blocker, a fifth failed meta-review, a workflow change, a refused commit and a held push, each as `ask`; each `reason:` a review can stop with.

**Verification:**

- `test_engine_run.py`: a drive with a terminal over all six rows; a resumed review row; an edited prompt while a reviewer is out; parity on and off.
- With every review resolved, `run` hands nothing out and answers `done` with `next: E`, or `next: G` when the interactive tests are off, and an interactive-test review file, a test fix plan and a source file left uncommitted are byte for byte as they were.
- A headless drive's cases in `test_engine_run.py` do not change in this task.
