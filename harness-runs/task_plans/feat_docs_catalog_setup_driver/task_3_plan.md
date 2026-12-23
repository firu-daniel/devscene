### Task 3 — Check the checklist and stop the setup row when it is missing

**Goal:** Give the setup row a function that checks the docs checklist is there, and make a missing one a fault that names the file, with no agent started and no question asked.

**Depends on:** Task 1, which ships `cli/templates/scripts/flows/docs_catalog_setup.graph.json`. Its start node `check_checklist` runs the function `check_docs_checklist` and routes `present` to `screen_plan` and `missing` to the stop binding `<no_checklist>` with the reason `missing`. Task 2, whose `ScreenState` ends the screen's cycle for the `docs` engine within one drive.

**Where this task stops.** `REENTRY_COMMANDS` and `SETUP_FLOWS` do not know the engine or the flow until Task 4, so a stopped drive and the consumed answers are tested in Task 5.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/tests/test_branch_artifacts.py`
- `devscene-flow-host/tests/test_setup_functions.py`
- `devscene-flow-host/tests/test_setup_run.py`

**Work:**

- [ ] Add `DOCS_ENGINE: Final = "docs"` beside `TASK_ENGINE` and `USER_REVIEW_ENGINE` in `records/ledger.py`, noting that this engine keeps no ledger. Add `DOCS_CHECKLIST: Final = "{state_dir}/docs_catalog/{branch}_docs.md"` to `records/branch_artifacts.py`, name `plugin/commands/branch-start-docs-autonomous.md` as its source in the docstring, and cover it in `test_branch_artifacts.py`.
- [ ] Add `CHECK_DOCS_CHECKLIST: Final = "check_docs_checklist"` to `host/setup_functions.py`, with its `SETUP_FUNCTIONS` row answering `PRESENT_OUTCOME`. It answers `Completed(PRESENT_OUTCOME)` when the checklist is a regular file in the worktree, else `Completed(MISSING_OUTCOME, <repo-relative path>)`. It has no effect. State the rule in the docstring.
- [ ] In `host/setup_run.py` → `_act`, handle a `Stop` at the node running `check_docs_checklist`: raise a `RecordError` worded `no docs checklist at <path>`, the path taken from that node's `launch_result` detail. Write no question. Every other `Stop` keeps the `UNBOUND_EXIT` fault. A `RecordError` is what `commands/run_driver.py` already turns into exit `2` with the cause in the run log.
- [ ] Extend the docstrings of `run_setup` and `SetupRequest.restart`: `restart` is also set on every launch of a docs catalog run, which keeps no walk between launches. The code of the `restart` arm needs no change: a saved park with a question still open stays parked, and anything else starts at the graph's start.
- [ ] Add cases: in `test_setup_functions.py`, `present`, `missing` with its path, and a directory at that path counting as missing. In `test_setup_run.py`, over the shipped graph with `engine="docs"` and `restart=True`: a present checklist the reviewer passes ends `passed` after exactly one dispatch and writes no ledger; a missing one raises the exact message, dispatches nothing and writes no question; an answered screen park starts at `check_checklist` and dispatches the reviewer again for the edited checklist.

**Verification:**

- `devscene-flow-host/tests/test_branch_artifacts.py`, `devscene-flow-host/tests/test_setup_functions.py` and `devscene-flow-host/tests/test_setup_run.py` pass, with the existing `task` and `user_review` cases unchanged.
- The message names the repo-relative path, so the run's log shows which file is missing.
