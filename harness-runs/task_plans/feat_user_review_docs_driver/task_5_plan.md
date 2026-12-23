### Task 5 — Survey, choose targets and commit documents for any run

**Goal:** Let the three modules that write the survey's section, choose the next target and commit documents work for the run they are told, so a user-review round never reads or writes the task run's section.

**Depends on:** Task 4, which gives `targets_section`, `nothing_section`, `with_written`, `with_skipped`, `with_missed` and `with_index` the keyword `run: str = TASK_RUN`. `with_taken_over`, `section_text`, `taken_over_slugs`, `parse_docs_targets`, `parse_docs_section` and `earlier_sections` already have it.

**Where this task stops.** `DocsSurveyFunctions`, which builds two of these classes, passes the values in Task 8, and the executor's builder in Task 9. Until then every caller gets the defaults, so nothing changes for a task run.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py`
- `devscene-flow-host/tests/test_docs_survey_dispatch.py`
- `devscene-flow-host/tests/test_docs_next_target.py`
- `devscene-flow-host/tests/test_docs_document_commits.py`

**Work:**

- [ ] `docs_survey_dispatch.py`: `write_section` takes `run: str = TASK_RUN` and passes it to `earlier_sections` and `with_taken_over`. `DocsSurveyExecutor.__init__` takes `run: str = TASK_RUN`, builds its section with it and passes it to `write_section`.
- [ ] `docs_next_target.py`: `NextDocsTarget.__init__` takes `run: str = TASK_RUN`. Every call it makes to `parse_docs_section`, `earlier_sections`, `taken_over_slugs` and `with_index` passes it, `_committed_ticks`' read of `HEAD` included.
- [ ] `docs_document_commits.py`: `DocsDocumentCommits.__init__` takes `run: str = TASK_RUN` and `entry: str = DOCS_ENTRY`. `run` goes to `parse_docs_section`, `with_written`, `with_skipped` and `with_missed`; `entry` replaces `DOCS_ENTRY` in `_commit_list` and in the `report_push` call.
- [ ] The three docstrings: "this run's section" means the section of `run`, and a pushed commit is reported under `entry`. The log lines keep their `D: ` opening, which every closing row of either engine uses.
- [ ] Tests, in each of the three files, with `run` a round's over a list holding a task section and that round's: the round's section is written after the task's and takes over its open target with the cause `moved to user_review round <n>`; the next target, its range and the index step come from the round's section; a tick, a skip with its cause and a missed document land in the round's section, the task's staying byte for byte. For the ranges, a target taken over gets the whole branch and every other one gets what changed since the task section's `surveyed` commit. A failed push reported with `entry` `R5d` waits for Task 6, which adds that entry's text, so use an entry `PUSH_PROBLEMS` holds.

**Verification:**

- `tests/test_docs_survey_dispatch.py`, `tests/test_docs_next_target.py` and `tests/test_docs_document_commits.py` pass, with every case they held before unedited.
- `grep -nE "TASK_SURVEY_HEADING|DOCS_ENTRY" ` over the three modules finds `DOCS_ENTRY` only as the default of `entry`, and no heading.
