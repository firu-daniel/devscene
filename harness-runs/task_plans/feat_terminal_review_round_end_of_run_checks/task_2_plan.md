### Task 2 — Let the end of a drive end a round

**Goal:** `end_drive` can be told that the drive ends a user-review round. It then records that the round's checks have passed, once they have, and in a checkout the user works in it first drops a record that an older run's cut-short fix left, so that no change the user made since then is committed as that fix's.

**Depends on:** Task 1, which gives `host/round_at_work.py` → `note_checks_passed(repo_root: Path, state_dir: str, branch: str) -> None`. It takes `RefusalStore`'s lock itself, so do not call it while holding that lock.

**What is there.**

- `host/drive_end.py` → `end_drive` runs, after a hand-off, the held-push check, `run_end_of_run_step` and the held-push check again. Its callers are `commands/run_driver.py` and `commands/terminal_run.py`.
- `host/end_of_run_record.py` → `EndOfRunRecord` holds a `RecordedTree`: `head`, the commit `HEAD` named when it was written, and the uncommitted changes of that moment. While it exists and is not `parked`, the step commits every path that has changed since.
- The record is the branch's, not the run's. A task run whose fix was cut short leaves one. If the user then starts a review round in place of that run, the record is still there at the round's end, and every file the user has changed in between would be committed as the old fix's, or put back when it is a workflow file.
- `records/ledger.py` reads a ledger's entries from the disk (`read_ledger_entries`) or from `HEAD` (`read_committed_ledger_entries`), and its parser over a text, `_entries`, is private. Nothing reads a ledger at another commit. `records/git_tracked.py` → `committed_file(repo_root, rel, *, commit="HEAD")` gives one path's raw bytes at a commit, or `None`, and runs nothing the working copy's git configuration names.

**Where this task stops.** No caller passes the new argument yet; Task 4 does. `run_end_of_run_step` itself does not change.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/tests/test_ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/drive_end.py`
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_record.py`
- `devscene-flow-host/tests/test_drive_end.py`
- `devscene-flow-host/tests/test_end_of_run_record.py`

**Work:**

- [ ] `records/ledger.py`: add the frozen dataclass `CommittedLedger`, with `header: LedgerHeader | None` and `entries: tuple[LedgerEntry, ...]`, and `read_ledger_at_commit(repo_root: Path, state_dir: str, branch: str, commit: str) -> CommittedLedger | None`. It takes the bytes from `committed_file(…, commit=commit)` and parses them with `parse_ledger_header` and `_entries`. It is `None` when the commit holds no ledger, and a `CommittedLedger` with `entries` `()` when the ledger there has no entry. Bytes that are not UTF-8 are a `RecordError` reading `<ledger path> at <commit>: not UTF-8 text`. A commit the repository lacks is git's failure, so the caller asks `holds_commit` first. State this rule in the module docstring, and that the reader has no bash reader.
- [ ] `end_of_run_record.py`: add `left_by_an_older_run(repo_root: Path, state_dir: str, branch: str) -> bool`. It is true when the branch's record names a commit the repository holds (`holds_commit`), and `read_ledger_at_commit` for that commit gives `None`, or another `header` than it gives for `HEAD`, or `entries` in which `ROUND_COMPLETE_ENTRY` is absent or its mark is not in `RESOLVED_VALUES`. This module only compares what the reader returns and parses no ledger text. A round's own record is always written after `R5` is committed. The answer is false with no record, with one that cannot be decoded, and with a commit the repository no longer holds, because then nothing shows whose it is. Like the rest of the module it takes no lock.
- [ ] `drive_end.py`: `end_drive` takes `ends_round: bool = False`. With it and `users_checkout`, before the step, a record for which `left_by_an_older_run` holds is cleared under `RefusalStore`'s lock. Without `users_checkout` nothing is cleared, so a headless round does as today.
- [ ] With `ends_round`, `note_checks_passed` is called last, only when the step passed and the second held-push check found nothing, so at no park. An `OSError` or a `RecordError` of it is ignored: a newer review file then waits for one more call.
- [ ] Update the docstrings of `end_of_run_record.py` and `drive_end.py`. In `end_of_run_record.py`, list under what cannot be told apart the two records nothing can be shown about: one that cannot be decoded and one whose commit is gone.

**Verification:**

- `test_ledger.py`, with `read_ledger_at_commit` added to the rule its docstring opens with: the header and the marks at an older commit while `HEAD` and the disk hold others; a commit with no ledger is `None`, while a ledger there with no entry is not; the exact `RecordError` for a ledger there that is not UTF-8.
- `test_end_of_run_record.py`: this round's own record; a task run's; an earlier round's; one written while `R5` was open; one that cannot be decoded; one whose commit the repository lacks; no record. Whether the record is `parked` changes no answer, so it needs no case.
- `test_drive_end.py`:
  - with `ends_round`, `passed` is recorded after a clean end, and not at each of the three parks (a push held before the checks, a parked step, a push held after the fixes);
  - without it nothing is recorded;
  - an older run's record is gone before the step runs with `users_checkout`, and still there without it.
- A `RecordError` out of `left_by_an_older_run`, the reader's included, propagates, as a git failure does elsewhere in the module.
