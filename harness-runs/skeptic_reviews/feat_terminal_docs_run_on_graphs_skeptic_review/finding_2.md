### 2. Once `HEAD` holds the run's summary section, a changed run summary still stops the run with a false question

**File:** `devscene-flow-host/src/devscene_flow_host/host/users_changes.py` (`users_changes`) — "if rel == summary:"

The guard may name only a file the documents row would put back or commit. Once `HEAD` holds the `## Docs catalog run` section, the row does neither to the run summary: `host/catalog_summary.py` → `CatalogSummary.write` answers `NOTHING_OUTCOME` when `_at_head` holds, and the commit node is not reached. `_is_written_summary` nevertheless answers `False` for every changed summary whose `HEAD` version has the heading ("if heading in head.split"), so `users_changes` names the file and the row parks at `next`.

Two ordinary situations reach it when the command is typed again to finish the end-of-run checks:

- The user added a note to the run summary after its section was committed. The question says the run "would put back or commit" the file, which is not so.
- An end-of-run fix that rewrote the run summary was cut short before its commit. The summary is one of the files such a fix covers, for example `scripts/fix-machine-paths.sh` in this repository. The documents row runs before the end-of-run step, so the run asks the user about its own unfinished fix instead of finishing it. The prompt requires that an interrupted run "goes on from there".

This is the same defect as code review Finding 3, which fixed the two registers. That finding did not raise the summary.

**Proof.** A probe with the `_Run` fixture of `devscene-flow-host/tests/test_users_changes.py` was run by `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_probe.py`. With every box ticked and the section at `HEAD`:

- with a clean tree, the row answered `handed_off`;
- with one character added to the summary, `users_changes` returned `('state/run_summaries/feat_x.md',)`, the row answered `park`, and the question read "you have uncommitted changes in files this run would put back or commit: state/run_summaries/feat_x.md".

The second situation was confirmed by reading only: `users_changes` never reads the end-of-run record, so it sees the fix's change exactly as it saw the probe's edit.

**Fix**, in `devscene-flow-host/src/devscene_flow_host/host/users_changes.py`:

1. In `is_users`, replace the `rel == summary` branch with:

   ```python
   if rel == summary:
       return not _section_at_head(repo_root, rel) and not _is_written_summary(repo_root, rel)
   ```

2. Add the helper, which reads `HEAD` as `CatalogSummary._at_head` does:

   ```python
   def _section_at_head(repo_root: Path, rel: str) -> bool:
       text = committed_text(repo_root, rel)
       return text is not None and holds_section(text, DOCS_CATALOG_HEADING)
   ```

   Import `committed_text` from `records.git_tracked` and `holds_section` from `records.run_reports`. A summary at `HEAD` that is not UTF-8 raises a `RecordError`, which `GuardedCatalogFunctions` already turns into a question, so nothing is put back over it.
3. In `_is_written_summary`, drop the `heading in head.split(b"\n") or` test, which can no longer be true there.
4. In the module docstring's first item, replace "and the branch's run summary." with "and the branch's run summary until `HEAD` holds the run's section."

**Tests**, in `devscene-flow-host/tests/test_users_changes.py`:

- Remove the `a-committed-section-edited` case from `test_an_edited_run_summary_is_asked_about`.
- Add a case with `_CHECKLIST` committed as `_ALL_TICKED` and the summary committed as `# Run summary\n\n` followed by `_SECTION`, then edited. Assert that `run.changes()` is `()`, that `run.call(<the SHA-256 of _ALL_TICKED>)` is `RowOutcome("handed_off")`, that there is no question, that the edited text is still on disk, and that `HEAD` has not moved.
