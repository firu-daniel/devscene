### 2. A survey that finds nothing to write leaves no reason in the run log

**File:** `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → `DocsSurveyExecutor._section` — "return nothing_section(survey_range.surveyed, clean(_text(document, "reason")))"

**Problem.** `plugin/instructions/docs_phase_instructions.md` → `## Loop` step 1 says of this answer: "`targets_none` → log `docs-writer.reason` and write this run's section with `result: none` and that reason." The driver writes the section but does not log the reason. Its log shows the heartbeat, then `D: docs target list committed: …`, the same two lines a survey with targets gives, so a reader of the log cannot tell that the docs phase ended with nothing to write.

Every other way the phase ends without documents has its own line: `SKIPPED_LINE`, `NOT_SURVEYED_LINE`, `NO_SURVEY_LINE` and `SURVEY_FAILED_LINE`. `harness-runs/lessons.md` → `## Ports and parallel implementations` asks a port to keep "every output the original produced", log lines included, unless the task prompt names the divergence, and this prompt names none.

**Why this is a Should Fix.** The reason is in the committed list and in the run summary, so no result is wrong. Only the log is incomplete.

**Proof, executed.** The probe `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_survey_notes.py` gave the executor a `targets_none` return with the reason `REASON-TEXT`. The only line narrated was `[D · docs survey · iter 0] → docs-writer`.

**Fix.**

1. In `host/docs_survey_dispatch.py`, add the constant `NOTHING_TO_WRITE_LINE: Final = "D: the docs survey found nothing to write: {reason}"`.
2. In `_answered`, once `write_section` has succeeded and when `result.outcome == TARGETS_NONE_OUTCOME`, narrate it with `one_line(_text(document, "reason")).strip()`. Narrate nothing when the write failed: `SURVEY_FAILED_LINE` covers that.
3. State the line in the module docstring, in the bullet on `targets` and `targets_none`.
4. Update the expected log lines:
   - `devscene-flow-host/tests/test_docs_survey_dispatch.py` → `test_nothing_to_document_is_written_with_its_reason` expects `[_HEARTBEAT, "D: the docs survey found nothing to write: only internal names changed"]`.
   - `devscene-flow-host/tests/test_docs_survey_drive.py` → `test_nothing_to_document_ticks_dd_with_the_list_and_goes_on_to_the_statistics`, case `the-survey-finds-nothing`, expects `[docs-drive] D: the docs survey found nothing to write: only names changed` directly after the heartbeat. The case `only-listed-paths-changed` does not change.
   - Any other case of that file or of `devscene-flow-host/tests/test_docs_survey_run.py` that uses `_NONE_ENTRY` or a `targets_none` return and asserts the whole log gains the same line after its heartbeat.

The unit runs the test files it edited, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
