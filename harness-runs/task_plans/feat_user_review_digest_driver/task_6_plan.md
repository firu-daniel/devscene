### Task 6 — Name the round's digest entry and let the driver flip it

**Goal:** Give the round's clarification-digest ledger entry, `R5c`, its one constant, and let the shared flip and push-report helpers take it.

**Where this task stops.** It adds the name and the two tables' rows. The functions that use them are Task 7's, the tick-reopen rule Task 9's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py`
- `devscene-flow-host/tests/test_commit_points.py`
- `devscene-flow-host/tests/test_entry_ticks.py`

**Work:**

- [ ] **`records/ledger.py`.** After `REVIEW_OBSERVATIONS_ENTRY`, add `REVIEW_DIGEST_ENTRY: Final = "R5c"`, with a comment in the form of the one above it, quoting the template line's opening *"- [ ] R5c. Clarification digest resolved …"*.
- [ ] **`host/commit_points.py`.** `_FLIPPABLE_ENTRIES` gains it last. The `ValueError` text ends *"RU, RG, R5s, R5o or R5c, not '{entry}'"*. The module docstring's `flip_ledger_entry` bullet names the round's clarification-digest entry `R5c` (`REVIEW_DIGEST_ENTRY`) last.
- [ ] **`host/entry_ticks.py`.** `PUSH_PROBLEMS` maps it to *"A clarification-digest commit could not be pushed"*, the text `Dc` has.
- [ ] **Tests.** In `test_commit_points.py`, a case after the `R5o` one: over `- [x] R5o. o\n- [ ] R5c. Clarification digest resolved\n- [ ] R5. r\n`, flipping `R5c` returns `True` and leaves `R5` open; every assertion of the refused-entry message carries the new list, and the header names the entry. In `test_entry_ticks.py`, a case that a `failed` push reported for `R5c` adds one `silent-failure` observation with that problem text.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` and the same command with `tests/test_entry_ticks.py` pass.
- `git grep -n '"R5c"' -- devscene-flow-host/src` prints the constant's line alone.
