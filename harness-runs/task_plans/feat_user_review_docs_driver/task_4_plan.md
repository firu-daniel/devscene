### Task 4 — Build and edit the target list's section of any run

**Goal:** Let the two modules that hold the target list's text build and edit the section of the run they are told, where today four of the edits and both builders know the task run's section only.

**Where this task stops.** It changes text functions only. Task 5 passes the run to them from the modules that read and write the list.

A section's heading is `## Survey — <run>`, `<run>` being `task` or `user_review round <n>` (`records/docs_targets.py` → `SURVEY_HEADING_PREFIX`, `TASK_RUN`, `review_round_run`). `with_taken_over`, `section_text` and `taken_over_slugs` already take `*, run: str = TASK_RUN`; use the same keyword and default here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_target_list.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_target_edits.py`
- `devscene-flow-host/tests/test_docs_target_list.py`
- `devscene-flow-host/tests/test_docs_target_edits.py`

**Work:**

- [ ] `docs_target_list.py`: `targets_section(surveyed, targets, *, run=TASK_RUN)` and `nothing_section(surveyed, reason, *, run=TASK_RUN)`. The heading is `SURVEY_HEADING_PREFIX` followed by `run`. Everything else a section holds is unchanged.
- [ ] `docs_target_edits.py`: `with_written`, `with_skipped`, `with_missed` and `with_index` take `*, run=TASK_RUN` and edit that run's section alone. The private `_section` finds the section by `run`, reads it with `parse_docs_section(text, _LIST, run=run)`, and its `ValueError` names that run's heading; for the task run the message is byte-identical to today's.
- [ ] Both module docstrings: the rule holds for any `run`, and no sentence still says that the marks or the added entries are the task run's only.
- [ ] Tests: each function over a list holding a task section and a round's, with `run` the round's. The round's section is changed and every other byte kept, also when both sections hold the same slug and path. One case per function with a run the text has no section of, asserting the exact `ValueError`. One case for each builder's heading.

**Verification:**

- `tests/test_docs_target_list.py` and `tests/test_docs_target_edits.py` pass, and every case they held before is unedited, which shows the task run's text is unchanged.
- Applying each edit twice to the round's section gives the text of applying it once.
