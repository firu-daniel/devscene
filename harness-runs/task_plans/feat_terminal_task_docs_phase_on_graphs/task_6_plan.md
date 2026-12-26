### Task 6 — Drive the docs phase from the command, after the gates

**Goal:** `devscene-flow-walker run --engine task` and `returned --engine task` go on from the passed gates through the documentation phase, and end in `action: done` with the first open entry after `Dd`.

**Depends on:** Task 5: the `task_docs_survey` row runs with a `TerminalDrive`, raises `AgentsNeeded` or `PromptEdited`, or returns its outcome.

**What the engine already does for this row**, and a test here has to show: a `[-]` or `[x]` at `Dd` is passed over; a `Dd` ticked while the saved walk still stands at a function node counts as open, so the walk is finished; an answer raised at `switched_off` stays in place on a park.

**Where this task stops.** The end-to-end suites over `tests/task_planning_run.py` come with Tasks 7 to 10.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py` (docstring, only where it says how far the task engine is driven)
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (docstring, and code only where a case below shows a gap)
- `devscene-flow-host/tests/test_terminal_task_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `terminal_run.py`: the task engine's `_TABLES` gains `DOCS_SURVEY_PHASE` after `RUN_GATES_PHASE`. The module docstring says that the drive ends once `Dd` is resolved, every row after it being the session's.
- [ ] `engine_run.py`: the paragraphs on a `task` drive with a `terminal` name the docs row, and say that the first open entry then comes after `Dd`. A tick of `Dd` that no commit holds is not taken back, as `G`'s is not: the pass over it finishes the walk, or the setup row commits it with the ledger.
- [ ] `test_terminal_task_run.py`, with `phases.docs` on: the actions as literal lines for the survey, the writer, the reviewer, the reviser and the `INDEX`, their heartbeats and dispatch numbers among them; a passed gate round that goes on to the survey in the same call; each question of the phase (switched off, a refused ledger commit, a held push, the user's own changes) with its `then:`; `stopped` for STOP, the kill switch, PAUSE and three overloaded returns.
- [ ] `test_terminal_task_run.py`: a skipped target, a survey that failed and a refused commit each show as `note:` lines, and the call goes on.
- [ ] The cases there that end in `next: Dd` with the phase on, and the one that leaves a later step's files alone at `Dd`, now end at the documentation phase's own first action or at `Ds`. Change what they expect and nothing else.

**Deviations from plan:**

- `commands/flow_walker.py` is unchanged: its docstring leaves what `run` and `returned` drive to `commands/terminal_run.py`.
- The two existing cases that ended in `next: Dd` plant `phases.docs` off with `Dd` open, so they now end at the phase's question about the switched-off phase, its first action there. Only what they expect changed.
- An answer to a held push is used by the start's check before it is screened, so its archived copy is screened in the next call too. Every row behaves so and this task does not change it; the held-push case states it.

**Verification:**

- With `Dd` at `[-]` or `[x]`, a call after the gates ends in `next: Ds` and hands nothing out. An uncommitted target list, document, statistics file and source file are byte for byte as they were.
- `test_engine_run.py`: a fresh drive at an open `Dd`; a resumed survey and a resumed writer; an edited prompt before the writer, and before the last hand-over; every headless case unchanged.
- No output of a typed run names an agent the call did not hand out.
