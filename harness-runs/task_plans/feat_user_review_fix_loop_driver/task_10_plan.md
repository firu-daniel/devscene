### Task 10 — Find and undo what an interrupted fix left behind

**Goal:** Tell whether a fix was interrupted, undo its edits, and tell when the round's fixes are really finished.

**Depends on:** Task 7, whose `uncommitted_reviews(repo_root, folder)` gives the review numbers `HEAD` does not hold. Task 9, which gives `fix_item_row(number)`, whose `park_label` names a fix `Finding <K> of user-review round <n>`.

A driver can be killed at any point. It can leave half-made source edits, an edited finding file, a plan index ticked on disk but not committed, or a ledger ticked on disk but not committed. Each would do harm on the next launch: the setup row parks on any modified tracked file, and a tick on disk would skip a fix that never landed. So what is finished is read from `HEAD`, never from the disk.

The saved walk cannot say whether a fix was started. A commit with no work leads back to `pick`, where a pause can stop the loop while the finding file still holds the implementer's edits. The graph-change gate's `continue` discards the walk altogether. So the started fix has a record of its own.

`restore-run-copy.sh` undoes edits outside the state directory and leaves the state directory alone. In a checkout that is not a run copy it changes nothing.

**Where this task stops.** It calls none of these functions. Task 11 writes and clears the record and calls `restore_fix_files`. Task 14 calls `reopen_uncommitted_tick`, `unfinished_fix` and `fixes_resolved`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_fix.py` (new), `host/fix_item_entry.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`, `records/readiness.py`
- `devscene-flow-host/tests/test_open_fix.py` (new), `test_fix_item_entry.py` (new), `test_ledger.py`, `test_readiness.py`

**Work:**

- [ ] `records/ledger.py`: `read_committed_ledger_entries(repo_root, state_dir, branch)`, the entries of the ledger `HEAD` holds. `records/readiness.py`: `read_committed_readiness(repo_root, index)`, the entries of the repo-relative index `HEAD` holds. Each reads through `records/git_tracked.py` → `committed_text`, shares its on-disk reader's parser and gives `()` when `HEAD` holds no such file.
- [ ] `host/open_fix.py`: `OpenFixStore(repo_root, state_dir, branch)`, built as `host/revision_findings.py` → `RevisionFindingsStore` is, with its file in `<stateDir>/.flow_walker_state/open_fix/`. It holds one text, the started fix's `park_unit(row, entry)`: `read() -> str | None`, `write(unit: str)`, `clear()`. `read` raises `ValueError` on a file it cannot decode. `write` and `clear` run only while the caller holds `RefusalStore`'s lock. `graph_change.discard_walk` does not touch it.
- [ ] `unfinished_fix(repo_root, state_dir, branch, row) -> bool`, which reads no walk, decided in this order:
  1. `False` when the index in `HEAD` is absent or has no open entry;
  2. `True` when the record cannot be decoded, or names a fix that is open in `HEAD`'s index. A record of a landed fix or of another round matches none;
  3. `True` when the record is lost but evidence is left: an uncommitted review file of the first fix open in `HEAD`, or an index tick on disk that `HEAD` does not have;
  4. otherwise `False`, so a person's edit parks.
- [ ] The rest of `host/fix_item_entry.py`:
  - `reopen_uncommitted_tick(repo_root, state_dir, branch) -> bool`: when the `R3` line is resolved on disk and open in `HEAD`'s ledger, rewrites that one mark to `[ ]` and answers `True`; otherwise it writes nothing and answers `False`. Every other ledger line stays as it is on disk, an uncommitted `- graph-hash:` line included. The file is replaced whole, through `records/atomic_file.py` → `replace_file`.
  - `restore_fix_files(repo_root, state_dir, branch) -> tuple[str, ...]` returns to `HEAD` every modified tracked file under the state directory, through `host/stale_review.py` → `restore_to_head`, except the branch's improvement observations file and its run reports record. It leaves untracked files alone, so the review files stay and still count.
  - `fixes_resolved(walker, repo_root, state_dir, branch, row) -> bool`: `R3` is resolved in `HEAD`'s ledger and `host/loop_entry.py` → `loop_resolved` holds.
- [ ] Tests over a planted git repository:
  - the two committed readers, each unreadable shape asserting the whole `RecordError` message. `test_ledger.py`: a committed ledger read while the disk holds other marks, `()` when `HEAD` holds none although the disk does, and one that is not UTF-8 (`<repo_root>/<ledger>: not UTF-8 text`). `test_readiness.py`: the same three for a committed index (`<repo_root>/<index>: not UTF-8 text`), and one with no readiness heading (`<repo_root>/<index>: no '## Phase 2 Readiness — Ordered Fix List' section`);
  - the record: written, read, cleared, undecodable, and kept by `discard_walk`;
  - `unfinished_fix`: a started fix whose saved walk is a `Call` at `pick` after `no_work`, with only its finding file modified; a started fix with a source edit, no review file and no saved walk; a record of a landed fix and one of another round; each piece of evidence alone; a person's edit with no fix started;
  - an `R3` tick on disk only, which is not resolved and is reopened beside an uncommitted `- graph-hash:` line that stays, and a committed `R3` tick, which is left alone;
  - a restore that keeps the two records and an untracked review file.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_item_entry.py`, and the same for `tests/test_open_fix.py`, `tests/test_ledger.py` and `tests/test_readiness.py`, pass.
- The docstring of `fix_item_entry.py` says what cannot be told apart: while a started fix has not landed, a person's uncommitted edit is dropped with the fix's own.

**Deviations from plan:**

- `OpenFixStore.write` goes through `records/atomic_file.py` → `replace_file`, the shared whole-file writer, instead of copying `RevisionFindingsStore`'s own temporary-file code.
- **Assumption:** `restore_fix_files` leaves alone a staged file that `HEAD` does not hold, although `modified_tracked_files` lists it. `restore_to_head` would delete it, and a commit killed after staging leaves the fix's review files in that state, so the review count would be lost. Reversible: one filter in one function.
- **Assumption:** in `unfinished_fix`, an index on disk that is missing or unreadable counts as having no tick, so with no record and no review file the change parks as a person's edit instead of raising. Reversible: one `except` in one helper.
- **Assumption:** the evidence in step 3 is also read when a record exists but names a landed fix or another round, since such a record says nothing about the fix now open. Reversible: one condition.
