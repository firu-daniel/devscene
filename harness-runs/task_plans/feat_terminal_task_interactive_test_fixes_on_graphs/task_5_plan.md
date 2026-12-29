### Task 5 — Note a finding that was closed without a fix

**Goal:** Have the closing step of a task run add one observation, with its cause, for each finding of the interactive tests that was closed without a fix, and keep what a session had noted about earlier ones. Until now the session wrote these entries itself.

**Where this task stops.** The step's other entries stay as they are. `read_unit_commits`, which `devscene-run-report` reads the run summary's list from, does not change, so the summary stays as it is.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py`
- `devscene-flow-host/src/devscene_flow_host/host/closing_observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/observations_step.py`
- `devscene-flow-host/tests/test_unit_commits.py`, `devscene-flow-host/tests/test_closing_observations.py`, `devscene-flow-host/tests/test_observations_step.py`

**Work:**

- [ ] `unit_commits.py`: `qa_fix_commits(commits: Sequence[BranchCommit]) -> tuple[UnitCommit, ...]` keeps the commits labelled `QA finding <K>`, each with its body record, read as the other unit commits are.
- [ ] `closing_observations.py`: `unfixed_finding_entries(repo_root, state_dir, branch, log) -> tuple[ClosingEntry, ...]`, one entry per commit of `qa_fix_commits` that has a `disposition`, is not `already_passing`, and changes a merged index of this run: `merged_index_path` for each round from 1 to `read_test_round(…).failed`.
  - The heading is exactly `QA finding <K> was closed without a fix (<short SHA>)`, the one sessions have used until now.
  - The category is `agent-contract`. The evidence gives the short SHA, the finding, *the cause recorded on the commit* and the cause itself. The cost is `one finding closed without a fix`.
  - A `RecordError` or an `OSError` is one `log` line in the form of `NOT_DERIVED_LINE` and no entry.
- [ ] `observations_step.py`: `_write_task_run` adds these entries with `add_once` after it took over the session's notes. A session's own note of the same commit has the same heading and therefore stands, and a second run of the step adds nothing. When the notes cannot be read, the entries are added all the same and the failure is still logged as `NOT_WRITTEN_LINE`. A user-review round's step does not change.
- [ ] Tests: the label and its record; a commit whose index is another review's is left out; an `already passing` one is left out; two rounds that each have a Finding 1 closed without a fix give two entries; a session's note of one of two such commits stands and only the other gets an entry; the step run twice leaves each once.

**Verification:**

- The three test files pass.
- `devscene-run-report` has no changed file, and `read_unit_commits` still keeps no `QA finding`.
