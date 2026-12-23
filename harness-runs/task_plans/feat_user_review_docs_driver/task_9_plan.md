### Task 9 — Add `run_review_docs_row`, with its re-entry rule

**Goal:** One drive of a user-review round's docs row, sharing the task run's runner, and starting again from the graph's `check` whenever a stopped drive left a saved call.

**Depends on:**

- Task 1: the graph, flow `user_review_docs_survey`, whose nodes are the task graph's.
- Task 5: `DocsSurveyExecutor(…, run=TASK_RUN)`.
- Task 8: `DocsSurveyFunctions(…, run=TASK_RUN, entry=DOCS_ENTRY, leave_clean=False)`.

**Where this task stops.** The engine does not call the row yet: Task 11 adds it to the phase table and calls `run_review_docs_row(request, *, worked_in_this_drive)`.

Why the re-entry rule: `check` is the only node that sees a docs phase switched off or a committed list that cannot be read. A walk continued at a later node would close every target, or tick the entry, where the round must go to the engine session with its list unchanged. Starting at `check` repeats no work: it reads `HEAD`'s list and the disk, and `next` then goes on from the target's progress record.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_docs_flow.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/review_docs_run.py` (new)
- `devscene-flow-host/tests/test_review_docs_run.py` (new)

**Work:**

- [ ] `docs_survey_run.py`: move the body of `run_docs_survey_row` into `run_docs_row(request, *, run: str, entry: str, reentry_command: str, worked_in_this_drive: bool, leave_clean: bool) -> RowOutcome`. It passes `run` to the executor and the functions, `entry` and `leave_clean` to the functions, and the command and the flag to `run_single_row`. A `handed_off` outcome carries `next_entry=entry` while the ledger has that entry open. `run_docs_survey_row(request)` keeps its signature and calls it with `TASK_RUN`, `DOCS_ENTRY`, `REENTRY_COMMANDS[TASK_ENGINE]` and both flags false. Update the docstring.
- [ ] `review_docs_flow.py`: `REVIEW_DOCS_FLOW: Final = "user_review_docs_survey"`, a module that imports nothing from the package, as `host/review_statistics_flow.py` is and for the reason its docstring gives.
- [ ] `review_docs_run.py` → `run_review_docs_row(request, *, worked_in_this_drive)`: the round is `active_review_round`; with none it is a `RecordError` worded by `host/review_observations_run.py` → `NO_ROUND`, and nothing runs. It calls `run_docs_row` with `review_round_run(<round>)`, `REVIEW_DOCS_ENTRY`, `REENTRY_COMMANDS[USER_REVIEW_ENGINE]`, `worked_in_this_drive` and `leave_clean=True`.
- [ ] Before that, the re-entry rule: when `host/single_row.py` → `uncommitted_call` holds with `R5d` for any function node of the graph but `check`, `host/graph_change.py` → `discard_walk` drops this flow's walk alone, and one `D: ` line says the docs phase was stopped before its end and its list is checked again. A saved dispatch already starts from `check`. A park is no saved `Call`, so an answered one re-runs its own node alone. With `R5d` resolved in `HEAD` the saved walk continues where it is.
- [ ] `test_review_docs_run.py`, built as `tests/test_docs_survey_run.py` is, over a list holding a task section: a target written, reviewed and committed in the round's section, `R5d` ticked; a saved call at `next`, at `save` and at `tick` each restarted at `check`, with no second survey and each document committed once; the phase switched off with a call saved at `next` leaves `R5d` open, the list byte for byte and `next_entry` `R5d`, with no session; the same for a committed list that became unreadable; a refused tick parks once and its answer re-runs the tick alone; no active round is the `RecordError`; the STOP line names the user-review command; the first call goes out whatever the time left only with `worked_in_this_drive` false.

**Verification:**

- `tests/test_review_docs_run.py` passes.
- `run_docs_survey_row` hands `run_single_row` what it handed it before: `git diff` of `docs_survey_run.py` shows its values only moved into arguments, `worked_in_this_drive` and the STOP command being that function's own defaults.
