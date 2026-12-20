### Task 10 — Find and undo what an interrupted fix left behind

**Goal:** Tell whether a fix was interrupted, undo its edits, and tell when the round's fixes are really finished.

**Depends on:** Task 4, whose graph `user_review_fixes` has the nodes `pick`, `limit`, `implement`, `review`, `advance`, `commit`, `push`, `close` and `close_push`. Task 7, whose `uncommitted_reviews(repo_root, folder)` gives the review numbers `HEAD` does not hold. Task 9, which gives `fix_item_row(number)`.

A driver can be killed at any point. It can leave half-made source edits, an edited finding file, a plan index ticked on disk but not committed, or a ledger ticked on disk but not committed. Each would do harm on the next launch: the setup row parks on any modified tracked file, and a tick on disk would skip a fix that never landed. So what is finished is read from `HEAD`, never from the disk.

`restore-run-copy.sh` undoes edits outside the state directory and leaves the state directory alone. In a checkout that is not a run copy it changes nothing.

**Where this task stops.** The setup row and the drive that call these functions are Tasks 11 and 14.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/tests/test_fix_item_entry.py` (new), `test_ledger.py`

**Work:**

- [ ] `records/ledger.py`: `read_committed_ledger_entries(repo_root, state_dir, branch)`, the entries of the ledger `HEAD` holds, sharing `read_ledger_entries`' parser; `()` when `HEAD` holds none.
- [ ] `unfinished_fix(walker, repo_root, state_dir, branch, row) -> bool`, decided in this order:
  1. `False` when `R3` is resolved in `HEAD`'s ledger, or when the plan index is not in `HEAD`;
  2. `True` for a saved walk the store cannot read, since a drive was running;
  3. with a saved step, `True` exactly when its node is `limit`, `implement`, `review`, `advance`, `commit` or `close`. At `pick`, `push` and `close_push` the last fix is committed, so a modified file there is a person's;
  4. with no saved walk, `True` only on evidence: an uncommitted review file of the first fix open in `HEAD`, or an index or ledger tick on disk that `HEAD` does not have. Otherwise `False`, so a person's edit parks.
- [ ] `restore_fix_files(repo_root, state_dir, branch) -> tuple[str, ...]` returns to `HEAD` every modified tracked file under the state directory, through `host/stale_review.py` → `restore_to_head`, except the branch's improvement observations file and its run reports record. It leaves untracked files alone, so the review files stay and still count.
- [ ] `fixes_resolved(walker, repo_root, state_dir, branch, row) -> bool`: `R3` is resolved in `HEAD`'s ledger and `host/loop_entry.py` → `loop_resolved` holds.
- [ ] Tests over a planted git repository: every saved node; a `Stop` and an `Interrupt` as well as a `Call` and a `Dispatch`; a missing and an unreadable walk; each piece of evidence alone; a ledger ticked on disk only, which is not resolved; a restore that keeps the two records and an untracked review file.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_item_entry.py`, and the same for `tests/test_ledger.py`, pass.
- The module docstring says what cannot be told apart: while a fix is unfinished, a person's uncommitted edit is dropped with the fix's own.
