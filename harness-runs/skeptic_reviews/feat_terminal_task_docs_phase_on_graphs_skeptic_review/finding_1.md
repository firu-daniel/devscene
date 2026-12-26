### 1. A tick the user sets at `Dd` does not end the documentation phase: another writer goes out and its document is left uncommitted

**File:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (`_resolved`) — "walker, worktree, state_dir, branch, DOCS_ENTRY, call_is_open=True"
**Class:** Wrong behaviour
**Failure:** If the user ticks `Dd` after a STOP, or while a question of the phase is open, and types the command again, then the run sends out the writer of the next document, drops that writer's return and hands over at `Ds` with the document changed and uncommitted.

`docs/cli.md` (`## 5. The wrapper-script contract`, **A task run typed in a terminal.**) promises: "A tick you set at the ledger entry `Dd` counts as the phase being done: the run commits it and writes no further document." `docs/flow-graph-walker.md` → `### A task run's documentation phase typed in a terminal` says the same: "a tick the user sets there by hand has the phase taken as done". The code keeps this promise only when the saved walk stands at an agent.

**Why it happens.**

- `_function_row_resolved` treats the row as open, whatever `Dd`'s mark, while the saved walk is a `Call` at any function node, or an `Interrupt` that resumes at one. The rule exists for a run cut between marking `Dd` and leaving the node. Only `tick`, `switched_off`, and `commit` / `land` with an empty survey mark `Dd`, but the rule also covers `next`, `save`, `close` and `finish`.
- `switched_off` only ever marks `Dd` as `[-]` (`host/docs_phase_off.py` → `DocsPhaseOff._settle`, through `skip_docs_phase`). An `[x]` found while the walk stands there is the user's. With `phases.docs` back at `true`, `_settle` answers `PHASE_ON_OUTCOME` and the graph goes on to `check`, `next` and the next writer.
- After a STOP the walk often stands at a function node, for example at `save` once a reviewer has returned. After a question about the user's own changes, or about the switched-off phase, it always does.
- So the row runs and hands out the next writer. The walk is then saved at a `Dispatch`, which the same check reads as resolved. The `returned` call therefore passes over the row, and the writer's answer is never taken.

A headless drive does not lose the return, because it runs the row to its end in one process. The loss is new with this branch.

**Proof.** Probes over the suite's own planted run (`tests/test_terminal_docs_phase_users_changes.py` → `_planted`, `_drive`), run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<probe>.py`. The survey lists `guide` and `setup`; `- [ ] Dd.` is changed to `- [x] Dd.` in the ledger before the command is typed again:

| The phase stopped at | Agents after the tick | `git status` at the end |
|---|---|---|
| STOP while the writer of `guide` is out | none | `?? docs/guide.md` |
| STOP while the reviewer of `guide` is out | `write-setup` | ` M docs/setup.md` |
| a question about the user's change of `docs/setup.md`, taken back and answered | the answer's screen, `write-setup` | ` M docs/setup.md` |
| the question about the switched-off phase, `phases.docs` set back to `true`, answered | the answer's screen, `write-setup` | ` M docs/setup.md` |

All four end in `action: done`, `next: Ds`. The last row was measured with every other node's rule patched as step 1 below has it and `switched_off` keeping the row open, which is its present answer. The existing case `tests/test_engine_run.py` → `test_a_dd_ticked_on_disk_alone_stays_and_the_setup_row_commits_it` has no walk saved at a function node, so it does not show this.

The rule of step 1 was then patched in memory and driven over four cases, each ending in `next: Ds` with no docs agent after the mark: the STOP while the reviewer is out with `Dd` at `[x]`; the switched-off question with `phases.docs` set back to `true` and with it left `false`, each with `Dd` at `[x]`; and that question with `phases.docs` set back to `true` and `Dd` at `[-]`, which still runs the row.

**Fix:** make the code do what the documentation says, in a typed drive only. A headless drive must not change.

1. In `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`:
   - Give `_resolved` a keyword argument `typed: bool`, and pass `typed=request.terminal is not None` from `_run_table`.
   - In its `DOCS_SURVEY_PHASE` branch, when `typed` is true and the ledger's `Dd` is `[x]` or `[-]`, a saved `Call`, or an `Interrupt` resuming at its own function node, keeps the row open only when that step can have set that mark itself. Decide it by the saved node's `FunctionNode.function`:
     - `TICK_DOCS_SURVEY` (`host/docs_survey_step.py`): the row stays open.
     - `SETTLE_DOCS_PHASE_OFF` (`host/docs_survey_step.py`): the row stays open only when `Dd` is `[-]`, the one mark that function makes. At `[x]` the row is resolved.
     - `COMMIT_DOCS_TARGETS`: the row stays open only when the target list on disk (`records/branch_artifacts.py` → `DOCS_TARGETS`, read with `records/docs_targets.py` → `docs_list_text`) parses with `parse_docs_targets(…, run=TASK_RUN)` to `NothingToDocument`. A missing list, or one that is a `RecordError`, does not keep it open.
     - Any other function: the row is resolved.
   - With `typed` false, keep the present answer.
   - In the module docstring, change two places to say that a typed drive finishes the docs-survey row's walk only at a node that can have set `Dd`'s mark itself, and passes over the row at any other:
     - step 6, the sentence that lists the docs-survey row among those "unresolved on a saved `Call` too";
     - the `task` drive's paragraph, the sentence that opens "The docs row finishes a walk still saved at a function node".

2. In `docs/cli.md`, replace the bullet that opens "A tick you set at the ledger entry `Dd` counts as the phase being done" with:

   ```markdown
       - A tick you set at the ledger entry `Dd` counts as the phase being done: the run commits it and writes no further document. A document that was being worked on stays on disk as it is, uncommitted.
   ```

3. Tests:
   - `devscene-flow-host/tests/test_terminal_docs_phase_users_changes.py`: add three cases, and name the behaviour in the file's header. In each, set the tick `[x]` at `Dd`, go on, and assert `next: Ds`, no docs agent after the tick, no `docs:` commit, and `docs/setup.md` as `HEAD` has it:
     - a STOP while the first reviewer is out;
     - an open question about the user's own change;
     - an open question about the switched-off phase, with `phases.docs` set back to `true` before the answer.
   - `devscene-flow-host/tests/test_engine_run.py`: keep `test_a_typed_drive_finishes_a_walk_saved_at_tick_although_dd_is_ticked` passing. Beside it, add:
     - a typed drive over a walk saved at `next` with `Dd` `[x]`, which passes over the row, and the same walk in a headless drive, which still runs it;
     - a typed drive over a walk saved at `switched_off` with `Dd` `[-]`, which still runs the row.

     In the file's header, the sentence on `Dd` at `[-]` or `[x]` in a typed drive says "a walk saved at `tick` is finished": add these cases to it.
