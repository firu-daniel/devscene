### Task 6 — Let a headless run clear away an interrupted test fix

**Goal:** When a headless run takes over a round in the middle of a fix of the interactive tests, have it put that half-made fix back before its gates, as it does for the round's other fixes, so that no later commit takes it. This also holds when an earlier headless drive marked the tests skipped and ended before it put the fix back.

**Depends on:** Task 2, which gives `review_test_round_fix_row(review_round, number)` and `names_a_review_test_round_fix(unit)`; Task 5, after which such a fix is recorded by `host/open_fix.py` → `OpenFixStore` under that row's `park_label` when it starts, and the record is cleared when it lands.

**Why.** The start of a headless round marks an open `R4` `[-]` and commits that, starts no fix and goes on to the gates. A tracked file an implementer left changed would stop it at the working-tree check with a question, and a new file would go into the next test fix's commit, which takes every changed file. For the fixes of the plan and of the gates, `engine_run.py` → `_left_by_an_earlier_drive` already answers `WHOLE_TREE` and `True`, and the Run gates row then restores the run copy first: `host/review_gates_run.py` → `start_round_fixes`. The start itself restores nothing, so a drive that ends between the commit of the mark and that row, at a question, a held push or a kill, leaves the half-made fix in place. The sign of it therefore has to last until the restore, and to end with it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_test_round_fix.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_gates_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` and `devscene-flow-host/src/devscene_flow_host/host/open_fix.py` — docstrings only: who names interrupted paths, and who else writes and clears the record
- `devscene-flow-host/tests/test_open_test_round_fix.py` (new), `devscene-flow-host/tests/test_engine_run.py`, `devscene-flow-host/tests/test_review_gates_run.py`

**Work:**

- [ ] `unfinished_test_round_fix(repo_root, state_dir, branch, number) -> bool`, for user-review round `number`. It is `False` once `RG` is resolved in `HEAD`'s ledger, and when `read_review_test_round(…).fixing` names no list, or the list or the UI-test plan cannot be read: the headless run fixes nothing of it. `fixing` does not depend on `R4`'s mark. Otherwise, over `review_test_round_fix_row(number, last_failed)`:
  - With `R4` open in `HEAD`, it is `host/fix_item_entry.py` → `unfinished_fix`'s answer. When that is `True` with no record of an open finding of the list, as after an earlier version's session, it first writes the `park_unit` of the first open finding to `OpenFixStore`, so that the sign outlasts the commit of the mark.
  - With `R4` marked in `HEAD`, only the record counts: `True` when it is the `park_unit` of an open finding of the list, or cannot be decoded. An uncommitted review file is no sign then, because a restore keeps it.
- [ ] `clear_restored_test_round_fix(repo_root, state_dir, branch)`, in the same module, clears the record when `names_a_review_test_round_fix` holds for it or it cannot be decoded, and leaves any other, such as that of a fix of the gates. Both functions write and clear under `RefusalStore`'s lock. `review_gates_run.py` calls it in a headless drive right after `start_round_fixes` answered `True`, before the walk moves; after `False`, or at an earlier return, the record stays. The new module's docstring states these rules, and that a person's uncommitted edit made before the restore is dropped with a started fix, as in the round's other fixes, while one made after it is not.
- [ ] In `_left_by_an_earlier_drive`, ask `unfinished_test_round_fix` right after `unfinished_update_paths`, for a headless drive only. `True` answers `(WHOLE_TREE,), True`. Bring the docstring's step 3 and the two lists of what the start reads in line, and the docstring of `review_gates_run.py`.
- [ ] Tests in `test_open_test_round_fix.py`, one per answer: the started fix; an uncommitted review file of the first open finding with no record, which leaves the record; no sign at all; the mark at `R4` committed and nothing restored yet, `True`; the same after `clear_restored_test_round_fix`, with the review file still there, `False`; `RG` resolved; a record of another test round; and a list that cannot be read. One more shows that a record of a fix of the gates is not cleared.
- [ ] In `test_engine_run.py`, one headless case with such a fix open, once with `R4` open in `HEAD` and once with it marked: the setup row is handed `WHOLE_TREE` and the round Run gates row `fix_unfinished=True`. In `test_review_gates_run.py`, two cases with `fix_unfinished=True` and such a record: a drive that restores has cleared it, and one held by an open question of the gates keeps it.

**Verification:**

- `test_open_test_round_fix.py`, `test_engine_run.py` and `test_review_gates_run.py` pass.
- With no such fix started, a headless drive's answers are those of before: no existing headless case of `test_engine_run.py` changes.
