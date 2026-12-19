### Task 10 — Run the docs-survey graph as one driver row

**Goal:** Add `host/docs_survey_run.py` → `run_docs_survey_row`, one drive of the `task_docs_survey` graph, which tells the engine to hand off at `Dd` when the walk ends with that entry open.

**Depends on:**

- Task 1: the graph. It ends at `survey_end` when `Dd` was ticked, and also with `Dd` still open: when the list is the engine session's to continue, when `check` finds the docs phase off, and when the agent answers `phase_disabled`.
- Task 8: `DocsSurveyState()`, `DocsSurveyPromptBuilder(graph, plugin_dir=, state=)` and `DocsSurveyExecutor(inner, graph=, documents=, state=, repo_root=, main_repo=, state_dir=, branch=, home=, narrate=, observations=)`.
- Task 9: `DocsSurveyFunctions(repo_root=, main_repo=, state_dir=, branch=, state=, narrate=, observations=)`. If Task 9 landed another argument order or name, follow the landed code.

**Where this task stops.** The phase table and the engine's use of `next_entry` are Task 11's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_run.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/tests/test_docs_survey_run.py` (new)

**Work:**

- [ ] `single_row.py`: add `next_entry: str | None = None` to `RowOutcome`, with a docstring line: the ledger entry a `handed_off` row leaves open for the engine session. `run_single_row` itself never sets it.
- [ ] `run_docs_survey_row(request: RowRequest) -> RowOutcome`, modelled on `host/statistics_run.py`: one `DocsSurveyState` shared by the functions, the prompt builder and the executor; a `ClaudeExecutor` built at the first dispatch, with the same arguments the statistics row passes but `DocsSurveyPromptBuilder`; `home` from the request environment's `HOME`; the pause phase `D`; and the already-parked text `D: the park raised by {node} is still unanswered; not surveyed again`.
- [ ] After a `handed_off` outcome, read `Dd`'s mark with `read_ledger_entries`. When it is open, return the outcome with `next_entry=DOCS_ENTRY`.
- [ ] `test_docs_survey_run.py`, over the real graph and plugin with `fake_planning_agent` as `docs-writer`: targets hand off with `next_entry == "Dd"` and `Dd` open; an empty survey hands off with `next_entry is None` and `Dd` ticked; a survey that fails on every attempt ticks `Dd` and asks nothing; `Dd` open with `phases.docs` `false`, and an agent that answers `phase_disabled`, each hand off with `next_entry == "Dd"` and the ledger unchanged, the first with no session; a saved call at `commit` is continued with no second session; a pause names the pending node under phase `D`; a refused tick parks at `tick`, and its answer re-runs the tick alone.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_run.py` passes.
- A drive that dispatches nothing builds no `ClaudeExecutor`.
