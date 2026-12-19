### 1. A document that changes during its review is written and reviewed again with no limit

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` → `_step`, "if record is None or record.step == OPEN_STEP:", and `_record`, "fixes=0,"
- `devscene-flow-host/src/devscene_flow_host/host/docs_progress.py` → `TargetProgress`, `_decode`

**Class:** Wrong behaviour
**Failure:** If `docs-reviewer` edits the document it reviews on each review, then the driver dispatches `write` and `review` for that target again without end, and the run never reaches the next target or the end of the phase.

**Problem.** The digest in the progress record is the one the writer left. When the document differs after a review, `save` answers `recheck`, or after a review that failed to run, `next` drops the record itself. `_usable_record` is then `None`, `_start` puts the document back and asks for `write`, and `_record` starts the new record at `fixes=0`. Nothing counts these rounds: `MAX_FIXES` counts revisions only, and the driver's `dispatch_cap` is `None`. `docs-reviewer` holds `Bash` and `Write`, so it can change the document. `harness-runs/lessons.md` → `## Unattended control loops` requires every automatic retry in an unattended path to be bounded by a count or a deadline.

**Executed.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/docs_probe.py loop` drove the real graph with a reviewer that answers `PASS` and edits `docs/guide.md` each time. All 8 scripted write and review pairs ran for the one target, each at `iter 0`; the drive went on only because the fake agent had no more answers.

**Fix.** Count the rewrites in the progress record and close the target at a limit.

1. In `host/docs_progress.py`, add `rewrites: int` to `TargetProgress`, directly after `fixes`. Document it: the times the document was written again because it no longer matched its record. In `_decode`, check it as `fixes` is checked, with the message `rewrites is not a count`. Keep `_VERSION` at `1`: no release wrote a record yet.
2. In `host/docs_next_target.py`, add:
   ```python
   MAX_REWRITES: Final = 3
   CHANGED_CAUSE: Final = "its document kept changing after it was written"
   ```
3. Give `_record` a keyword `rewrites: int | None = None`. The new record takes that value when given, else the held record's `rewrites`, else `0`.
4. In `_step`, when `_usable_record` is `None`, read `held = self._held_record(surveyed, target)`. A `held` record is then one past `open` that the document no longer bears out:
   - `held.rewrites >= MAX_REWRITES` → set `self._state.target = target` and return `self._refuse(surveyed, target, CHANGED_CAUSE)`;
   - otherwise → call `_start` with `rewrites=held.rewrites + 1`, which passes it to its `open` record.

   With no held record, or one at `open`, call `_start` as now, so the held count is kept.
5. State the limit in the module docstring, in case 3 of the rule. In `docs/flow-graph-walker.md` → `### Phase D — the docs row writes the documents`, replace "A lost or stale record costs at most one document written again." with: "A lost record costs one document written again. A document that no longer matches its record is written again three times at most (`MAX_REWRITES`), then its target is closed."
6. Tests, under `devscene-flow-host/tests/`:
   - `test_docs_progress.py`: add `rewrites` to the planted records and the same bad values `fixes` has.
   - `test_docs_next_target.py`: a changed document with `rewrites` at 0 answers `write` with a record at 1; at 3 it answers `close` with a `refused` record and `CHANGED_CAUSE`; an `open` record keeps its count.
   - `test_docs_documents_failures_drive.py`: a reviewer that edits the document at every review; the drive ends with the target `[-]` and that cause after 4 writes and 4 reviews, and the next target is written.
   - Add the field to the `TargetProgress(...)` calls of `test_docs_document_commits.py`, `test_docs_documents_dispatch.py` and `test_docs_survey_run.py`.

**Verification:** each edited test file passes through the single-file command, and the type check is clean.

**Deviations from plan:** `MAX_REWRITES` was also added beside `MAX_FIXES` in the name list of `devscene-flow-host/README.md` → `## The layers`, which the fix does not mention.
