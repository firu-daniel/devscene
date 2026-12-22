### Task 16 — Describe the round's completion row and end-of-run checks in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` state the round's completion row as it states the round's digest row, that the end-of-run checks follow it, and when an engine session still takes over.

**Depends on:** the code it describes:

- Task 5: `check_completion(…, engine=…)` and `TERMINAL_ENTRIES` (`host/completion_check.py`); `incomplete_park`'s `entry`; `run_single_row`'s `terminal_entry`.
- Task 6: `write_summary`'s `verb`, `WRITE_ROUND_VERB`.
- Task 7: `host/put_back.py` → `put_back_to_head`.
- Task 8: `RunCompleteFunctions`' keyword `engine`; for a round, a failed write or commit leaves no summary modified or staged.
- Task 9: `host/review_complete_flow.py` → `REVIEW_COMPLETE_FLOW`; `host/review_complete_run.py` → `run_review_complete_row`, `RERUN_LINE`, `RECHECK_LINE`.
- Task 11: `host/phases.py` → `REVIEW_COMPLETE_PHASE`, owning `R5` (`records/ledger.py` → `ROUND_COMPLETE_ENTRY`), narrating `[roundcomplete-drive] `, last in the `user_review` table, handed `EngineRequest.row_ran`.
- Task 12: the end-of-run step runs on either engine's `done`; `host/end_of_run_record.py` → `unfinished_end_of_run`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A new paragraph, A user-review round's completion.**, directly after the round digest paragraph and its bullets, in its form: the row, its flow, entry, prefix and runner, and that a task run's row is unchanged; **What it reuses.** (the task run's functions and `RUN_COMPLETE_FUNCTIONS` over the `user_review` engine, no agent, the core the agreement checks hold it to); **What it does.** (the check, whose failure alone parks and leaves `R5` open; the section written by the main checkout's `run-summary.sh write-round` and committed with `R5` and the push; `R5` alone on a failure or with nothing to commit; earlier sections untouched); **What an interrupted drive left.** (both re-entry rules with their lines, the reopened tick, the summary left out of the tree check with its accepted cost, moved here from the digest paragraph's bullet and naming either writer, and the clean tree after a failure); **The end-of-run checks.** (the step after the drive-end commits, the tree check leaving every path out while the record exists, with that accepted cost, and no closing label).
- [ ] **What the row makes false.** The digest paragraph's **Where the engine session takes over.** becomes **What runs next.**, the completion row. The round-start paragraph's lead goes on to the completion and says an engine session takes over at `R4` or `R5d` while that is open and at `RG` when the gates leave it open, and finishes the round then; *"QA, the docs phase and `R5` are the engine session's"* and its *"`R5` after the digest"* go. *"A round runs no end-of-run step"* goes, its closing-label half kept. The `check_tree` bullet gains the run summary and the end-of-run step.
- [ ] **The end-of-run statements.** Where **The run driver.** says when `run_end_of_run_step` runs, it names both engines; so does the exit-`0` row's *"on the `task` engine's `done`"*. The record's bullet under what the host keeps says that a round's tree check reads it.
- [ ] **The lists.** `## The layers`' `host` row and the `host` bullet that names each step's functions gain the new modules and names, and the bullet's texts on `check_completion`, `incomplete_park`, `write_summary` and `RunCompleteFunctions` cover a round. **The phase table.** gains the row last in the `user_review` list, among the rows `_function_row_resolved` answers, and in its list of ids with no row. The rows `row_ran` is handed to gain it. **Check 15.** gains `R5` and the graph. **Check 11.** gains the graph beside `task_run_complete.graph.json`. The log's prefix list and the `--log` row gain `[roundcomplete-drive] ` after `[rounddigest-drive] `.

**Verification:**

- `git grep -n -o "roundcomplete-drive" -- devscene-flow-host/README.md` prints a match in the new paragraph, the phase table, the log's prefix list and the `--log` row.
- `git grep -n -e "A round runs no end-of-run step" -e "which is the engine session's" -- devscene-flow-host/README.md` prints nothing.
- Every module, function and constant the new text names exists: grep each in `devscene-flow-host/src`.

**Deviations from plan:**

- The plan lists neither `## What it is`'s list of the `user_review` engine's steps, **The run driver.**'s list of its rows, nor the `--engine` row. Each stopped short of the round's completion, so each now reaches it.
- The completion bullet says a function that failed outright and a refused tick also park, beside a failed check: the plan's "whose failure alone parks" does not match `host/run_complete_step.py` or the graph.
