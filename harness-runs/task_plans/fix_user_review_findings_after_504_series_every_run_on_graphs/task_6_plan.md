### Task 6 — Count only fixed test findings and name the unfixed ones

**Goal:** The number of interactive-test findings the summary gives as fixed counts only those the run fixed, in a task run and in a user-review round. A task run's summary names each one closed without a fix, with its cause, among the dispositioned units and among those to settle.

**Depends on:** Task 5, which edits `records/task_run_review.py` and its test file. This task adds to both.

**Today.** Both readers count the `[x]` entries of a test round's merged index, and every closed finding is `[x]`. A task run's dispositions come from `read_unit_commits`, which keeps no `QA finding` commit.

**What the commits say.** Closing a finding makes one commit labelled `QA finding <K>` that changes the merged index listing it. `devscene_flow_host.records.unit_commits` → `qa_fix_commits` reads such commits as `UnitCommit` values:

- `disposition` set, `already_passing` false: closed without a fix;
- `index_only` set: the commit held no work file, so the run changed nothing. This is what a finding the user changed by hand leaves;
- neither: the run fixed it.

A number repeats in every test round, so the merged index a commit changes is what tells two findings apart.

**Where this task stops.** The round's dispositions already name these findings and stay as they are. The blocked tests on the same line are Task 7's.

### Targets

- `devscene-run-report/src/devscene_run_report/records/test_finding_commits.py` (new)
- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py`
- `devscene-run-report/src/devscene_run_report/records/task_run_review.py`
- `devscene-run-report/src/devscene_run_report/records/review_round_phases.py`
- `devscene-run-report/tests/test_test_finding_commits.py` (new)
- `devscene-run-report/tests/test_task_run_phases.py`
- `devscene-run-report/tests/test_task_run_review.py`
- `devscene-run-report/tests/test_review_round_phases.py`

**Work:**

- [ ] `test_finding_commits.py`: `finding_commits(commits: Sequence[BranchCommit], indices: Collection[str]) -> tuple[UnitCommit, ...]`, the `qa_fix_commits` whose paths hold one of `indices`, in commit order; and `fixed_findings(commits, indices) -> int`, the number of distinct pairs of index and label with a commit that has neither a `disposition` nor an `index_only`. The docstring states the three meanings above and names `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_body_record` as the records' writer.
- [ ] `task_run_phases.py` → `qa` and `review_round_phases.py` → `qa`: `fixed` is `fixed_findings` over the merged indices of the test rounds each already walks. The task run takes the branch's commits from `read_branch_commits`, the round `scope.commits`. The round count does not change, and a round index that cannot be read still makes the field `Unreadable`. Correct both docstrings.
- [ ] `task_run_review.py` → `_dispositions`: also take the `finding_commits` over `merged_index_path(state_dir, branch, n)` for `n` from 1 to `read_test_round(...).failed` (`devscene_flow_host.records.ui_test_rounds`), under the same condition on `disposition` and `already_passing`. Return all of them in the branch's commit order. `disposition_items` and `owed_before_items` render both places from this one tuple, so `render` does not change. Correct the docstring.
- [ ] Tests. `test_test_finding_commits.py`: a fixed, an unfixed, an index-only and an already-passing finding; the same number in two rounds; one finding committed twice; a `QA finding` commit that changes none of the indices. `test_task_run_phases.py` and `test_review_round_phases.py`: three ticked findings of which the run fixed one, one closed without a fix and one with an index-only commit, giving `fixed=1`; give the existing cases that count ticks the commits a real run makes. `test_task_run_review.py`: an unfixed test finding between two other dispositions, in commit order, with its cause.

**Verification:**

- The four test files pass. The three-findings cases fail over a count of ticks, and the dispositions case fails without the `QA finding` commits.
- In a section rendered from one unfixed test finding, `### Dispositioned units` holds `- QA finding <K> — <cause>` and the owed line reads `- **Dispositioned units to settle:** QA finding <K>`.
- `bash scripts/python-service.sh --package devscene-run-report lint` reports nothing.

**Deviations from plan:**

- The plan names the list `### Dispositioned units`; the section template's label is `**Dispositioned units:**`. Left as it is, since `render` does not change; the item and the owed line render as the plan states.
- `task_run_review.py` → `_is_on_origin` keeps judging a task's disposition from `read_unit_commits` alone, not from the widened `_dispositions`, so an unreadable test-round index cannot keep a manual-setup item.
