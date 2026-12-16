### 1. The driver's docstring says the drive-end commit picks up a refused row commit's record, which is false once `HEAD` holds the record

**File:** `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` (module docstring) — "so this drive-end commit commits whatever those left uncommitted, a refused row commit's record included."

This branch adds that sentence. It says the drive-end `commit_run_reports` commits the record that a refused row commit left behind. That is true only when the record is **untracked**. When `HEAD` already holds the record, a refused commit puts the record back to its `HEAD` bytes before the next row runs. The refused row's reports are then gone, and the drive-end commit has nothing to commit.

That tracked case is the usual one. The record is tracked on every drive after the first one's drive-end commit, and on every row after the first row commit that landed in the same drive. For example, if the planning row's commit lands and the branch review row's commit is refused, the branch review row's reports are discarded. They are not committed at drive end.

**Proof** (read, not executed):

- `host/run_reports.py` → `commit_run_reports`: a `CommitPointError`, `RecordError` or `OSError` from `commit_artifact`, or a `landed_wrong_reason`, returns `await _not_committed(...)`.
- `host/run_reports.py` → `_not_committed` calls `_put_back_committed`. That function reads `committed_bytes(worktree, rel)`, and when the result is not `None` it runs `replace_file(worktree / rel, committed)`. The module docstring says the same thing: "after the record goes back to its bytes at `HEAD` … an untracked record stays."
- `commands/run_driver.py` → `main`'s `finally` then calls `commit_run_reports`. That call finds `held == committed` and returns `None` without calling the wrapper.
- The only drive-level case behind the sentence is `tests/test_run_reports_row_commit.py` → `test_a_refused_row_commit_is_committed_by_the_drive_end_commit`. It refuses the **first** record commit, while the record is still untracked. No case refuses the commit of a record that `HEAD` already holds.

This is within the task prompt's goal, which allows losing "at most one row's reports". So the behaviour is acceptable. The finding is only that the module's own statement of the rule overstates what the drive-end commit recovers. Grade: Should Fix. It is a false sentence in a docstring, and it gives no step that fails (`finding_grades.md` → `## Never a Must Fix on its own`).

**Fix:** in `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`'s module docstring, replace

```
so this drive-end commit commits whatever those left uncommitted, a refused row
commit's record included.
```

with

```
so this drive-end commit commits whatever those left uncommitted: a record a refused row
commit left untracked, never the reports of a row whose refused commit put the record back to
its bytes at `HEAD`.
```

Re-wrap the paragraph to the 100-column line length. Nothing else changes. This edit is docstring-only, so no test file is owed. To verify it, run the package lint, from the repository root:

```
bash scripts/python-service.sh --package devscene-flow-host lint
```
