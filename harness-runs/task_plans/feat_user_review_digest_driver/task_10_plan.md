### Task 10 — Keep the round statistics and observations drive suites on their subject once the digest row exists

**Goal:** The suites that drive a round's branch statistics and its closing observations end to end keep testing those steps alone once Task 11 adds the digest row: their planted ledger carries `R5c` `[x]`, so a drive past them hands off at `R5`.

**Why it is `[x]`.** With `R5c` open, each of those drives would also run the digest step, and its commit lists would change for a step it does not test. With `R5c` `[x]` and no saved walk the digest row is resolved and runs nothing, and the drive hands off at the first open entry, `R5`. That already holds before Task 11's row exists.

**Where this task stops.** It changes no source and adds no case. Tasks 12 and 13 plant `R5c` open through the keyword this task adds. The Run gates, fix and UI-test plan suites hand off earlier and are not edited, and neither is `fix_item_drive_run.py`.

### Targets

- `devscene-flow-host/tests/review_gates_drive_run.py`
- `devscene-flow-host/tests/review_statistics_drive_run.py`
- `devscene-flow-host/tests/review_observations_drive_run.py`
- `devscene-flow-host/tests/test_user_review_statistics_drive.py`
- `devscene-flow-host/tests/test_user_review_statistics_interruptions.py`
- `devscene-flow-host/tests/test_user_review_observations_drive.py`
- `devscene-flow-host/tests/test_user_review_observations_interruptions.py`

**Work:**

- [ ] **`review_gates_drive_run.py`.** `plant_round` gains the keyword `digest_mark: str = " "`, written as `R5c`'s mark in `_LEDGER_TEXT`, as `observations_mark` is `R5o`'s; its docstring and the module's name it.
- [ ] **`review_statistics_drive_run.py`.** `ReviewStatisticsRun.__init__` gains `digest_mark: str = "x"`, applied on both planting paths: passed to `plant_round` where `docs_mark != " "`, and otherwise written over the planted ledger's one `- [ ] R5c.` line in the same edit and commit that writes `R5o`'s mark, when either mark is not `" "`. The docstring says that both marks are `[x]` by default, so a drive past the statistics hands off at `R5`.
- [ ] **`review_observations_drive_run.py`.** `ReviewObservationsRun.__init__` gains `digest_mark: str = "x"`, passed to `super().__init__` and to both rounds it plants; its `plant_round` override takes `digest_mark` and passes it on. The docstring says so.
- [ ] **The four suites.** Every expected hand-off `next: R5c` becomes `next: R5`, `_NEXT_R5C` becomes `_NEXT_R5`, a test name saying `r5c` says `r5`, and each header or helper line naming the hand-off says `R5` and that `R5c` is planted `[x]`. Every other assertion stays as it is.

**Deviations from plan:**

- `ReviewObservationsRun.__init__` no longer passes `docs_mark` to `super().__init__`. Its rounds are deferred there, so with `docs_mark=" "` and `digest_mark="x"` the parent's ledger edit would run on a ledger not planted yet. `docs_mark` still reaches both rounds it plants.

**Verification:**

- Each of the four suites passes on its own, through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -n "next: R5c" -- devscene-flow-host/tests/test_user_review_statistics_drive.py devscene-flow-host/tests/test_user_review_statistics_interruptions.py devscene-flow-host/tests/test_user_review_observations_drive.py devscene-flow-host/tests/test_user_review_observations_interruptions.py` prints nothing.
