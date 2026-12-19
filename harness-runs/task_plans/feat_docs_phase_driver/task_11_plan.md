### Task 11 — Commit each document, close a skipped one and finish the list

**Goal:** Add `host/docs_document_commits.py` → `DocsDocumentCommits`, the work of the graph's nodes `save`, `close` and `finish`.

**Constraints.** No refused commit blocks or parks the run. A refused commit of a document is tried once more, never a third time. A closed target is never tried again.

**Depends on:**

- Task 1: `--artifact docs-document --path <document> [--path <record>]…`, which commits the document, the list and the records under a subject the wrapper builds; and `--artifact docs-targets [--path <record>]…`. An absent record path is skipped. `host/commit_points.py` → `commit_artifact(wrapper, worktree, kind, paths=, push=)` already passes `--path`.
- Task 2, the outcomes: `save` answers `committed`, `refused` or `recheck`; `close` answers `closed` or `stopped`; `finish` answers `finished`.
- Task 5: `parse_docs_section`. Task 6: `with_written(text, target)`, `with_skipped(text, target, cause)`, `with_missed(text, [MissedDocument(slug, reporter, path)], docs_root)`.
- Task 7: `DocsProgressStore` and `TargetProgress`, whose `step`, `cause`, `summary`, `review_path`, `missed` and `reports` say what to record.
- Task 8: `put_back`, `unstage`, `review_folder`, `append_needs_review` and the four entry builders.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` (new)
- `devscene-flow-host/tests/test_docs_document_commits.py` (new)

**Work:**

- [ ] `save()`. With no progress record, or one whose target is not in the list, whose document is gone or whose digest no longer matches at `written` or `passed`, answer `recheck`. Otherwise:
  - add to `needs_review.md` an entry per report, and by step: `written`, the review could not be made; `failed` with a cause, the revision could not be made; `failed` without one, the review still fails; `passed`, none;
  - write the list once, with the missed documents added and the entry ticked. A missed slug's path is the one file named `<slug>.md` under `docs.root`, found by comparing file names, never by a glob;
  - commit `docs-document` with the document, `needs_review.md` and the target's `review_folder`, pushed. Landed, or nothing to commit, clears the record and is `committed`, logged with `log_landed` and `report_push`.
- [ ] A refusal is any error of that call or a `landed_wrong_reason`. After one, look at `HEAD`: when its list has the entry ticked, the commit landed. Otherwise make the same call once more, after `backoff_seconds()` for a ref lock. Refused again, write the record with the step `refused` and the cause `commit refused — <error line>`, unstage the paths and answer `refused`. A list or a register that cannot be written is the same `refused`, with its cause.
- [ ] `close()`. Put the document back, logging a failure to do so. Write the list with the entry `[-]` and the record's cause (`no cause was recorded` without one), and the missed documents added. Add the reports to `needs_review.md`. Commit `docs-targets` with the register and the review folder, never naming the document; a refusal is tried once more, then logged and unstaged, and the change waits for the next commit of the list. Log `D: docs target {slug} skipped: {cause}`, add one `silent-failure` observation, clear the record and answer `closed`. When the list cannot be written the phase could never move on, so answer `stopped`, with the cause logged and observed.
- [ ] `finish()`. When the list, `needs_review.md` or a review folder of this section differs from `HEAD`, commit them with `docs-targets`, a refusal handled as in `close`. Log `D: docs phase: {written} written, {skipped} skipped, {open} open`. Always `finished`.
- [ ] `test_docs_document_commits.py`, over a real git repository and a wrapper stub that really commits and can refuse: the files of each commit; each record text by step; a missed document with one match, with none and with two; a refusal then a landing; two refusals; a first call that landed while reporting an error; a repeated `save` after its commit, one commit in all; a skipped new document and a skipped update absent from `git status --porcelain` and from every later commit; a list that cannot be written.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_document_commits.py` passes.
- No method returns a `Failed` or raises for a refused commit, a missing file or an unreadable record.
