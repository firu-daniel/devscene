### Task 4 — Prove the row commit end to end in the run reports drive suite

**Goal:** Drive `devscene-run-driver` over the shipped graphs in `observed_run.py`'s planted run and prove the task prompt's three *Done when* clauses with real git commits:
- A reporting row's record commit is on the branch before the next row starts.
- A row that leaves the record unchanged makes no record commit.
- A refused row commit does not stop the drive, and the drive-end commit still commits what the record holds.

**Depends on:** Task 3, which makes `run_engine` bracket every row it runs. Before the row it calls `held_run_reports(…)`. After the row, whatever its outcome, it calls `commit_row_reports(wrapper, worktree, state_dir, branch, before)`, and narrates a returned `run-reports: not committed — …` line as `[run-drive] run-reports: not committed — …` before carrying on. Task 2's rule is that this commit runs only when the record's bytes differ from the snapshot taken before the row. The command's drive-end commit (`commands/run_driver.py`) still runs after `Observations.finish`, comparing against `HEAD`. This task writes tests only and changes no source module.

**Story-wide facts this task acts on.**
- The reporting rows are the task plan writing row (`task-plan-writer`, outcome `returned`), the branch review row (`branch-reviewer`, `returned`) and the skeptic review row (`skeptic-reviewer`, `PASS` or `FAIL`), per `records/run_reports.py` → `REPORTING_OUTCOMES`.
- A refused row commit parks nothing.

### Targets

- `devscene-flow-host/tests/observed_run.py`: a refuse-once marker for its fake wrapper.
- `devscene-flow-host/tests/test_run_reports_drive.py`: the header, the shared commit-order helper, and new cases.

**Work:**

- [ ] `observed_run.py` → `_WRAPPER`: next to the `refuse-$kind` check, add a `refuse-once-$kind` marker. When the marker is present, the wrapper removes it, prints `error: refused` and exits 1, so only the first commit of that kind is refused. Add the marker to the module docstring's list of markers that `mark` sets. No existing case plants it, so every other suite is unaffected.
- [ ] `test_run_reports_drive.py`: rewrite the header's *"commits the record after the observations at the drive's end"* to the new rule. Each reporting row's record commit lands at that row's end, before the next row and before the drive-end observations commit, and the drive-end record commit finds nothing left to commit. Replace `_assert_committed_after_the_observations` with a helper asserting:
  - `run.subjects()[:2] == [OBSERVATIONS_SUBJECT, RUN_REPORTS_SUBJECT]`;
  - `run.files_of("HEAD") == [OBSERVATIONS]`;
  - `run.files_of("HEAD~1") == [RUN_REPORTS]`;
  - the worktree's record equals the committed one;
  - `run.subjects().count(RUN_REPORTS_SUBJECT) == 1`.
  
  Use it in the three existing cases. Their record expectations stay as they are.
- [ ] New case, **both reviewer rows in one drive**: `planned=True, qa_open=True, commits_run_reports=True`, with `branch-reviewer` returning `_BRANCH_REVIEW` and `skeptic-reviewer` returning `_SKEPTIC_PASS`, and `run.reopen("Bg", "Bm", "C", "C2g", "C2m", "C2f")`. Assert:
  - `run.sessions()` is `["branch-reviewer", "skeptic-reviewer"]` in that order.
  - Exactly two `RUN_REPORTS_SUBJECT` commits are in the history.
  - The older one's record (read at that commit with `git show <rev>:<RUN_REPORTS>` through `round_fixtures.git`) holds `branch-reviewer` alone, and the newer one's holds both agents.
  - The older one is older than the skeptic review row's first commit. Take that commit's subject as a literal from the shipped `cli/templates/scripts/flows/task_skeptic_review.graph.json` and `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`, never from the run's output.
  - `HEAD` is the observations commit.
- [ ] New case, **a row that leaves the record unchanged**: the same setup, but `skeptic-reviewer` returns `{"outcome": "blocker", …}` as its return schema (`plugin/schemas/skeptic-reviewer.return.json`) allows. That outcome is not reporting, so the skeptic row records nothing, and the drive parks. Assert:
  - The drive answers `stopped: park` (the full stdout literal follows `commands/run_driver.py`'s docstring).
  - Exactly one `RUN_REPORTS_SUBJECT` commit exists, and its record holds `branch-reviewer` alone: neither the skeptic row nor the drive end committed the record again.
- [ ] New cases, **a refused row commit**, with `run.mark("refuse-once-run-reports")`:
  - (a) The two-reviewer setup: the drive still hands off `E`; `run.sessions()` still runs `skeptic-reviewer` after `branch-reviewer`; exactly one `[run-drive] run-reports: not committed — ` line is in `run.log()`; exactly one `RUN_REPORTS_SUBJECT` commit exists, and its record holds both agents.
  - (b) A planning drive with the plan writer alone, set up as `test_a_planning_drives_two_entries_are_committed_under_the_plan_writer` sets one up: exactly one not-committed line, and `HEAD` is the drive-end `RUN_REPORTS_SUBJECT` commit, after the observations commit, holding the writer's two entries. That proves the drive-end commit committed what the record held.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports_drive.py` passes, every expected value a literal written from the rules above.
- The configured type check, `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- `grep -n "refuse-once" devscene-flow-host/tests/*.py` hits only `observed_run.py` and `test_run_reports_drive.py`.
