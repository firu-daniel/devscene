### Task 8 — Let `DocsSurveyFunctions` serve a round and leave nothing modified

**Goal:** The docs graph's function table works for the run and the ledger entry it is given, and, for a round, returns to `HEAD` whatever the docs step still has modified before the entry is ticked.

**Depends on:**

- Task 4: `nothing_section(…, *, run=TASK_RUN)`.
- Task 5: `write_section(…, run=TASK_RUN)`; `NextDocsTarget(…, run=TASK_RUN)`; `DocsDocumentCommits(…, run=TASK_RUN, entry=DOCS_ENTRY)`.
- Task 6: `tick_entry` and `report_push` accept `R5d`.
- Task 7: `put_back_docs_step(repo_root, state_dir, branch, *, keep=()) -> DocsPutBack(paths, failures)`, which acts only while `HEAD`'s ledger has `RG` resolved and `R5d` open; its `RecordError` or `OSError` propagates.

Why the put-back: a round's next launch parks on a modified tracked file once `R5d` is resolved. A list whose commit was refused twice, a register or a document an agent wrote outside its target can still be modified at the end of the phase. It must happen before the tick, since a drive that dies between the two would otherwise leave the files behind a resolved entry. A target whose closing could not be committed is then open again in the list, so a later run takes it over and none is lost.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py`
- `devscene-flow-host/tests/test_docs_survey_step.py`

**Work:**

- [ ] `DocsSurveyFunctions.__init__` takes `run: str = TASK_RUN`, `entry: str = DOCS_ENTRY` and `leave_clean: bool = False`, and hands `run` and `entry` to `NextDocsTarget` and `DocsDocumentCommits`.
- [ ] `run` goes to every reader and builder of the module: `parse_docs_targets` (in `_decide`, `_own_section_alone`, `_written_after`, `_held_on_disk` and `_head_holds_section`), `earlier_sections`, `section_text`, `with_taken_over`, `write_section` and `nothing_section`. `entry` replaces `DOCS_ENTRY` in the list commit's `flip`, `log_landed`, `report_push` and `tick_entry`.
- [ ] With `leave_clean`, `put_back_docs_step` runs at two places: before `tick_entry`, with nothing kept; and in `_commit`, when the section is an empty survey and the commit therefore carries the tick, keeping the list. Each path returned is one log line, and so is each failure or raised error; none changes an outcome or parks. Both texts are `Final` constants opening `D: `.
- [ ] The docstring states the three parameters, the put-back with its reason, and that a task run gets none.
- [ ] Tests, with `run` a round's and `entry` `R5d`, each over a list at `HEAD` that holds a task section: the check gives `survey` with the range since that section, `written` for an empty survey that takes over an open target, `open` for the round's own targets, `nothing` for its empty survey, and `listed` for a malformed task section and a malformed own one; the empty survey's commit carries `--flip R5d`. With `leave_clean`: a list, a register and a document left modified are back at `HEAD`'s before the tick's wrapper call, and in the empty survey's commit all but the list; a put-back that fails is logged and the entry still ticked. Without it a modified register stays, as today.

**Verification:**

- `tests/test_docs_survey_step.py` passes, with every case it held before unedited: they hold the task run's outcomes, lines and commits.
- No function of the module names the task run except through a default.
