### Task 18 — Describe the round's docs row in the flow host's README

**Goal:** `devscene-flow-host/README.md` says that the driver runs a user-review round's docs phase, how, and when an engine session still takes the round over at `R5d`.

**Depends on:** Tasks 4 to 13, the code described. The names used below: `run_docs_row` (`host/docs_survey_run.py`), `run_review_docs_row` (`host/review_docs_run.py`), `REVIEW_DOCS_FLOW` (`host/review_docs_flow.py`), `REVIEW_DOCS_PHASE` (`host/phases.py`), `unfinished_docs_paths`, `put_back_docs_step` and `DocsPutBack` (`host/open_docs_step.py`), `REVIEW_DOCS_ENTRY` (`records/ledger.py`). Read each from the code before naming it.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] A paragraph **A user-review round's docs phase.** between the round's Run gates and its branch statistics, in the form of its neighbours. **What it reuses.**: the task run's functions, dispatches and graph shape, over `review_round_run(<n>)` and `R5d`. **What it does.**: the survey since the last section, the takeover, one commit per document, the index, and, before the tick, every file the step still has modified back at `HEAD`; a failure is logged and `R5d` ticked, and only a function that failed outright or a refused tick parks. **What an interrupted drive left.**: a saved call restarts at `check`, an uncommitted `R5d` tick is undone, and `check_tree` leaves out the step's files while `HEAD` has `RG` resolved and `R5d` open, a person's uncommitted edit of them then not being told apart. **Where the engine session takes over.**: at `R5d` for a committed list that cannot be read and a docs phase found off, and it then finishes the round without the end-of-run checks.
- [ ] `## The layers`, the `host` row, and the `host` bullet that describes each module: the new names above, the `run` and `entry` parameters where a module's description says "this run" for the task run alone, and the rows `run_single_row` serves.
- [ ] **The run driver.** and **A user-review round's start.**: the docs row among the round's rows and among those handed `row_ran`; `R5d` no longer an entry that always stops the driver; `check_tree`'s bullet gains the docs step's files between the test fix plan's and the statistics file. In **A user-review round's branch statistics.**, the sentence *"While `R5d` is open the drive hands off at `R5d` and the row does not run"* becomes the docs row's hand-off. In the fix row's bullet on `reopen_uncommitted_tick`, `R5d` joins the list.
- [ ] **The phase table.** and **Check 15.**: the row, its flow, entry, narration and resolved check; the ids with no row are `E` and `R4`; the hand-offs at a row's own open entry include `next: R5d`; and the closing sentence on the `user_review` engine's hand-offs.
- [ ] **Check 11.**, the log's list of narration prefixes and the `--log` row of the command-line table: the flow `user_review_docs_survey` and `[rounddocs-drive] `.

**Verification:**

- `grep -n "R5d" devscene-flow-host/README.md` shows no sentence that gives the round's docs phase to an engine session outside the two cases.
- Every name the new text uses is found by `grep` in the module it is attributed to.
- What the README says of the task run's docs row is unchanged.

**Deviations from plan:**

- The `records` row and the `records` bullet of `devscene-flow-host/README.md` changed too: `review_round_run` is listed, and `records/docs_targets.py` is described as reading the section of its `run`, because the new paragraph names that function and the old text covered the task run's section alone.
- The sentences on who writes the docs progress record, on the target list's commit and on the package's round rows (`## What it is`) name the round's docs row too, because each named the task run's row or the other round rows alone.
