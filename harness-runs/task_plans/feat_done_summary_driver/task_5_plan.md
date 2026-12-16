### Task 5 — Give `Observations` a put-back that re-stages the committed bytes after a ref lock

**Goal:** When a commit of the improvement-observations file is refused, put the file back to its version at `HEAD` on disk and in the index. Today `Observations.finish` puts back only the working-tree file. After a ref lock (the wrapper's exit 4, which *"leaves the given paths staged"*), the refused bytes stay in the index, and the next artifact commit of the drive, built from that index, would carry them. Add one public put-back that both the drive-end commit and the closing step's commit (Task 6) call.

**Story-wide facts this task acts on.**
- The rule to mirror is `host/clarification_digest_step.py` → `_not_committed` and `_put_back_committed`, and `host/run_reports.py` → `commit_run_reports`:
  - On a refused commit, the file goes back to its bytes at `HEAD`, because `refresh-branch.sh` refuses a dirty tracked file. An untracked file stays.
  - After a ref lock, which leaves the refused bytes staged, one more wrapper call with no flip and no push stages the restored bytes. It exits 3, nothing to commit, and that is its expected answer.
  - A failure to put the file back is logged and changes nothing else.
- Task prompt *Done when*: *"After a refused observations commit, the index holds the committed version of the observations file."*

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations.py`: a new public coroutine, `finish`'s failure path, and the module docstring.
- `devscene-flow-host/tests/test_observations.py`: new cases.

**Work:**

- [ ] `observations.py`: add `async def put_back(self, *, left_staged: bool) -> None`:
  - It does nothing on an unbound object.
  - Otherwise it calls the existing `_put_back_committed(target)`, which writes `HEAD`'s text and marks the entries for rewriting. Make that method return whether `HEAD` held the file.
  - When `HEAD` held the file and `left_staged` is true, it then awaits `commit_artifact(target.wrapper, target.repo_root, OBSERVATIONS_ARTIFACT, push=False)`, with no `flip`, imported from `host/commit_points.py`.
  - Any `Exception` on the way is one `target.log` line, `observations: '<rel>' not put back: <cause>` with the cause flattened by `records/text.py` → `one_line`. It never raises.
  - An untracked file is left as it is, with no wrapper call.
- [ ] `observations.py` → `finish`: in the `except` around `_land`, replace `self._put_back_committed(target)` with `await self.put_back(left_staged=isinstance(error, CommitRefLockError))`, importing `CommitRefLockError` from `host/commit_points.py`. Keep the existing `observations: the commit of '<rel>' failed: …` log line before it.
- [ ] `observations.py` module docstring: rewrite the `finish` bullet into one covering both `finish` and `put_back`, worded as `host/clarification_digest_step.py` words the same rule. State that the record keeps the entries, so the next write and commit carry them again.
- [ ] `tests/test_observations.py`, in the suite's existing fixture shape (a planted run copy and a logging wrapper script):
  - A tracked file with a newer uncommitted text and a wrapper answering exit 4 three times then exit 3: `finish` leaves the file's bytes equal to `HEAD`'s, and the index equal to `HEAD` for that path (`git diff --cached --quiet -- <rel>` exits 0). The wrapper log ends with a call carrying `--artifact observations` and neither `--flip` nor `--push`.
  - The same with an exit-1 refusal: the file is put back, and there is no extra wrapper call.
  - An untracked file with exit 4 three times: the file stays, and there is no extra call.
  - `put_back` on an unbound object: no wrapper call and no exception.
  - In every ref-lock case, set `host/run_control.py` → `BACKOFF_ENV` to `0` with `monkeypatch`, as `tests/test_clarification_digest_step.py` does, so no case waits out the retry backoff.
  - Write expected values as literals from these rules. Update the module header to state the new rule.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_observations.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- Read `put_back` back: no path raises, and the re-stage call carries no `--push` and no `--flip`.
