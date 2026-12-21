### Task 16 — Describe the round's statistics row in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` describe a user-review round's statistics row where it describes the round's other rows, the phase table, the log prefixes and the agreement checks.

**Depends on:**

- Task 9: `StatisticsFunctions` takes `entry`, `artifact` and `require_change`, and `statistics_executor` is shared by both statistics rows.
- Task 10: `host/review_statistics_flow.py` → `REVIEW_STATISTICS_FLOW`, a leaf module importing nothing from `devscene_flow_host`, so that `host/phases.py` imports it without the cycle through `host/call_failures.py`; and `host/review_statistics_run.py` → `run_review_statistics_row`, the re-entry rule (a saved `Call` at `commit` while `HEAD` keeps `R5s` open is discarded and the writer runs again), and `unfinished_statistics_paths`.
- Task 11: `CORE_FOR_FLOW` gives the flow `plugin/instructions/user_review_fixes_instructions_core.md`, and `_FUNCTION_TABLES` gives it `STATISTICS_FUNCTIONS`.
- Task 13: `REVIEW_STATISTICS_PHASE`, the flow `user_review_branch_statistics`, owning `R5s` (`REVIEW_STATISTICS_ENTRY`) and narrating `[roundstats-drive] `, last in `PHASE_TABLES["user_review"]`. With `R5d` open the drive hands off at `R5d`. After the statistics it hands off at `R5o`. `check_tree` leaves out the statistics file while `HEAD` has `RG` resolved and `R5s` open.

**Where this task stops.** It edits the README only. The task run's statistics row is described as it is.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **The `host` row** of `## The layers` gains `run_review_statistics_row` and `unfinished_statistics_paths` (`host/review_statistics_run.py`) and `REVIEW_STATISTICS_FLOW` (`host/review_statistics_flow.py`, the flow name's leaf owner) beside the task statistics row's names, and `statistics_executor` beside `run_statistics_row`.
  - **Deviations from plan:** **Assumption:** the row's `host/phases.py` list also gains `REVIEW_STATISTICS_PHASE` after `REVIEW_RUN_GATES_PHASE`, since the list names every other `Phase` constant and the new paragraph names it. Reversible by deleting the name.
- [ ] **A new paragraph, A user-review round's branch statistics.**, after **A user-review round's Run gates.** It covers the row, its entry and prefix, what it reuses, what it does, its re-entry rule, and the path `check_tree` leaves out. In **A user-review round's Run gates.**, *"After a pass it ticks `RG`, and the drive hands off at the next open entry"* becomes: after a pass it ticks `RG`, and the drive goes on to the round's statistics row.
- [ ] **The phase table and check 15.** **The phase table.** lists the fifth user-review row after `REVIEW_RUN_GATES_PHASE`. **Check 15.**'s list of the ids and graphs it holds on the `user_review` engine gains `R5s` and `user_review_branch_statistics`.
  - **Deviations from plan:** **Assumption:** check 15's `user_review` list also gains `RG` and `user_review_run_gates`, which it lacked; leaving them out beside `R5s` would describe a table missing its fourth row. Reversible by deleting the two names.
- [ ] **Check 11 and the log prefixes.** **Check 11.** holds `user_review_branch_statistics.graph.json` to `STATISTICS_FUNCTIONS`. The log's prefix list and the `--log` row of the command-line table each gain the round statistics row's `[roundstats-drive] ` narration after the round Run gates row's.

**Verification:**

- `git grep -n "roundstats-drive" -- devscene-flow-host/README.md` shows the log list, the `--log` row and the new paragraph.
- Every module and constant the README names for the row is the name the code defines: `git grep -n -e "REVIEW_STATISTICS_PHASE" -e "REVIEW_STATISTICS_FLOW: Final" -e "run_review_statistics_row" -e "unfinished_statistics_paths" -- devscene-flow-host/src` reaches each one, `REVIEW_STATISTICS_FLOW` in the module the README names for it.
