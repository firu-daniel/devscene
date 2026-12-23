### Task 6 — Let the driver flip `R5d`, report its push and undo its uncommitted tick

**Goal:** Add the round's docs entry, `R5d` (`records/ledger.py` → `REVIEW_DOCS_ENTRY`), to the three places that hold the ledger entries the driver may tick.

Why the third place matters: a drive killed between the tick on disk and its commit leaves `R5d` ticked with no commit. The next launch's setup row commits the ledger as it is on disk, so the tick would land without the target list it belongs to, and the list left modified would then park the launch.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`
- `devscene-flow-host/tests/test_commit_points.py`
- `devscene-flow-host/tests/test_entry_ticks.py`
- `devscene-flow-host/tests/test_fix_item_entry.py`

**Work:**

- [ ] `commit_points.py`: `REVIEW_DOCS_ENTRY` in `_FLIPPABLE_ENTRIES` before `REVIEW_STATISTICS_ENTRY`, `R5d` before `R5s` in `flip_ledger_entry`'s `ValueError` text, and the entry named in the docstring's list.
- [ ] `entry_ticks.py`: `REVIEW_DOCS_ENTRY: "A docs-phase commit could not be pushed"` in `PUSH_PROBLEMS`, the text `DOCS_ENTRY` has.
- [ ] `fix_item_entry.py`: `REVIEW_DOCS_ENTRY` in `_RESOLVED_MARKS`, between `USER_REVIEW_RUN_GATES_ENTRY` and `REVIEW_DIGEST_ENTRY`, so `reopen_uncommitted_tick` reopens an `R5d` resolved on disk and open in `HEAD`. A mark `[-]` that `HEAD` holds stays. Name the entry in the docstring.
- [ ] Tests: flipping `R5d` leaves `R5s` and `R5` as they were; the two messages listing the entries carry `R5d`; `report_push` for `R5d` adds that observation; an uncommitted `R5d` tick is reopened with every other byte of the ledger kept, and a committed `[x]` and a committed `[-]` are not.

**Verification:**

- `tests/test_commit_points.py`, `tests/test_entry_ticks.py` and `tests/test_fix_item_entry.py` pass.

**Deviations from plan:** The plan names two messages listing the entries in the tests; `tests/test_commit_points.py` asserts the list in three (`P4`, `B` and `E` refused), and all three carry `R5d`.
