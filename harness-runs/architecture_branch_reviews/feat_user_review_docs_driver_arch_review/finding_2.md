### 2. Say that the shared docs modules serve both docs graphs

**Sites**, all under `devscene-flow-host/src/devscene_flow_host/host/`, each in the module docstring:

- `docs_survey_step.py` → *"The `task_docs_survey` graph's function nodes as one GraphScene `FunctionHost`"*
- `docs_survey_step.py` → `check_docs_survey`, item 1: *"and `LISTED_OUTCOME`, so `Dd` stays open"*
- `docs_survey_dispatch.py` → *"The `task_docs_survey` graph's `survey` dispatch"*
- `docs_documents_dispatch.py` → *"The `task_docs_survey` graph's four document dispatches"*
- `docs_next_target.py` → *"the work of the `task_docs_survey` graph's `next` node"*
- `docs_document_commits.py` → *"the work of the `task_docs_survey` graph's `save`, `close` and `finish` nodes"*

**Problem.** This branch makes these modules serve the `user_review_docs_survey` graph too, through `docs_survey_run.py` → `run_docs_row`, and `devscene-flow-host/tests/core_agreement.py` → `_FUNCTION_TABLES` binds both flows to `DOCS_SURVEY_FUNCTIONS`. Their opening lines still name the task run's graph as the only one they serve. In `docs_survey_step.py`, item 1 also names `Dd` where a round leaves `R5d` open, although the same docstring now defines `entry` for this.

**Rule.** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`: a module's docstring states its rule and what it leaves out. The package already words a shared module this way: `run_complete_step.py` opens *"The function nodes of the `task_run_complete` and `user_review_run_complete` graphs"*.

**Grade.** Nice to Have: wording only; no behaviour or placement is wrong.

**Fix.** Edit docstrings only:

1. In the five opening lines, name both graphs: replace "the `task_docs_survey` graph's" with "the `task_docs_survey` and `user_review_docs_survey` graphs'", adjusting the grammar around it.
2. In `docs_survey_step.py`, item 1, replace "so `Dd` stays open" with "so `entry` stays open".
3. Re-wrap to the package's 100-column limit.
