### 4. A survey answer with a lone surrogate raises out of the survey's executor

**Site:** `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → `DocsSurveyExecutor.run`, "SURVEY_FAILED_LINE.format(cause=one_line(result.reason))", and `_no_survey`, "cause = one_line(reported) if isinstance(reported, str) else _NOT_REPORTED"

**Class:** Wrong behaviour
**Failure:** If the docs survey returns a `blocker` whose text holds a lone surrogate such as `\ud83d`, then `_no_survey` logs it, the UTF-8 log write raises `UnicodeEncodeError`, and the exception leaves the executor instead of an outcome the walk routes.

**Problem.** A session's JSON can carry a lone surrogate. `_report_notes` in this module, and every text of the new `docs_documents_dispatch.py`, are made encodable before they are logged. These two lines are not, although the module's own rule says "no return of the agent faults the run" and the task prompt keeps the phase best-effort. The fault predates this branch, which edits this module and runs the survey in the same walk as the documents. The second plan round recorded it as an incidental finding.

**Executed.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/docs_probe.py surrogate` ran `DocsSurveyExecutor` with a `narrate` that appends to a UTF-8 file. A `blocker`, a `phase_disabled` reason, a refused target value and an inner failure's reason each raised `UnicodeEncodeError`.
**Confirmed by reading only:** that `commands/run_driver.py` → `_narrator` writes the real log the same way, with `encoding="utf-8"` and no error handler.

**Fix.**

1. In `records/text.py`, add beside `one_line`, with its rule in the docstring:
   ```python
   def encodable_line(text: str) -> str:
       """`one_line`, with each character UTF-8 cannot encode replaced by `?`."""
       return one_line(text).encode("utf-8", errors="replace").decode("utf-8")
   ```
2. In `docs_survey_dispatch.py`:
   - `run`: for a `Failed` other than `undelivered`, rebuild it as `Failed(result.failure, encodable_line(result.reason))`, narrate that reason and return it;
   - `_no_survey`: use `encodable_line(reported)`;
   - `_report_notes`: use `encodable_line(note).strip()` in place of its inline encode and decode, and drop its comment.
3. Use `encodable_line` for the same inline expression in `docs_documents_dispatch.py` → `_flat` and `docs_document_commits.py` → `_cause`.
4. Tests, under `devscene-flow-host/tests/`: in `test_docs_survey_dispatch.py`, add the probe's four cases with a `narrate` that appends to a file opened as UTF-8. Each asserts the returned result and the log line with `?` in place of the surrogate.

**Verification:** `tests/test_docs_survey_dispatch.py` passes through the single-file command, and the type check is clean.

**Deviations from plan:**

- `test_a_failed_session_is_returned_and_logged_but_not_observed` asserted that the inner `Failed` came back as the same object. Step 2 rebuilds it with a flattened reason, so the test now asserts `Failed(result.failure, "no return")`.
- Added beyond the fix's steps: a case for `encodable_line` in `tests/test_text.py`, and its name beside `one_line` in `devscene-flow-host/README.md` and the `records/__init__.py` docstring.
