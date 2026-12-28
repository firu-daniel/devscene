### Task 1 — Know a round's uncommitted summary section as the run's

**Goal:** The guard that keeps a typed run's closing steps off the user's files recognises a user-review round's section of the run summary that an interrupted step of either route left on disk.

**What is there.**

- `host/closing_files.py` → `users_closing_changes(…, review_round=<n>)` names the uncommitted closing files that are the user's. A file is the run's when `ClosingFilesRecord` holds its digest, or by its own rule.
- The digest's rule makes the file again from `HEAD`'s text and the question files. It holds for a round as it is.
- The summary's rule, `_is_task_run_summary`, knows only one uncommitted `TASK_RUN_HEADING` section. It uses `host/users_changes.py` → `is_written_summary(repo_root, rel, heading)`, which the docs catalog run uses too, with `DOCS_CATALOG_HEADING`.
- A round's heading is `records/run_reports.py` → `REVIEW_ROUND_HEADING`, filled with its number.
- When a round's summary commit is refused and `HEAD` holds no summary, the file stays on disk untracked, and the next round adds its section below. So the uncommitted part can hold several sections.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/closing_files.py`
- `devscene-flow-host/src/devscene_flow_host/host/users_changes.py`
- `devscene-flow-host/tests/test_closing_files.py`

**Work:**

- [ ] With `review_round=<n>`, a changed summary is the run's when it is `HEAD`'s text, or a title line where `HEAD` has none, followed only by sections a run writes that `HEAD` does not hold: `TASK_RUN_HEADING`, `DOCS_CATALOG_HEADING`, or a round's heading with a number from 1 to `<n>`, each at most once. Without a round the rule stays as it is.
- [ ] Share the reading of the text after `HEAD`'s between the two rules in `users_changes.py`. `is_written_summary` answers its two present callers as before.
- [ ] Update the module docstring of `closing_files.py`: the summary's rule, and in the list of what cannot be told apart that an edit inside an uncommitted section counts as the run's.

**Verification:**

- `test_closing_files.py`, for round 2, with literal texts and no digest noted:
  - the run's: round 2's section after `HEAD`'s text; the same with no summary at `HEAD`; round 1's and round 2's sections both uncommitted;
  - the user's: a changed committed line; a section with another heading; round 3's section; a second section of round 2.
- The digest's rule gets no new case: the existing ones cover it, since the round changes nothing in it.
- The existing cases of the task run's rule pass unchanged.
