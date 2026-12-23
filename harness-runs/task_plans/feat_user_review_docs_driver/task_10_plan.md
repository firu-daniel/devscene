### Task 10 — Hold the round's docs graph to the agreement checks and to the task run's graph

**Goal:** Run the flow-to-document checks on the new graph, and fail when the two docs graphs drift apart.

**Depends on:** Task 1, the graph `cli/templates/scripts/flows/user_review_docs_survey.graph.json`; Task 9, `host/review_docs_flow.py` → `REVIEW_DOCS_FLOW`.

**Where this task stops.** The graph gets no phase row here. Task 11 adds it and updates check 15's expectations, which need this task's `CORE_FOR_FLOW` row.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `core_agreement.py`: `REVIEW_DOCS_FLOW` in `CORE_FOR_FLOW` with `plugin/instructions/docs_phase_instructions.md`, and in `_FUNCTION_TABLES` with `DOCS_SURVEY_FUNCTIONS`. Name the graph in the module docstring's opening list and in check 11's.
- [ ] `test_core_agreement.py`: load the graph, name it in the header, and assert that `core_agreement_violations` finds nothing, as the task docs graph's case does.
- [ ] Same file, a new case: the two graph files, parsed as JSON and with `flow` and `description` left out, are equal. The message names both files. Both runs share one function table and one set of prompts, so a route changed in one graph alone is a defect no other check sees. A second case changes one route of a copy held as data and asserts that the comparison fails.

**Verification:**

- `tests/test_core_agreement.py` passes.
