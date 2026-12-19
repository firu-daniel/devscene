### 1. After a reset, a document whose review failed is revised or committed from its old text

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` → `NextDocsTarget._usable_record`, "record.step != FAILED_STEP and digest != record.digest"
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` → `DocsDocumentCommits._still_there`, "record.step == FAILED_STEP or digest == record.digest"

**Class:** Wrong behaviour
**Failure:** If the stall watchdog resets the run copy while the record of an updated document is at the step `failed` with three revisions made, then the resumed driver commits the list with that target `[x]` while the document still holds its old text from `HEAD`.

**Problem.** A record at `failed` counts for any document that exists, whatever its content. That is right for a revision cut short, whose half-revised text is kept. It is wrong after the stall watchdog's reset (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_reset_var`, `read-tree --reset -u`). That reset returns every tracked file to `HEAD`, so the written update is gone, while the progress record, which git ignores, survives.

- With fewer than three revisions made, `next` answers `revise`. The writer is then sent the review's findings against a text they do not describe, and `plugin/agents/docs-writer.md` → **Fix round.** tells it not to research the feature again. The update itself is never asked for again. A stalled `revise` session is the direct way here, because the record is at `failed` for that whole session.
- With three made, `next` answers `save`. A drive stopped at `save` is also continued there, and `_still_there` accepts the record in the same way.

At `written` and `passed` the same reset is detected by the digest and the document is written again. `devscene-flow-host/tests/test_docs_documents_drive.py` → `test_a_document_the_reset_took_back_is_written_again_and_committed_once` covers those two steps only.

**Proof.** Two probes, run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<name>.py`, planted `docs/old.md` at `HEAD`, a record carrying the digest of a newer text, that newer text on disk, then `git read-tree --reset -u HEAD`:

- `written fixes=0: document at HEAD=True next=write`
- `failed fixes=0: document at HEAD=True next=revise`
- `failed fixes=3: document at HEAD=True next=save`

For the last case, `save` with the real `cli/templates/scripts/commit-on-branch.sh` answered `committed`. The commit `docs: update Old at HEAD` holds the list, `needs_review.md` and the review file, but not the document. The list line reads `- [x]`, and `HEAD:docs/old.md` is the old text.

**Fix.**

1. In `devscene-flow-host/src/devscene_flow_host/host/docs_progress.py`, add a function `taken_back(repo_root: Path, record: TargetProgress) -> bool`. It is true when the document's digest is not `None`, differs from `record.digest`, and the document's bytes equal `committed_bytes(repo_root, record.path)` (`devscene_flow_host.records.git_tracked`). State in the module docstring that this is how a caller tells a document a reset returned to `HEAD` from one a revision left half done.
2. In `docs_next_target.py` → `_usable_record`, return `None` for a `FAILED_STEP` record when `taken_back` is true. The existing route then puts the document back, counts one rewrite, keeps `missed` and `reports`, and asks for `write`.
3. In `docs_document_commits.py` → `_still_there`, return `False` for a `FAILED_STEP` record when `taken_back` is true, so `save` answers `recheck`. Catch `RecordError` beside `OSError` there, because `committed_bytes` raises it.
4. Correct the rule lines that say otherwise: in `docs_next_target.py`, "a file for `failed`", and in `docs_document_commits.py`, the condition stated for `save`.
5. Tests, under `devscene-flow-host/tests/`:
   - `test_docs_next_target.py`: a `failed` record for `docs/old.md` with `fixes` 0 and 3, the document at its `HEAD` bytes, answers `write` and leaves an `open` record with `rewrites=1`. `test_a_revision_cut_short_is_made_again_over_what_it_left` stays as it is.
   - `test_docs_document_commits.py`: the same record and document make `save` answer `recheck` with no wrapper call.
   - `test_docs_documents_drive.py`: extend the reset test with a first review that returns `FAIL` and stops the drive. Assert that the fourth session's prompt holds no `findings_file:` line and that the rewritten text is what is committed.

**Verification:** the three edited test files pass, each through the single-file command, and the type check is clean.
