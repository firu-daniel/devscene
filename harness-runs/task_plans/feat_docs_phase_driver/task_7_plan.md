### Task 7 — Keep the progress of the document being written

**Goal:** Add `host/docs_progress.py`, a per-branch file that says how far the current target has got, so a stopped drive goes on with a document it already wrote instead of writing it again.

**Why a file.** The target list says only open, written or skipped. Between writing a document and committing it, a drive can be stopped or killed, and the next one must know whether the file on disk is complete, how many revisions it had and what is still to be recorded.

**Constraint.** The record is an aid, never the truth. A lost or stale one costs at most one document written again. It must never make a wrong document look finished, so it carries a digest of the document it describes.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_progress.py` (new)
- `devscene-flow-host/tests/test_docs_progress.py` (new)

**Work:**

- [ ] `TargetProgress`, a frozen dataclass:
  - `surveyed`, `slug`, `path`: which target of which section it describes;
  - `step`: one of the `Final` constants `OPEN_STEP` (`open`, no complete document yet), `WRITTEN_STEP` (`written`, awaiting review), `FAILED_STEP` (`failed`, its last review failed), `PASSED_STEP` (`passed`, ready to commit), `REFUSED_STEP` (`refused`, to be closed);
  - `fixes: int`, the revisions made;
  - `digest: str | None`, the SHA-256 of the document when the step was recorded;
  - `review_path: str | None`, the findings file of the current review, repo-relative;
  - `summary: str | None`, the failed review's one line;
  - `cause: str | None`, why the last attempt at the current step failed;
  - `missed: tuple[str, ...]`, slugs reviews reported as missed;
  - `reports: tuple[str, ...]`, instructions an agent reported instead of following.
- [ ] `DocsProgressStore(repo_root, state_dir, branch)` with `read() -> TargetProgress | None`, `write(progress)` and `clear()`. The file is `<stateDir>/.flow_walker_state/docs_progress/<quote(branch, safe="")>.json`, modelled on `host/revision_findings.py`, replaced whole, with a `version`. `write` and `clear` take `RefusalStore`'s lock themselves, as the records beside the walk require. A missing file and one that does not decode are both `None`.
- [ ] `describes(progress, *, surveyed, target) -> bool` compares the three identifying fields, and `document_digest(path) -> str | None` is `None` for a path that is not a regular file.
- [ ] `test_docs_progress.py`: a round trip of every field; a missing, a truncated, a wrong-version and a wrong-typed file, each `None`; another branch's record never read; `write` waiting for the lock; nothing written outside `docs_progress/` but the lock's own file.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_progress.py` passes.
- The file name is the one `cli/templates/scripts/lib/harness-run-lib.sh` carries between remote jobs: `<quoted branch>.json` at any depth under `.flow_walker_state/`.
