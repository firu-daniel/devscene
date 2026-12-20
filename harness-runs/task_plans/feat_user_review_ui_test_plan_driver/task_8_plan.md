### Task 8 — Hold the update's graph to the documents it duplicates

**Goal:** Run the agreement checks of `tests/core_agreement.py` on `user_review_ui_test_plan`, so the graph cannot drift from the plugin's QA.0 section or from its function table.

**Depends on:**

- Task 1: `cli/templates/scripts/flows/user_review_ui_test_plan.graph.json`, whose writer's `promptSource` names `### QA.0 Update the UI-test plan` of `plugin/instructions/user_review_fixes_instructions_core.md`.
- Task 4: `UI_TEST_PLAN_FLOW`, `UI_TESTS_WRITER_NODE` and `WRITER_ASK_BINDING`, in `host/ui_test_plan_dispatch.py`.
- Task 5: `UI_TEST_PLAN_FUNCTIONS` and the three function names, in `host/ui_test_plan_step.py`.
- Task 6: `PLAN_CHANGED_REASON` (`plan_changed`), in `host/ui_test_plan_exits.py`.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `CORE_FOR_FLOW`: the flow's core is `plugin/instructions/user_review_fixes_instructions_core.md`. `_FUNCTION_TABLES`: its table is `UI_TEST_PLAN_FUNCTIONS`.
- [ ] `_OWED_PARK`: each of the three functions owes a `landed_wrong` edge that parks at its own node. `_ASK_RESUMES`: `<writer_ask>` resumes at `ui_tests_writer`.
- [ ] One new check for this flow only, `update-tick`, under the next free number. `commit_update`'s `nothing` edge and the writer's `no_ui` edge both go to `tick`, and `commit_update`'s `redo` edge goes to the writer. A missing edge, or one that goes anywhere else, is a finding. The `redo` edge also increments the counter `redo`, whose `cap` is 2, and its `onCap` is a stop binding with the reason `PLAN_CHANGED_REASON`; a missing or different increment, cap or `onCap` is a finding.
- [ ] `_has_cap` answers `False` for this flow. Check 7 otherwise runs on any graph with a counter and reports one without `counters.iteration`, and the QA.0 section states no cap to compare `redo` with; `update-tick` holds the number instead.
- [ ] The module's docstring: the flow in its opening list, in checks 11 and 14, its exemption in check 7, and the new check. `test_core_agreement.py`: the graph in `_real_graphs`, a case that the real graph has no finding, and one planted copy per clause of the new check and of the two table rows, each asserting the exact finding.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes.
- With the QA.0 heading renamed in a planted copy of the core, check 10 reports the writer's `promptSource`.
