# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_14_plan.md` — the setup row commits an uncommitted `R3` tick under another subject, so `R3` never gets its own commit**
   Task 14 asks `unfinished_fix` before the gate, then runs the setup row with `WHOLE_TREE`. The undo of on-disk ticks (`restore_fix_files`) comes only later, in Task 11's drive start. The setup graph `user_review_setup` routes `write_ledger`'s `present` to `commit_ledger` on every launch, and `host/setup_functions.py` → `_commit_ledger` commits the ledger file as it is on disk, with the subject `chore: Add flow-progress ledger for <branch>`. The gate's `_record` commits the same file under `chore: Record graph hash for <branch>`.
   Two routes leave `R3` ticked on disk and not in `HEAD`, because `EntryLoopFunctions._flip` ticks the file before its commit:
   - the `close` commit is refused, the row parks at `close`, and the park is answered;
   - the driver is killed between the tick and the commit.

   After the setup row, `HEAD` holds `R3` `[x]`. On the killed route `fixes_resolved` holds and the row does not run. On the answered route `close` runs again and the wrapper answers exit 3. Neither makes the `chore: Flow progress R3 for <branch>` commit. `user_review_fixes_instructions_autonomous.md` → `## Override L` reads the history back to that commit, so it reads on into an earlier round and finds that round's `chore: Add UI-test plan for <branch>`.
   **Raised against:** "Keep the answer for the fix row, and when it is `True` hand the setup row the new `setup_functions.py` constant `WHOLE_TREE`."
   **Must hold:** no commit made before the fix row runs carries an `R3` tick, so `R3` always lands in its own `chore: Flow progress R3 for <branch>` commit, after a kill and after an answered `close` park alike.
   **Class:** Wrong behaviour
   **Failure:** If the run driver launches in a second round after an answered park at `close`, then its setup row commits the `R3` tick as `chore: Add flow-progress ledger for <branch>`, no `R3` commit exists, and the Done summary reports the first round's UI-test plan commit as this round's update.
   **Fix:** In `task_14_plan.md`, before the graph-change gate and the setup row, return an `R3` mark that is resolved on disk and open in `HEAD` to `[ ]`, leaving every other ledger line as it is (the gate reads its own uncommitted `- graph-hash:` line). Put the function that does it in the task that owns `host/fix_item_entry.py`, `task_10_plan.md`, and state its signature in both files. Add an engine case for each of the two routes that expects the `chore: Flow progress R3` commit, and name both routes in `task_16_plan.md`'s ledger-ticked-on-disk case.

2. **`task_14_plan.md` — the new `user_review` row breaks three existing cases of `test_core_agreement.py`, which no task updates for it**
   `phase_table_violations` reads `PHASE_TABLES` by default. Once Task 14 adds the second row:
   - `test_a_row_with_no_graph_is_found` compares a whole list and lacks the new `tables.user_review[1]` violation, `phase-table: flow 'user_review_fixes' has no graph to check`;
   - `test_a_setup_row_whose_flow_has_no_core_is_found` and `test_a_setup_graph_routing_a_ledger_is_found` each pass a hand-written graph mapping without `user_review_fixes`, so each gains that violation.

   Task 14 does not list the file. Task 13 edits it, but it lands first, and the expected list of the first case cannot change before the row exists. The cases that use `_real_graphs()` also need the new graph in that mapping.
   **Raised against:** "`devscene-flow-host/tests/test_phases.py`, `test_engine_run.py`, `test_setup_functions.py`, `test_run_driver_command.py`"
   **Must hold:** every existing test that reads `PHASE_TABLES` passes once the row is added, and each one that must change is a target of the task that changes it.
   **Class:** Wrong build
   **Failure:** If the implementer adds `FIX_ITEMS_PHASE` to the `user_review` table as Task 14 states, then `test_a_row_with_no_graph_is_found` and the two setup-row cases of `test_core_agreement.py` fail.
   **Fix:** Add `devscene-flow-host/tests/test_core_agreement.py` to `task_14_plan.md`'s `### Targets`, and to its bullet on the suites that name the table's rows: the new graph in the two hand-written mappings, and the `tables.user_review[1]` violation in the no-graph list. Have `task_13_plan.md` add the graph to `_real_graphs()`, and say in Task 14 that Task 13 last changed the file.

3. **`task_10_plan.md` — `unfinished_fix` answers `False` for two states an unfinished fix can be left in, and the round then parks on that fix's edits**
   This was a Should Fix in round 0. It is raised as a Must Fix because the task prompt states the behaviour as a requirement: the next launch "does not park on the edits the unfinished fix left behind".
   - **At `pick` after `no_work`.** The graph routes `commit`'s `no_work` to `pick`. The wrapper's exit 5 is reached exactly when the only changes are the index, the finding's own file and folder, and the review files. The finding file is tracked since the fix plan's commit, and the implementer writes its `**Deviations from plan:**` and `**Assumption:**` lines there. `pick` is also the one node where a PAUSE or the job's time stops the loop. The saved step is then a `Call` at `pick`, so step 3 answers `False` and never reaches step 4's evidence.
   - **No saved walk, before the first review.** The graph-change gate's `continue` discards the walk. When the setup row then parks in that drive, the next launch has no walk. A fix interrupted in its first implementer left source edits but no review file and no tick, so step 4 answers `False`.
   **Raised against:** "At `pick`, `push` and `close_push` the last fix is committed, so a modified file there is a person's"
   **Must hold:** `unfinished_fix` is `True` for every state in which the open fix left an edit, the return to `pick` after `no_work` and a discarded walk included, and stays `False` for a person's edit when no fix was started.
   **Class:** Wrong behaviour
   **Failure:** If a PAUSE stops the loop at `pick` after `commit` answered `no_work`, then the next launch finds the open fix's finding file modified, `unfinished_fix` answers `False`, and `check_tree` parks the round on the fix's own edit.
   **Fix:** In `task_10_plan.md`, decide from a record of the open fix that does not depend on the walk. For example, a per-branch JSON file in its own subdirectory of `<stateDir>/.flow_walker_state/`, written when a fix's first step starts, cleared when its commit lands, and untouched by the gate's `discard_walk`. State in `task_11_plan.md` which call writes and clears it. Add both states to the tests of `task_10_plan.md`, and the `no_work` then PAUSE case to `task_16_plan.md`.

## Should Fix
1. **`task_8_plan.md` — its first case no longer happens.** It says "The walk goes on at the `limit` node after an answered failure, with the fix iteration above 0." Since round 0's revision, Task 11 starts a fix parked at `limit` or `advance` again from `pick`, at iteration 0. Drop the case and the `reviews.latest` fallback for a fix iteration, or name the state that still reaches it.
2. **`task_18_plan.md` — one header passage becomes false and no bullet covers it.** `THE REMOTE STATE BUNDLE` in `cli/templates/scripts/lib/harness-run-lib.sh` says "Only planning is" carried and that "implementation-phase per-unit review folders never span a pause, which waits for a clean tracked tree". The third `**Work:**` bullet corrects only text that counts or lists the paths. Name this passage in it.
