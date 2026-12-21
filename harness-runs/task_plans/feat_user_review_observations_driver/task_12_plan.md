### Task 12 — Keep the round statistics drive suites on their subject once the observations row exists

**Goal:** The existing suites that drive a round's branch statistics end to end keep testing the statistics alone once Task 13 adds the observations row after it: their planted round ledger carries `R5o` `[x]`, so a drive past the statistics hands off at `R5c` and never walks the observations row.

**Why it is `[x]` and not open.** With `R5o` open, every statistics drive would also write and commit the round's closing observations, and each of those suites' commit lists and hand-offs would change for a step they do not test. With `R5o` `[x]` and no saved walk, the observations row is resolved and runs nothing (`host/engine_run.py` → `_function_row_resolved`), and the drive hands off at the ledger's first open entry, `R5c`. That holds before Task 13's row exists too: no row owns `R5o` yet, so the drive already hands off at the first open entry.

**Where this task stops.** It changes no source and adds no case. The new observations drive suites (Tasks 14 and 15) plant `R5o` open through the keyword this task adds. The Run gates, fix and UI-test plan drive suites hand off before the statistics and are not edited.

### Targets

- `devscene-flow-host/tests/review_gates_drive_run.py`
- `devscene-flow-host/tests/review_statistics_drive_run.py`
- `devscene-flow-host/tests/test_user_review_statistics_drive.py`
- `devscene-flow-host/tests/test_user_review_statistics_interruptions.py`

**Work:**

- [ ] **`review_gates_drive_run.py`.** `plant_round` gains the keyword `observations_mark: str = " "`, written as `R5o`'s mark in `_LEDGER_TEXT`, as `docs_mark` is written as `R5d`'s. The module docstring names it beside `docs_mark`.
- [ ] **`review_statistics_drive_run.py`.** `ReviewStatisticsRun.__init__` gains `observations_mark: str = "x"`, applied on both of its planting paths. With `docs_mark != " "` it passes it to `plant_round(docs_mark=…, observations_mark=…)`. With `docs_mark == " "`, where `plant_round` is not called and the planted ledger is `fix_item_drive_run.py`'s own `_LEDGER_TEXT` (`- [ ] R5o. Improvement observations resolved`), it rewrites that ledger's one `- [ ] R5o.` line to `- [<observations_mark>] R5o.` and commits `LEDGER` as a planted commit, as `tick` does, when `observations_mark != " "`; nothing else of that planted round changes, so its `R3`, `R5d` and other marks stay open and the case's other expectations are unchanged. `fix_item_drive_run.py` is not edited. The docstring says the round is planted with `R5o` as `observations_mark` gives it on both paths, `[x]` by default so a drive past the statistics hands off at `R5c`.
- [ ] **The two statistics suites.** Every expected hand-off `next: R5o` becomes `next: R5c`, the constants renamed to match (`_NEXT_R5O` → `_NEXT_R5C`), and each header line naming the hand-off says `R5c` and that `R5o` is planted `[x]`. An assertion on `R5o`'s mark after a drive expects `"x"`. Assertions on `R5s` and on every commit stay as they are. This includes `test_with_r5d_open_the_drive_hands_off_there_and_commits_the_statistics_once_it_is_ticked` (`docs_mark=" "`): its first drive still expects `_NEXT_R5D`, and its second, after `tick("R5d")`, expects `_NEXT_R5C`, which holds before Task 13 and after it because that path plants `R5o` `[x]` too.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_statistics_drive.py` and `… test tests/test_user_review_statistics_interruptions.py` pass.
- `git grep -n "next: R5o" -- devscene-flow-host/tests/test_user_review_statistics_drive.py devscene-flow-host/tests/test_user_review_statistics_interruptions.py` prints nothing.
