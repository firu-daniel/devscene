### Task 2 — Keep an answer to its own fix and a check to its own round

**Goal:** The small pieces the typed fixes need: an answer raised at a push reaches no fix, and the screen check of an input file and the setup row can go on with the round being fixed when a newer review file has arrived.

**Why.**

- `FixItemAnswers` hands an answered question to the fix its text names. A question raised at `push` or `close_push` is raised after the commit, so the fix it names is already the next one. A task run typed in a terminal keeps such an answer from every agent.
- `require_screened_round` also refuses when a newer review file is on disk. That is right while a round is planned. Once its fixes have begun, a headless drive finishes the round and the newer one starts on a later run.
- An input file edited during the fixes is screened again by the setup row, whose `write_ledger` replaces the ledger whenever a newer review file is on disk. The round's open fixes would be dropped.

**Where this task stops.** It changes no caller. Tasks 3 and 5 call `require_screened_fixes`, Task 3 passes `undelivered`, and Task 5 calls `fixes_begun` and passes `fixing_round`. A headless drive keeps the defaults.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_item_answers.py`
- `devscene-flow-host/src/devscene_flow_host/host/screened_prompt.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/tests/test_fix_item_answers.py`
- `devscene-flow-host/tests/test_screened_prompt.py`
- `devscene-flow-host/tests/test_fix_item_entry.py`
- `devscene-flow-host/tests/test_setup_functions.py`
- `devscene-flow-host/tests/test_setup_run.py`

**Work:**

- [ ] `FixItemAnswers(…, undelivered: Collection[str] = ())`: a question raised at one of these nodes names no fix. `notes_for` never renders it, and `consumed(pending_nodes)` holds it once its node is not among `pending_nodes`, as for any question that names no fix.
- [ ] `require_screened_fixes(repo_root, state_dir, branch, number) -> None` in `screened_prompt.py`. It raises `PromptEdited`, with the messages `require_screened_round` uses, when round `number`'s own review file is missing, when a review file of round `number` or an earlier one is not screened as it is on disk, or when the task prompt exists and is not screened. A review file of a later round changes nothing.
- [ ] `fixes_begun(repo_root, state_dir, branch, number) -> bool` in `fix_item_entry.py`. It is true when `R3` is resolved in `HEAD`'s ledger, when round `number`'s fix plan index in `HEAD` has a ticked entry, or when `OpenFixStore`'s record is the `park_unit` of an entry of that index. The plan's writer leaves every entry open, so a tick there is a landed fix. A record that cannot be decoded counts as begun, as in `unfinished_fix`; a record of another round does not.
- [ ] `SetupRequest.fixing_round: int | None = None`, handed on to `SetupFunctions(…, fixing_round=…)`. With a number, `write_ledger` for the `user_review` engine never calls `write_round_ledger`: it answers `present` and leaves the ledger as it is, whatever newer review file is on disk. When round `number`'s own review file is missing it is a `RecordError` naming the file, which the graph turns into a question, so that a drive does not screen again without end.
- [ ] Update the docstrings of the five modules.

**Verification:**

- `test_fix_item_answers.py`: a question at `push` that names `Finding 2 of user-review round 1`, with and without `undelivered`, and its use once the walk has left the node; one at `commit` is delivered as before; an archived pair behaves the same.
- `test_screened_prompt.py`: each refusal with its whole message; a newer review file, screened or not, passes; a branch with no task prompt passes.
- `test_fix_item_entry.py`: `fixes_begun` for a committed plan with every entry open, for each of the three signs alone, for a tick on disk alone, and for a record of another round.
- `test_setup_functions.py`: `write_ledger` with `fixing_round=1` and a review file of round 2 on disk is `present` and the ledger keeps its bytes; without it, the newer round's ledger is written as today; with round 1's file missing, the failure names it.
- `test_setup_run.py`: the field reaches the row, so a walk from its start over a newer review file keeps the older round's ledger.
- The cases already in the five test files pass unchanged.

**Deviations from plan:**

- `records/review_rounds.py` and `tests/test_review_rounds.py` changed too, though they are not targets: `has_review_round` and `review_files(…, through=…)`. That module owns which round a file name is of, `_review_02.md` included, and both the screen check and the setup row need it.
- **Assumption:** in `fixes_begun`, a record that cannot be decoded counts only when `HEAD`'s index has an entry, as in `unfinished_fix`, which reads no record without one. No fix can have been picked before its plan is committed. Reversible: one condition in one function.
- **Assumption:** `fixing_round` does not switch off `skips_interactive_tests`, so a headless drive passing both would still mark an open `R4` skipped. Only a typed run passes `fixing_round`, and it never skips. Reversible: one condition in `_write_ledger`.
