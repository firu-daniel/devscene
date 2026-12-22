### Task 7 — Give the put-back of a step's file one shared home

**Goal:** Move the clarification-digest step's put-back, which survives a directory that refuses a new file, into a module the completion step can use too, with no change to the digest step.

**Why.** After a failed step of a round, its file must not stay modified, because the round's working tree check would park the next launch on it. The digest step already returns its file to its bytes at `HEAD` for a round (`leave_clean`): bytes already equal are not written again, and where `replace_file` fails, since it needs a temporary file in the same directory, the file is written in place. Task 8 needs the same for the run summary, and a second copy would drift.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/put_back.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/clarification_digest_step.py`
- `devscene-flow-host/tests/test_put_back.py` (new)

**Work:**

- [ ] **The module.** `host/put_back.py` → `put_back_to_head(repo_root: Path, rel: str) -> bool`: `False`, changing nothing, when `HEAD` does not hold `rel` (`records/git_tracked.py` → `committed_bytes`); otherwise it returns the file to those bytes as described above and answers `True`, whether or not it had to write. An unreadable file is written, not an error. A failure of the in-place write, and a `RecordError` of git, propagate. The docstring states the rule and, under *"Deliberately not covered"*, git's staging area, file modes, and a file `HEAD` does not hold, which the caller decides about.
- [ ] **The digest step.** `_put_back_committed` calls it when `leave_clean` is true and keeps its present `replace_file` otherwise; `_restore` goes. The docstring's `leave_clean` bullet cites the module for how the bytes go back and keeps the reason.
- [ ] **Tests**, over a git repository under `tmp_path`, every expected value a literal: a modified file goes back and the answer is `True`; bytes already at `HEAD`'s are not written, shown by a directory at `0o555` and a file at `0o444` (skipped for root); a directory that takes no new file still gets the bytes; a file missing on disk is written; a path `HEAD` does not hold is left as it is and the answer is `False`. The file opens *"The rule this file exists to enforce"*.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_put_back.py` passes.
- `git diff` on `clarification_digest_step.py` changes no outcome, log line or observation: only `_put_back_committed`, `_restore`, the imports and the docstring.
- `git grep -n "write_bytes" -- devscene-flow-host/src/devscene_flow_host/host/clarification_digest_step.py` prints nothing.
