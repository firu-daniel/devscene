### Task 6 — Let a headless run clear away an interrupted test fix

**Goal:** When a headless run takes over a round in the middle of a fix of the interactive tests, have it put that half-made fix back before its gates, as it does for the round's other fixes, so that no later commit takes it.

**Depends on:** Task 2, which gives `review_test_round_fix_row(review_round, number)`; Task 5, after which such a fix is recorded by `host/open_fix.py` → `OpenFixStore` under that row's `park_label` when it starts, and the record is cleared when it lands.

**Why.** The start of a headless round marks an open `R4` `[-]`, starts no fix and goes on to the gates. A tracked file an implementer left changed would stop it at the working-tree check with a question, and a new file would go into the next test fix's commit, which takes every changed file. For the fixes of the plan and of the gates, `engine_run.py` → `_left_by_an_earlier_drive` already answers `WHOLE_TREE` and `True`, and the Run gates row then restores the run copy first.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_test_round_fix.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` — the docstring's list of who names interrupted paths
- `devscene-flow-host/tests/test_open_test_round_fix.py` (new)
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `unfinished_test_round_fix(repo_root, state_dir, branch, number) -> bool`, for user-review round `number`: `False` unless `R4` is open in `HEAD`'s ledger and `read_review_test_round(…).fixing` names a list; then `host/fix_item_entry.py` → `unfinished_fix` over `review_test_round_fix_row(number, last_failed)`. A list or a UI-test plan that cannot be read answers `False`: the headless run fixes nothing of it. The docstring states the rule, that a person's uncommitted edit is dropped with a started fix, as in the round's other fixes, and that a mark at `R4` in `HEAD` ends the question, because the start that set it already restored.
- [ ] In `_left_by_an_earlier_drive`, ask it right after `unfinished_update_paths`, for a headless drive only. `True` answers `(WHOLE_TREE,), True`. Bring the docstring's step 3 and the two lists of what the start reads in line.
- [ ] Tests of the function, one per answer: the started fix, an uncommitted review file of the first open finding with no record, no sign at all, `R4` marked in `HEAD`, a record of another test round, and a list that cannot be read.
- [ ] In `test_engine_run.py`, one headless case: with such a fix open, the setup row is handed `WHOLE_TREE` and the round Run gates row `fix_unfinished=True`.

**Verification:**

- `test_open_test_round_fix.py` and `test_engine_run.py` pass.
- With no such fix started, a headless drive's answers are those of before: no existing headless case of `test_engine_run.py` changes.
