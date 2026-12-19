### 2. A skipped document stays on disk when git cannot unstage it

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/docs_files.py` → `put_back`, "unstage(repo_root, [rel])"
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` → `DocsDocumentCommits.close`, "was not put back"

**Class:** Wrong behaviour
**Failure:** If `close` skips a target while `.git/index.lock` exists, then the skipped text stays in the document, the entry is closed as `[-]`, and the next user-review fix commit takes that text.

**Problem.** `put_back` unstages the path before it restores or deletes the file, and an error from `git reset` ends it there. `close` logs that error as one line, marks the entry `[-]` and clears the record. No later step puts the document back, because a `[-]` entry is never taken again and `finish` only commits the list and its records. The task prompt requires that "the content of a skipped document never lands in a later commit, and a skipped update leaves the existing document as it was".

The unstaging needs the index lock, but the restore does not. The document is normally not staged at all, so a failed `git reset` is no reason to leave its text in place.

**Proof.**

- A probe, run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<name>.py`, planted a half-written `docs/old.md`, an `open` record and an empty `.git/index.lock`, then called `close`. It answered `closed`, the file still held `# Half`, and the log read `the document of old was not put back: … exited 128 (fatal: Unable to create '.git/index.lock': File exists.)`.
- A second probe, run with `bash scripts/scratch-run.sh`, showed which git calls work while the lock exists. `git reset` exits 128. `git ls-tree`, `git cat-file blob` and `git ls-files --others` exit 0, and the last lists an unstaged new file and leaves out a staged one.

Two parts are confirmed by reading only:

- How a lock comes to be there. The lock was planted in both probes. A git command killed with its session, or another git process at work in the run copy, would leave or hold one.
- That a later fix commit takes the file: `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_stage_set` stages every changed and untracked path.

**Fix.**

1. In `docs_files.py` → `put_back`, keep the `RecordError` that `unstage` raises, do the restore or the deletion exactly as now, then raise the kept error. `_refuse_link` stays first and still changes nothing. A new file that is staged is still not listed by `git ls-files --others`, so it is still not deleted while it cannot be unstaged. An error from the restore itself propagates as now.
2. In the same module's docstring, state that a failed unstaging is raised only after the file was put back, and take that case out of the sentence that says no file is written or deleted after a failed git call.
3. Callers need no change: `close` still logs the error, and `NextDocsTarget._start` still refuses the target.
4. Tests, under `devscene-flow-host/tests/`:
   - `test_docs_files.py` → `test_a_failed_git_call_is_one_line_and_deletes_nothing` pins the present behaviour. Under the lock, an unstaged new document is now deleted, with the same one-line error raised. Rename the test to match, and add two cases under the lock: an unstaged update restored to its `HEAD` bytes, and a staged new file left on disk.
   - `test_docs_document_commits.py`: a `close` under the lock leaves `docs/old.md` at its `HEAD` bytes and logs the failed unstaging.
   - `test_docs_survey_step.py` → `test_a_list_that_cannot_be_unstaged_is_one_more_line_and_stays` keeps its expectations, since its list is staged and new.

**Verification:** the edited test files and `test_docs_survey_step.py`, which covers the other caller of `put_back`, pass, each through the single-file command, and the type check is clean.

**Deviations from plan:** `tests/test_docs_survey_step.py` was not run by this unit, which did not edit it: deferred to the Run gates phase. That `test_a_list_that_cannot_be_unstaged_is_one_more_line_and_stays` still holds rests on reading: its list is staged and new, the case `test_docs_files.py` → `test_a_staged_new_file_that_cannot_be_unstaged_stays` runs.
