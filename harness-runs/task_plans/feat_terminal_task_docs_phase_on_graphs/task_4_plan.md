### Task 4 — Guard the user's files and the task prompt in the docs phase

**Goal:** Two wrappers exist for a typed run's docs row. One stops a function node before it touches a change of the user's. The other lets no agent out over a task prompt that was not screened.

**Depends on:** Task 3, whose `docs_phase_changes(repo_root, state_dir, branch, *, run)` answers `target_list`, `documents` and `records`, each a tuple of the user's changed paths.

**Where this task stops.** Task 5 puts both wrappers into the row. A headless run never builds them.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_docs_phase.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/users_changes.py`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_run.py`
- `devscene-flow-host/tests/test_terminal_docs_phase.py` (new)

**Work:**

- [ ] `GuardedDocsFunctions`, a `FunctionHost` around `DocsSurveyFunctions` (`host/docs_survey_step.py`). Before the inner function runs it asks for the user's changes and, when there are any, answers `Failed("agent", …)` with the inner function not run. Each of these nodes routes `error` to `<ask>` and resumes at itself, so the run asks, nothing was touched, and the answer has the files checked again. What it looks at, by function:
  - `check_docs_survey` and `commit_docs_targets`: the list alone. `check_docs_survey` is not guarded while `phases.docs` is not `true`, since it then touches nothing;
  - `next_docs_target`, `commit_docs_document` and `close_docs_target`: all three;
  - `finish_docs_list`: the list and the records;
  - `settle_docs_phase_off` and `tick_docs_survey`: nothing, since they commit the ledger alone.
- [ ] The refusal uses the words a docs catalog run uses, `USERS_CHANGES_CAUSE` and `NOT_CHECKED_CAUSE`. Move both constants from `host/catalog_run.py` to `host/users_changes.py`, and import them in both places. An error of the check is `NOT_CHECKED_CAUSE`. Machine paths are taken out of both.
- [ ] `ScreenedExecutor`, a `graphscene.Executor` around the row's executor. When the drive owes no return for the dispatch's node (`TerminalDrive.owed_return`), it calls `host/screened_prompt.py` → `require_screened_prompt` first and lets `PromptEdited` pass. It stands outside `DocsDocumentsExecutor`, so the progress record does not say an agent is out when none went.

**Verification:**

- `test_terminal_docs_phase.py`, over an inner host that records its calls: for each function, a change of each kind it looks at refuses and the inner one did not run; a change it does not look at lets it run; the paths and the whole sentence are asserted.
- A list at `HEAD` that does not parse lets `check_docs_survey` run, so the phase ends as it does headless.
- The executor: an edited prompt raises before the inner one runs and leaves the progress record's bytes as they were; an owed return is taken although the prompt was edited; an attempt repeated in the same call is screened again.
