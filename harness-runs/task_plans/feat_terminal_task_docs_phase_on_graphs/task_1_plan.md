### Task 1 — Keep the docs row's state between two calls

**Goal:** What a headless drive of the docs phase holds in memory while an agent is out can be written as JSON values and read back unchanged by a later process.

**Why it is needed.** A typed run has no process between two calls. The walk goes from `write` to `review`, and from `survey` to its answer, without passing `check` or `next`, the two nodes that fill these states. So a call that brings an agent's return must find them where the call before left them.

**Where this task stops.** Nothing calls the new module yet. Task 5 gives its value to `TerminalDrive.hold` and reads it back from `TerminalDrive.row_state()`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_row_state.py` (new)
- `devscene-flow-host/tests/test_docs_row_state.py` (new)

**Work:**

- [ ] `docs_row_state(survey: DocsSurveyState, documents: DocsDocumentsState) -> dict[str, object]`: the survey's range and docs root, and the documents' target, range and written documents, each `null` or empty where the state holds none. The types are `host/docs_survey_dispatch.py`'s, `host/docs_documents_dispatch.py`'s, `records/survey_range.py`'s `SurveyRange` and `records/docs_targets.py`'s `DocsTarget`.
- [ ] A range's `names` are left out and read back as `()`: they only decide whether a survey is needed, which `check` does before any agent goes out. The docstring says so.
- [ ] `restored_docs_row(flow: str, stored: Mapping[str, object]) -> tuple[DocsSurveyState, DocsDocumentsState]`. Any other set of keys and any value of another type is a `ValueError` worded `BAD_ROW_STATE` (`host/terminal_record.py`), naming the flow, as `host/catalog_run.py` → `_catalog_state` does it.

**Verification:**

- `test_docs_row_state.py`, through `json.dumps` and `json.loads`: a survey out with no target; a document out with two written ones before it; a target whose reason holds quotes, a line of non-ASCII text and an empty `hints`; both states empty.
- One case per refused shape, each asserting the whole message: a missing key, an unknown key, a range that is a list, a target with a number in a text field.
