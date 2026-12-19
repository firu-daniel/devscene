### Task 11 — Commit each document, close a skipped one and finish the list

**Goal:** Add `host/docs_document_commits.py` → `DocsDocumentCommits`, the work of the graph's nodes `save`, `close` and `finish`.

**Constraints.** No refused commit blocks or parks the run. A refused commit of a document is tried once more, never a third time. A closed target is never tried again. The wait and retry after a ref lock live in `host/commit_points.py` alone.

**Depends on:**

- Task 1: `--artifact docs-document --path <document> [--path <record>]…`, which commits the document, the list and the records under a subject the wrapper builds; and `--artifact docs-targets [--path <record>]…`. An absent record path is skipped. `host/commit_points.py` → `commit_artifact(wrapper, worktree, kind, paths=, push=)` already passes `--path`.
- Task 2, the outcomes: `save` answers `committed`, `refused` or `recheck`; `close` answers `closed` or `stopped`; `finish` answers `finished`.
- Task 5: `parse_docs_section`. Task 6: `with_written(text, target)`, `with_skipped(text, target, cause)`, `with_missed(text, [MissedDocument(slug, reporter, path)], docs_root)`, which never raises for a slug, and `missed_slug(value) -> str | None`, the slug cleaned, or `None` for one the list cannot hold.
- Task 7: `DocsProgressStore` and `TargetProgress`, whose `step`, `cause`, `summary`, `review_path`, `missed` and `reports` say what to record.
- Task 8: `put_back`, `unstage`, `review_folder`, `append_needs_review` and the four entry builders.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_docs_document_commits.py` (new)
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] `commit_points.py`: add `commit_artifact_twice(wrapper, worktree, kind, *, landed, paths=(), push=True) -> CommitResult | None`, the only way `save`, `close` and `finish` commit.
  - A refusal is any `Exception` of `commit_artifact` or a `landed_wrong_reason`. After each refusal, await `landed()`, the caller's check of whether the commit is at `HEAD` after all; when it is true, return `None` and call nothing more.
  - After a first refusal that did not land, make the same call once more, after `backoff_seconds()` when it was a `CommitRefLockError`. After a second one, raise a `CommitPointError` with its one-line cause. There is never a third call.
  - `commit_artifact_retrying` keeps its signature and behaviour. Restate the docstring's rule: this module is the one home of the ref-lock retry, through `commit_artifact_retrying` for a ref lock alone and `commit_artifact_twice` for any refusal.
- [ ] `save()`. With no progress record, or one whose target is not in the list, whose document is gone or whose digest no longer matches at `written` or `passed`, answer `recheck`. Otherwise:
  - add to `needs_review.md` an entry per report, and by step: `written`, the review could not be made; `failed` with a cause, the revision could not be made; `failed` without one, the review still fails; `passed`, none;
  - write the list once, with the missed documents added and the entry ticked. Pass each missed value through `missed_slug` and drop a `None`. A slug's path is the one file named `<slug>.md` under `docs.root`, found by comparing file names, never by a glob;
  - commit `docs-document` through `commit_artifact_twice` with the document, `needs_review.md` and the target's `review_folder`, pushed. `landed` is whether `HEAD`'s list has the entry ticked. Landed, or nothing to commit, clears the record and is `committed`, logged with `log_landed` and `report_push`; a `None` result has no return block, so log one line saying the commit landed although the wrapper reported an error;
  - refused twice, write the record with the step `refused` and the cause `commit refused — <error line>`, unstage the paths and answer `refused`. A list or a register that cannot be written is the same `refused`, with its cause.
- [ ] `close()`. With no progress record, or one that describes no target of the list, an earlier drive already finished this close: write, commit and log nothing, and answer `closed`, so `next` decides. Never take another open target in its place. Otherwise:
  - put the document back, logging a failure to do so. Write the list with the entry `[-]` and the record's cause (`no cause was recorded` only when the record's `cause` is `None`), and the missed documents added as in `save`. Add the reports to `needs_review.md`;
  - commit `docs-targets` through `commit_artifact_twice` with the register and the review folder, never naming the document. `landed` is whether the list, the register and the folder all equal `HEAD`'s. Refused twice, log it and unstage; the change waits for the next commit of the list;
  - log `D: docs target {slug} skipped: {cause}`, add one `silent-failure` observation, clear the record and answer `closed`. When the list cannot be written the phase could never move on, so answer `stopped`, with the cause logged and observed.
- [ ] `finish()`. When the list, `needs_review.md` or a review folder of this section differs from `HEAD`, commit them with `docs-targets`, through `commit_artifact_twice` with the same `landed` check and a refusal handled as in `close`. Log `D: docs phase: {written} written, {skipped} skipped, {open} open`. Always `finished`.
- [ ] Tests.
  - `test_docs_document_commits.py`, over a real git repository and a wrapper stub that really commits and can refuse: the files of each commit; each record text by step; a missed document with one match, with none and with two; a missed slug in backticks, its file found, and one the list cannot hold, the document still committed by `save` and the target still closed by `close`; a refusal then a landing; two refusals, with two calls in all; a first call that landed while reporting an error; a repeated `save` after its commit, one commit in all; a `close` repeated after it finished, with a second target still open: `closed`, no new commit, and the second target still `[ ]`; a record for a target the list does not hold, the same; a skipped new document and a skipped update absent from `git status --porcelain` and from every later commit; a list that cannot be written.
  - `test_commit_points.py`, for `commit_artifact_twice`: a first call that lands, with one call and `landed` never asked; a ref lock, another refusal and a commit landed wrong, each followed by a landing; two refusals of each kind, with exactly two calls and the exact message; `landed` true after the first refusal, with one call and `None`, and after the second; the `--path` flags the same in both calls. Set `PD_BACKOFF_SECS` to `0`, and state the new rule in the file's header.

**Deviations from plan:**

- **Assumption:** `save` answers `recheck` for a record at the step `open` or `refused` too, which the plan gives no entry for; reversible, one condition in `_still_there`.
- **Assumption:** a recorded cause that is blank, not `None`, closes the entry as `the recorded cause is empty`, since the list cannot hold a skipped entry without a cause and the close would otherwise stop the phase; reversible, one expression in `close`.
- **Assumption:** a list or register that `save` cannot write has the cause `its records could not be written: <error>`, so it does not read as a refused commit; reversible, one constant.
- **Assumption:** a register that `close` cannot write, and a list that `finish` cannot read, are one log line each, and the phase goes on; reversible, in `close` and `finish`.
- `DocsDocumentCommits` takes `home` besides the paths, as `DocsDocumentsExecutor` does, because a refusal's cause is committed and must hold none of this machine's paths.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_document_commits.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` passes, with every case it held before unchanged.
- No method returns a `Failed` or raises for a refused commit, a missing file or an unreadable record.
- `docs_document_commits.py` calls neither `commit_artifact` nor `backoff_seconds` and holds no sleep.
