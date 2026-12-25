### Task 5 — Prepare the terminal drive for a loop of tasks

**Goal:** Three parts of the terminal drive are made fit for a loop that sends out the same agent for one task after another: a hand-out is refused once any other run moved the walk, an agent's heartbeat can name its task, and the check of an edited task prompt can be used by a second row.

**Depends on:** Task 2, which adds `host/store.py` → `saved_walk_stamp(repo_root, state_dir, branch, flow) -> str | None`, the walk file's SHA-256 and modification time.

**Why the first part.** The saved walk of Task 3's implementer and that of Task 5's are the same bytes. With the digest alone, `returned` would accept Task 3's return for Task 5 after a headless run went on in between.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_record.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_drive.py`
- `devscene-flow-host/src/devscene_flow_host/host/screened_prompt.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_terminal_record.py`
- `devscene-flow-host/tests/test_terminal_drive.py`
- `devscene-flow-host/tests/test_screened_prompt.py` (new)
- `devscene-flow-host/tests/test_terminal_planning.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `terminal_record.py`: `place_digests`' first value becomes `saved_walk_stamp`, for every flow. The record's `walk` field keeps its name, and its docstring says what it holds. `refusal_of` and its texts stay.
- [ ] `terminal_drive.py`: `PendingAgent` gains `heartbeat: str = ""`, and `TerminalExecutor` an optional `heartbeat: Callable[[Dispatch], str]` that fills it. The docs and planning rows pass none.
- [ ] `screened_prompt.py`: `PromptEdited` and its cause move here from `planning_run.py`, with `require_screened_prompt(repo_root, state_dir, branch)`, which raises it when the task prompt on disk is not one the ledger's `screened:` lines hold. `planning_run.py` calls the function, and `engine_run.py` imports the exception from its new home. No behaviour changes.

**Verification:**

- `test_terminal_record.py`: a walk rewritten with the same bytes refuses the hand-out with *"another run went on in between: the saved walk has changed"*; an untouched one does not.
- `test_terminal_drive.py`: an executor with a heartbeat callable registers its text, one without registers `""`.
- `test_screened_prompt.py`: a screened prompt, an edited one, one of two screened versions, a missing prompt.
- `test_terminal_planning.py` and `test_engine_run.py` change only where they import the moved name.
