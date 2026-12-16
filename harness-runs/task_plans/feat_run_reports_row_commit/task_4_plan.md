### Task 4 — Prove `run_engine`'s row bracket in the engine suite

**Goal:** Add the `tests/test_engine_run.py` cases that pin when `run_engine` calls `commit_row_reports`: once per row it runs, setup row first, after the row and before the next one, with the `before` snapshot that row saw, and that a returned line is narrated without stopping the drive.

**Depends on:** Task 3, which makes `engine_run.py` → `_drive` bracket every row it runs when `request.run_reports` is not `None`:
- Before the row: `before = held_run_reports(target.repo_root, target.state_dir, target.branch)`.
- After the row, whatever its outcome and before any `return`, hand-off or table restart: `line = await commit_row_reports(commit_wrapper_path(request.main_repo), target.repo_root, target.state_dir, target.branch, before)`, both names looked up on the `engine_run` module, so a monkeypatch of `engine_run.commit_row_reports` replaces the call. A non-`None` line is narrated through `request.narrator(DRIVE_NARRATION)`, so it reads `[run-drive] <line>`, and the drive then carries on as the outcome says.
- The setup row's call comes first, then one call per table row that ran, in table order. A resolved row, the kill switch or STOP exit and the graph-change gate get no call. With `run_reports` `None`, no call is made.

Task 2 owns the comparison rule inside `commit_row_reports`; this task fakes that function and so tests only the call sites. This task writes tests only and changes no source module.

**Story-wide facts this task acts on.**
- A refused row commit never stops the drive and never parks: it is one narrated line.

### Targets

- `devscene-flow-host/tests/test_engine_run.py`: new cases and a header sentence.

**Work:**

- [ ] `tests/test_engine_run.py`: add cases over `_plant_done` and `_done_request`, with the request given `run_reports=RunReportsTarget(...)` over the planted root, the suite's state directory and branch, and `needles=()`. `_done_request` → `_request` runs the real setup table (`SETUP_TABLES["task"]`, one row), so with `run_reports` set the request makes exactly four calls, in this order:
  1. the setup row's, with `before` `None`;
  2. the statistics row's (`Ds`), with `before` `None`;
  3. the observations row's (`Do`), with `before` the statistics fake's bytes;
  4. the clarification-digest row's (`Dc`), with `before` the statistics fake's bytes.

  Fake the three single rows with `_fake_single_row`. Make the statistics fake also write some bytes to the record's path; `records/run_reports.py` → `run_reports_path` gives where. Monkeypatch `engine_run.commit_row_reports` with a fake that records its `wrapper` and `before` arguments and returns `"run-reports: not committed — planted"` on its **second** call, the statistics row's, and `None` on every other. Assert, with literal expected values:
  - (a) The log orders `[stats-drive] fake Ds row ran`, then `[run-drive] run-reports: not committed — planted`, then the observations row's line: the commit runs after the row and before the next row, and a returned line does not stop the drive, which still hands off `D`.
  - (b) The fake's recorded `before` list is exactly `[None, None, <stats bytes>, <stats bytes>]`, the call sequence above.
  - (c) Every recorded `wrapper` is the planted main checkout's commit wrapper path.
  - (d) A case with `run_reports` left `None` never calls the fake.
  - (e) A case with `run_setup` faked, as the suite already does, shows one call after the setup row.
- [ ] Extend the file's header with one sentence stating these rules: one `commit_row_reports` call per row run, setup row first, after the row and before the next, a returned line narrated and the drive carrying on.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes, the existing cases unchanged.
- The configured type check, `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
