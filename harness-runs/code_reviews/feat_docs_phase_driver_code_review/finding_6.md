### 6. A document commit that is not pushed is reported as a target-list commit

**Site:** `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py` → `PUSH_PROBLEMS`, "DOCS_ENTRY: \"A docs-target-list commit could not be pushed\""

**Problem.** `docs_document_commits.py` → `_commit` calls `report_push(DOCS_ENTRY, …)` for the `docs-document` commits this branch adds as well as for the list's. When the push of a document's commit fails, the committed observations file says that a target-list commit was not pushed. The text is inaccurate and gives no step to follow, hence Should Fix.

**Fix.**

1. Change the value to `"A docs-phase commit could not be pushed"`, which is true of the list's commits, the documents' commits and the entry's tick.
2. In `devscene-flow-host/tests/test_docs_survey_step.py`, change the expected heading "## A docs-target-list commit could not be pushed" to "## A docs-phase commit could not be pushed".

**Verification:** `tests/test_docs_survey_step.py` passes through the single-file command, and `docs-target-list commit` no longer occurs under `devscene-flow-host/`.
