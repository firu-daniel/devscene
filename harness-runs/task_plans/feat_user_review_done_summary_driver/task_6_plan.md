### Task 6 — Let the driver call `write-round`, flip `R5` and report its push

**Goal:** Let the three shared helpers the completion step uses take a user-review round: the summary script's verb, the flip of the round's last entry, and the report of a push that failed.

**Where this task stops.** The functions that use them are Task 8's. The entry's constant exists: `records/ledger.py` → `ROUND_COMPLETE_ENTRY` (`"R5"`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/summary_script.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py`
- `devscene-flow-host/tests/test_summary_script.py`
- `devscene-flow-host/tests/test_commit_points.py`
- `devscene-flow-host/tests/test_entry_ticks.py`

**Work:**

- [ ] **`summary_script.py`.** Add `WRITE_ROUND_VERB: Final = "write-round"`, and give `write_summary` the keyword `verb: str = WRITE_VERB`, used in the argument vector and in both `SummaryScriptError` messages. `write-round <branch>` prints the same first line, `written: <path>` or `unchanged: <path>`, then the round's section, and takes the round's number from the branch's ledger, so nothing else changes. The docstring names both verbs.
- [ ] **`commit_points.py`.** `_FLIPPABLE_ENTRIES` gains `ROUND_COMPLETE_ENTRY` last. The `ValueError` text ends *"RU, RG, R5s, R5o, R5c or R5, not '{entry}'"*. The module docstring's `flip_ledger_entry` bullet names the round-complete entry `R5` (`ROUND_COMPLETE_ENTRY`) last.
- [ ] **`entry_ticks.py`.** `PUSH_PROBLEMS` maps it to *"A run-summary commit could not be pushed"*, the text `D` has, and the docstring's list of steps names the round's.
- [ ] **Tests.** `test_summary_script.py`: with the round's verb the script is called `write-round feat_x` in the run copy, `written:` and `unchanged:` answers read as for `write`, and a non-zero exit's message opens `run-summary.sh write-round exited 2: `. `test_commit_points.py`: over `- [x] R5c. c\n- [ ] R5. Round complete\n`, flipping `R5` returns `True` and changes that mark alone, `R5c` untouched; each assertion of the refused-entry message carries the new list. `test_entry_ticks.py`: a `failed` push reported for `R5` adds one `silent-failure` observation with that problem text.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py` passes for each of the three test files, one command per file.
- `git grep -n '"write-round"' -- devscene-flow-host/src` prints the constant's line alone.
