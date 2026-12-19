### Task 12 — Run the whole docs phase as the driver's docs row

**Goal:** Connect the new parts to the `task_docs_survey` row, so a committed list with targets goes on to its documents instead of to the engine session.

**Depends on:**

- Task 2, the graph: `check` → `open` → `next`; `commit` and `land` answer `committed` for a list with targets and `nothing` for an empty survey, whose commit carries the `Dd` tick and which ends the walk.
- Task 5: `DocsSection.follows_another`, true when another run's section stands before this run's.
- Task 8: `put_back(repo_root, rel)`.
- Task 9: `DocsDocumentsState()`, `DocsDocumentsPromptBuilder(graph, plugin_dir=, state=, progress=, state_dir=)`, `DocsDocumentsExecutor(inner, graph=, documents=, state=, progress=, repo_root=, main_repo=, state_dir=, home=, narrate=, observations=)`.
- Task 10: `NextDocsTarget(...).run()` for `next_docs_target`. Task 11: `DocsDocumentCommits(...)` with `save()`, `close()`, `finish()` for `commit_docs_document`, `close_docs_target`, `finish_docs_list`. Follow the landed names where they differ.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (docstring)
- `devscene-flow-host/tests/test_docs_survey_step.py`, `test_docs_survey_dispatch.py`, `test_docs_survey_run.py`, and `core_agreement.py` with `test_core_agreement.py` (all under `devscene-flow-host/tests/`)

**Work:**

- [ ] `docs_survey_step.py` → `check`: `HEAD`'s list with this run's targets is `open`. It stays `listed`, for the engine session, when the section does not parse or `follows_another`, logging which: the rules for what changed since an earlier survey are the engine session's. Every other answer is unchanged.
- [ ] `docs_survey_step.py` → `commit`: a landed list with targets is `committed`, a landed empty survey `nothing`. Add the four new functions to `DOCS_SURVEY_FUNCTIONS` and hand each call to `NextDocsTarget` or `DocsDocumentCommits`. Replace `_restore_committed` with `put_back`.
- [ ] `docs_survey_dispatch.py`: the survey's builder reads the `survey` node's block alone. `docs_survey_run.py`: one `ClaudeExecutor` whose prompt builder and wrapping executor choose by node, the survey's for `survey` and Task 9's for the other four. One progress store and one documents state are shared by the functions, the builder and the executor. `next_entry` is still `Dd` whenever the ledger has it open after the walk.
- [ ] Correct what the modules say of themselves: `docs_survey_run.py`, `docs_survey_step.py`, and steps 6 and 7 of `engine_run.py`, where the row hands off at `Dd` only for a list the engine session must continue or a docs phase found off. In `core_agreement.py`, name the new commit functions among those that owe no park.
- [ ] Tests. `test_docs_survey_step.py`: `open`, both `listed` cases, `nothing` after an empty survey, and the table against the graph's functions. `test_docs_survey_dispatch.py`: the builder over the larger graph. `test_docs_survey_run.py`: one target written, reviewed and committed, with `Dd` ticked and `next_entry is None`; a saved `save` continued with no session; a pause at `review` whose next drive reviews without writing again; a refused tick that parks and whose answer re-runs the tick alone. `test_core_agreement.py`: a `promptSource` heading of a new node that the instructions lack is found.

**Deviations from plan:**

- Step 7 of `engine_run.py` is unchanged: it says nothing about the docs row. The two statements about the row that this task made wrong are both in step 6.
- `put_back` unstages before it touches the file, where `_restore_committed` restored the file first. A refused list that cannot be unstaged therefore now stays on disk, and its log line names the whole `git reset` call. The test of that case changed with it.
- **Assumption:** a committed `result: targets` with no entry is `listed`, as a section that does not parse. The reader raises `ValueError` for it, so it was `not_surveyed` before, and ticked `Dd`. Reversible: one `except` clause in `_decide`.
- **Assumption:** the table's step-mode outcome of `next_docs_target` is `write`, the forward route, as `survey` is `check_docs_survey`'s. No session walks this graph. Reversible: one value.
- `DocsSurveyFunctions` takes `home` besides the state and the store, because `DocsDocumentCommits` needs it.
- `test_docs_survey_drive.py` was not run and is not edited: its cases that hand off at `Dd` for a list with targets state the behaviour before this task, and Task 13 changes them.

**Verification:**

- Each edited test file passes on its own, one plain call each, for example `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_run.py`.
- With `phases.docs` off, the row's answers, commits and hand-off are what they were before this task.
