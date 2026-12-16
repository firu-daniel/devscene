### 1. The end-to-end "unchanged row" case passes whether the row commit compares with its snapshot or with `HEAD`

**File:** `devscene-flow-host/tests/test_run_reports_row_commit.py` (`test_a_row_that_leaves_the_record_unchanged_makes_no_record_commit`) — "_reviewers_run(tmp_path, monkeypatch, _SKEPTIC_BLOCKER)"

The story index's first `Top risks:` entry names the likeliest failure: a record commit after a row that changed nothing, which would "retry a refused record after every later row". It also says Task 5 "proves it on a real drive". The story's constraint draws the line exactly there: *"A row that leaves the record's bytes as they were before it ran makes no record commit, even when an earlier refused commit left the record dirty."*

The end-to-end case written for that clause does not test that line. In `test_a_row_that_leaves_the_record_unchanged_makes_no_record_commit`, the branch review row's record commit succeeds. So by the time the skeptic row runs, the record equals `HEAD`. A `commit_row_reports` that compared with `HEAD` instead of with the `before` snapshot would also make no commit at the skeptic row, and the case would still pass. The only scenario that tells the two rules apart is the one the story names: a dirty record, left by a refused row commit, followed by a row that does not change it. No drive-level case sets that scenario up:

- `test_a_refused_row_commit_does_not_stop_the_drive`: the skeptic row after the refusal changes the record.
- `test_a_refused_row_commit_is_committed_by_the_drive_end_commit`: no row runs between the refused planning commit and the drive end.

The rule is pinned at function level by `devscene-flow-host/tests/test_run_reports.py` → `test_an_unchanged_dirty_record_makes_no_wrapper_call`, and the call site by `devscene-flow-host/tests/test_engine_run.py`. So nothing is broken today. The gap is only that the suite whose header claims to prove the clause on a real drive does not.

Confirmed by reading only. The proposed case below has not been run. Its expected order follows from `host/run_reports.py` (a refused commit of an **untracked** record leaves it in place) and `commands/run_driver.py` (on a park, `Observations.finish` commits first, then the drive-end `commit_run_reports`).

**Fix:** add one case to `devscene-flow-host/tests/test_run_reports_row_commit.py`, after `test_a_refused_row_commit_does_not_stop_the_drive`, reusing the file's existing helpers and literals:

```python
def test_a_row_that_leaves_a_refused_record_unchanged_does_not_retry_its_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _reviewers_run(tmp_path, monkeypatch, _SKEPTIC_BLOCKER)
    run.mark("refuse-once-run-reports")
    assert run.drive() == Answer(3, "stopped: park\n", ""), run.log()
    assert run.log().count(_NOT_COMMITTED) == 1, run.log()
    # The skeptic row left the dirty record as it found it, so only the drive end commits it,
    # after the observations.
    assert run.subjects()[:2] == [RUN_REPORTS_SUBJECT, OBSERVATIONS_SUBJECT]
    commits = _record_commits(run)
    assert len(commits) == 1, _history(run)
    assert _record_at(run, commits[0]) == _BRANCH_ONLY
```

With the snapshot rule, the skeptic row makes no wrapper call. The record's only commit is then the drive-end one, which is `HEAD`, after the observations commit. With a compare-to-`HEAD` rule, the skeptic row would commit the record before the park, and `HEAD` would be the observations commit, so the `subjects()[:2]` assertion fails.

Then extend the module docstring's first paragraph: after *"a row that leaves the record unchanged makes no record commit"*, add *", even when a refused row commit left it dirty"*.

Verify with the one file this fix edits, from the repository root:

```
bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports_row_commit.py
```
