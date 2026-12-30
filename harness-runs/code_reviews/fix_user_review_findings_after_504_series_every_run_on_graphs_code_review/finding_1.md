### 1. An unreadable UI-test plan blanks a task run's dispositioned units

**File:** `devscene-run-report/src/devscene_run_report/records/task_run_review.py` (`_dispositions`) — "failed = read_test_round(repo_root, config.state_dir, branch).failed"
**Class:** Broken contract
**Failure:** If `devscene-run-summary` writes a task run's section on a branch whose UI-test plan index cannot be read, then `_dispositions` calls `read_test_round`, and **Dispositioned units** and **Dispositioned units to settle** both read `could not be read — …_ui_test_plan.md: …` although every disposition is in the branch's commits.

`_dispositions` needs only the paths of the branch's merged test-round indices. It gets them by counting failed rounds with `read_test_round`, which also reads the UI-test plan on disk (`_open_tests` → `read_open_tests`) and the last merged index's readiness list (`_fixing`). Either one raises a `RecordError`, and `guarded` then turns the whole dispositions field `Unreadable`.

That breaks `.claude/context/devscene-run-report.md` → `## Records, and how one is read`: a reader fills each field from that field's own sources only. The module's own docstring says the same: *"one bad source never blanks another field"*. Before this branch the field read commits alone, so task and review-finding dispositions are now lost to a file they do not depend on.

Confirmed by a probe run through `bash scripts/python-service.sh --package devscene-run-report probe …` over a planted repository with one dispositioned `Task 3` commit and one dispositioned `QA finding 1` commit:

- with no UI-test plan, both dispositions are returned;
- with a plan that has no readiness section, the field is `Unreadable("…feat_x_ui_test_plan.md: no '## Phase 2 Readiness — Ordered Fix List' section")`;
- with a plan entry `**Test A**`, it is `Unreadable("…: the id of 'Test A' is not a number")`;
- in all three, `merged_indices` returned the one merged index.

**Fix:** list the indices through `merged_indices`, which `devscene_flow_host.records.ui_test_rounds` already exports and which reads neither file.

1. In `task_run_review.py`, replace the import `from devscene_flow_host.records.ui_test_rounds import merged_index_path, read_test_round` with `from devscene_flow_host.records.ui_test_rounds import merged_indices`.
2. In `_dispositions`, delete the `failed = …` line and replace the `indices = […]` line with:

   ```python
   indices = merged_indices(repo_root, config.state_dir, branch)
   ```

3. In the module docstring's disposition bullet, replace "the merged indices of the failed test rounds `devscene_flow_host.records.ui_test_rounds` → `read_test_round` counts" with "the merged indices `devscene_flow_host.records.ui_test_rounds` → `merged_indices` lists".
4. In `devscene-run-report/tests/test_task_run_review.py`, add a case beside `test_an_unfixed_test_finding_is_a_disposition_in_commit_order`. It commits a `Task 3` disposition, a `QA finding 1` disposition that changes `state/qa_reviews/feat_x_qa_review/qa_review_0.md`, and `state/ui_test_plans/feat_x_ui_test_plan.md` with the text `# plan\n`. It asserts that both dispositions come back, in commit order.

**Verification:** `bash scripts/python-service.sh --package devscene-run-report test tests/test_task_run_review.py` passes, and the new case fails without steps 1 and 2.
