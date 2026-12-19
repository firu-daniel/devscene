### Task 13 — Describe the docs-survey row in the flow host's README

**Goal:** Bring `devscene-flow-host/README.md` in line with the new row.

**Depends on:** Task 11. The row is `DOCS_SURVEY_PHASE`, the flow `task_docs_survey`, owning `Dd` (`DOCS_ENTRY`), narrating `[docs-drive] `. Its code is `host/docs_survey.py` (the fixed list and the range), `host/docs_survey_dispatch.py` (the prompt and the executor that writes the list), `host/docs_survey_step.py` (`DOCS_SURVEY_FUNCTIONS`: `check_docs_survey`, `commit_docs_targets`, `tick_docs_survey`) and `host/docs_survey_run.py` (`run_docs_survey_row`). `host/docs_target_list.py` builds the list's text from `host/docs_survey_templates/`, and `records/docs_targets.py` reads it for this package and for `devscene-run-report`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **The phase table.** and **Check 15.**: add the row between `RUN_GATES_PHASE` and `STATISTICS_PHASE`, its entry `Dd`, and its graph.
- [ ] **Check 11.** and **Check 14.**: add the graph with its function table, `tick_docs_survey` among the functions that owe `landed_wrong`, and `commit_docs_targets` among those that owe no park.
- [ ] **The run driver.** and the module lists under `## The layers`: add the five host modules and the record module, and state the row's ends: targets committed and a hand-off at `Dd`; nothing to write, with `Dd` ticked in the list's commit; a failure logged and `Dd` ticked alone; the docs phase found off, with `Dd` left open and a hand-off there.
- [ ] The list of files a drive writes: add the target list, `<stateDir>/docs_catalog/<branch>_doc_targets.md`, committed as the `docs-targets` artifact, and say that a refused list is put back or deleted.

**Verification:**

- `grep -n "task_docs_survey" devscene-flow-host/README.md` finds the phase table, check 11 and check 15.
- Every module and symbol the new text names exists in the tree.

**Deviations from plan:**

- **Check 14.** also gained `tick_run_complete` and `commit_run_summary`, which `tests/core_agreement.py` holds and the two edited lists lacked.
- Four statements the row made false or incomplete were corrected beyond the named paragraphs: the keys `read_config` reads (`docs.root`, and `commands.typecheck`, already missing), the `[docs-drive] ` prefix in the two narration lists, and the meaning of the run driver's exit `0`.
