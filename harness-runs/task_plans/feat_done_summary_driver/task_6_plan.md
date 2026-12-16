### Task 6 — Put the observations file back after the closing step's refused commit

**Goal:** When the closing improvement-observations step's commit (`commit_observations`, the `observations --flip Do --push` commit) is refused, put the file back to `HEAD`'s version on disk and in the index right away, before any later commit of the drive. Today the step only narrates the refusal, and a ref lock leaves the refused bytes staged. The clarification-digest commit, and now the run-summary commit, both run after this step in the same drive and are built from that index, so they would carry the refused observations bytes.

**Depends on:** Task 5, which adds to `devscene-flow-host/src/devscene_flow_host/host/observations.py`:
- `async def Observations.put_back(self, *, left_staged: bool) -> None`. It puts back `HEAD`'s text when `HEAD` holds the file, marking the entries for rewriting so `finish` commits them again. With `left_staged`, it makes one wrapper call with no flip and no push, which stages the restored bytes. It leaves an untracked file alone, logs any failure as one `observations: '<rel>' not put back: <cause>` line, and never raises.

This task only decides when the step calls it. It owns no put-back rule.

**Story-wide facts this task acts on.**
- The step stays best-effort: a refused commit is `NOT_COMMITTED_LINE` and `NOT_COMMITTED_OUTCOME`, then `tick`, never a park, with no observation added (the file that would hold it is what failed). This task changes none of that.
- *Done when*: *"After a refused observations commit, the index holds the committed version of the observations file."*

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations_step.py`: `_commit`, `_not_committed` and the module docstring.
- `devscene-flow-host/tests/test_observations_step.py`: new cases and the header.

**Work:**

- [ ] `observations_step.py` → `_commit`:
  - On `CommitPointError`, `RecordError` or `OSError`, await `self._observations.put_back(left_staged=isinstance(error, CommitRefLockError))` after narrating `NOT_COMMITTED_LINE`, importing `CommitRefLockError` from `host/commit_points.py`.
  - On a `landed_wrong_reason`, await `put_back(left_staged=False)` the same way.
  - Make `_not_committed` a coroutine that narrates, puts back and returns `Completed(NOT_COMMITTED_OUTCOME)`, as `host/clarification_digest_step.py` → `_not_committed` is shaped. `report_push` still runs after either path.
- [ ] `observations_step.py` module docstring: add to the `commit_observations` bullet that the file then goes back to its bytes at `HEAD` through `Observations.put_back`, re-staged after a ref lock. Remove the docstring's *"Deliberately not covered"* line only if it now contradicts this.
- [ ] `tests/test_observations_step.py`:
  - A lasting ref lock (exit 4 three times, then exit 3) on a tracked file: `Completed("not_committed")`. The wrapper calls are the three commit calls then one `--artifact observations` call with neither `--flip` nor `--push`. The file equals `HEAD`'s text, and `git diff --cached --quiet -- <rel>` exits 0.
  - An exit-1 refusal on a tracked file: the file equals `HEAD`'s text, and there is no fourth call.
  - A ref lock on an untracked file: the file keeps its text, and there is no further call.
  - Keep the existing refused and landed-wrong cases passing, updating only expectations this change falsifies (the file's text after the refusal).
  - Set `host/run_control.py` → `BACKOFF_ENV` to `0` with `monkeypatch` in the ref-lock cases.
  - Add the put-back to the header's rule paragraph.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_observations_step.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- Read `_commit` back: every path that answers `not_committed` calls `put_back` exactly once.

**Deviations from plan:** `test_a_wrapper_that_cannot_be_launched_is_not_committed`'s expected lines gained `put_back`'s own `observations: '<rel>' not put back: [Errno 2] No such file or directory: 'git'` line: with `PATH` emptied, `put_back` now runs and cannot launch `git`, so the change falsifies that expectation too, beyond the file's text. The step test's fake wrapper also now stages `state/improvement_observations` before exiting 3 or 4, as the real wrapper leaves the index, so the ref-lock case's `git diff --cached --quiet` check can fail without the re-staging call.
