### Task 19 — Return a review to its committed state before its reviewer is dispatched

**Goal:** Before a drive dispatches a reviewer at `generate` or `answer`, the review's index and findings folder hold exactly what `HEAD` holds, so nothing a killed drive left is read as this drive's review.

**Why the present rule is not enough.** `clear_stale_review` removes the index when git does not track it, and the folder when git tracks nothing under it, each judged alone. Every review now commits its index, also with no finding and before a question park. So an answer drive can be killed after it wrote `finding_1.md` and its readiness entry over a tracked index whose folder git has never seen. The next drive would delete the folder, keep the modified index, and send the fix loop after a finding file that is gone. `records/review_park.py` → `pending_review_answers` already reads the **committed** index, so the answer is dispatched again: it must meet the committed review.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/src/devscene_flow_host/host/stale_review.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py` — its module docstring's point 5 only.
- `devscene-flow-host/tests/test_git_tracked.py`
- `devscene-flow-host/tests/test_stale_review.py`

**Work:**

- [ ] `git_tracked.py`: add `committed_files(repo_root: Path, rel: str) -> tuple[str, ...]`, the repo-relative paths `git ls-tree -r -z --name-only HEAD -- <rel>` prints, through the module's `_git`, in git's order, empty when `HEAD` holds none. State it in the docstring's rule; a non-zero exit is the existing `RecordError`. Cover it in `test_git_tracked.py`: a folder with two committed files, an untracked file left out, an unknown path giving `()`.
- [ ] `stale_review.py`: keep `clear_stale_review`'s signature and its return of the changed repo-relative paths, index first. With neither the index nor the folder on disk it changes nothing and runs no git. Otherwise:
  - when `HEAD` holds neither the index nor any file under the folder, remove the index file and the folder whole, each with today's line `<row>: removed <path>, which git does not track, before <label>'s dispatch`;
  - when it holds either, remove every file of the two that `HEAD` does not hold, and rewrite from `committed_text` each one it holds that is missing or differs. When anything changed, narrate one line: `<row>: restored <index> and its findings folder to their committed state, before <label>'s dispatch`.
- [ ] Rewrite the module docstring's rule and its "Deliberately not covered" list to this behaviour. The meta-review folder stays out of reach. A row with no `generator` still changes nothing.
- [ ] `loop_run.py` docstring, point 5: an answer entry or a generating entry first returns the review to its committed state. The call site and its condition do not change.
- [ ] `test_stale_review.py`: keep the cases for nothing committed, nothing on disk and no generator. Replace `test_a_folder_holding_a_tracked_file_keeps_its_untracked_new_files`, whose rule this task reverses. Add: a committed index with no committed folder, then a modified index plus an untracked `finding_1.md`, ends with the committed index text and no folder file; a committed finding modified and another deleted on disk are both restored; an unmodified committed review changes nothing and narrates nothing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_stale_review.py` and the same with `tests/test_git_tracked.py` pass.
- Nothing outside the rendered index and its findings folder is ever written or removed.
