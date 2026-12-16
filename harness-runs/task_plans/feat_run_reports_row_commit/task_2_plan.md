### Task 2 — Add `held_run_reports` and `commit_row_reports`, committing the record only when a row changed it

**Goal:** Give `devscene-flow-host/src/devscene_flow_host/host/run_reports.py` the two functions a row-end commit needs. One takes a snapshot of the run reports record's bytes. The other commits the record only when its bytes now differ from that snapshot, delegating every commit to the existing `commit_run_reports`.

**Story-wide facts this task acts on.**
- The run driver will commit the run reports record (`records/run_reports.py` → `run_reports_path`, `<state_dir>/run_summaries/<branch>_reports.json`) at the end of every row that changed it, as well as at drive end.
- **A row that leaves the record's bytes unchanged makes no record commit.** This holds even when the record differs from `HEAD`, for example because an earlier refused commit left it untracked or dirty. That case is the drive-end commit's, which keeps comparing against `HEAD`.
- A refused commit never raises and never stops the drive. It is the one line `commit_run_reports` already returns.
- The engine session's per-report commit is not touched.

**Where this layer stops.** This task adds the two functions and their tests and changes nothing in `commit_run_reports`, `record_report` or `_not_committed`. Calling these functions around each row, and narrating a returned line, is **Task 3's** work, in `host/engine_run.py`. This task neither imports nor edits that module. The contract Task 3 calls, exactly:

- `held_run_reports(repo_root: Path, state_dir: str, branch: str) -> bytes | None`
- `async def commit_row_reports(wrapper: Path, worktree: Path, state_dir: str, branch: str, before: bytes | None) -> str | None`

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_reports.py`: the two functions, and the module docstring's *"The rule:"* and *"Deliberately not covered"*.
- `devscene-flow-host/tests/test_run_reports.py`: their cases and the header sentence that states them.

**Work:**

- [ ] `held_run_reports`: return the bytes at `run_reports_path(repo_root, state_dir, branch)`. Return `None` when the file is absent **or** when reading it raises any other `OSError`, such as a directory at the path. It never raises an `OSError`. A snapshot that cannot be read only makes the next comparison differ. That sends the row to `commit_run_reports`, which judges the record against `HEAD` and turns its own read failure into its usual line.
- [ ] `commit_row_reports`: read `held_run_reports(worktree, state_dir, branch)` through `asyncio.to_thread`, as `commit_run_reports` does its reads. When the result equals `before` (both `None` included), return `None` and run no git command and no wrapper call. Otherwise return `await commit_run_reports(wrapper, worktree, state_dir, branch)` unchanged: `None` for a commit made as asked or the wrapper's exit 3, the `NOT_COMMITTED_PREFIX` line otherwise. Never raise for anything `commit_run_reports` does not raise for.
- [ ] Module docstring: add one bullet to *"The rule:"* stating both functions as above, and the fact that the comparison is with the snapshot and never with `HEAD`. Leave the *"Deliberately not covered"* list as it is. Its line *"Which returns are recorded and when the commit runs: the drivers' and the `report` verb's."* already puts the timing with the drivers.
- [ ] `tests/test_run_reports.py`: add cases using the file's existing `_plant`, `_plant_repo` and `commit_run_reports` setup. Write every expected value as a literal from these rules:
  - (a) `held_run_reports` is `None` with no file, the exact planted bytes with one, and `None` with a directory planted at the record's path.
  - (b) A record that is **dirty against `HEAD`** (planted and never committed) and equal to `before` gives `None`. Use a wrapper path that does not exist: `test_a_missing_wrapper_is_a_line_not_an_exception` shows a wrapper call there would return a line. Assert that `HEAD` has not moved and that the record's bytes are unchanged.
  - (c) No record and `before=None` gives `None`.
  - (d) A record whose bytes differ from `before` is committed through the real wrapper: `HEAD` holds those bytes and the call returns `None`.
  
  Extend the file's header sentence to state these rules.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports.py` passes, including the existing commit cases, unchanged.
- Case (b) passes with a wrapper path that does not exist. That is the evidence that an unchanged row makes no wrapper call even when the record is dirty against `HEAD`.
- The configured type check, `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
