# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_14_plan.md` — the new table row breaks four existing suites that no task edits**
   Task 14 adds a row to `PHASE_TABLES["task"]`, which changes the task engine's graph digest and adds a resolved-row narration line to every headless drive. Task 15 names that line itself, but its only test target is `tests/test_engine_run.py`. These suites hold the old table as literals and are in no task's `### Targets`:
   - `devscene-flow-host/tests/test_run_driver_command.py`: `_RUN_FLOWS` lists the 13 hashed flows by hand and feeds `run_digest`; two cases compare the whole log, where `phase task_skeptic_review: resolved` is directly followed by `phase task_run_gates: resolved`.
   - `devscene-flow-host/tests/test_run_driver_walk.py`: the same `_RUN_FLOWS` and one whole `[run-drive]` log.
   - `devscene-flow-host/tests/test_run_driver_control.py`: the same `_RUN_FLOWS`, written into the planted ledger's `- graph-hash:` line.
   - `devscene-flow-host/tests/test_terminal_round_starts.py`: `_TASK_WALKS` lists the task flows by hand and is compared with `set(walks)`, while `round_planning_run.py` → `_plant_finished` plants a walk for every row of the table.
   Task 18's open target ("any other suite there that expects a hand-over at `E` with nothing tested") reaches none of them: they are headless drives and a user-review round. Its verification "No user-review suite changes" also speaks against the edit `test_terminal_round_starts.py` needs.
   **Raised against:** "`phases.py`: `INTERACTIVE_TESTS_PHASE`, flow `task_interactive_tests`, entry `E`, narration `[tests-drive] `, between the skeptic review and the Run gates row of the task engine."
   **Must hold:** Every existing suite that states the task engine's flows, its digest or its resolved-row narration as literals is a named target of a task that brings it in line with the thirteen-row table.
   **Class:** Wrong build
   **Failure:** If the implementer adds the row as Task 14 states and edits only the listed targets, then `test_run_driver_command.py`, `test_run_driver_walk.py`, `test_run_driver_control.py` and `test_terminal_round_starts.py` fail, the first three because the planted `graph-hash` no longer matches the run's graphs.
   **Fix:** In `task_14_plan.md`, add the four files to `### Targets` and one Work bullet: add `task_interactive_tests` between `task_skeptic_review` and `task_run_gates` in each `_RUN_FLOWS` and to `_TASK_WALKS`, and add `[run-drive] phase task_interactive_tests: resolved` between the same two lines in the whole-log expectations. Change the expectations and add no case. State that these suites pass only once Task 15 has given the row its runner. In `task_18_plan.md`, word the verification "No user-review suite changes" so that it does not contradict the one literal in `test_terminal_round_starts.py`.

2. **`task_10_plan.md` — a dev server that could not be checked may reach the committed observations twice**
   The task prompt asks for "a dev server that could not be checked" "once each, also when several sessions took part", in the same sentence as the blocked test. Today's session notes that fact in its notes file (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override I`: "a dev server whose liveness was not verified") and is given no heading for it. `note_unchecked_server` only calls `add_once`, which compares the `## <problem>` line alone, and `host/observations_step.py` → `_take_over_session_notes` later adds the session's note under its own heading. The rule added in this round covers the blocked test only.
   **Raised against:** "`note_unchecked_server(observations)`: `tooling-gap`, problem `The dev server of the interactive tests could not be checked`, with the reason that the process table could not be read."
   **Must hold:** An unchecked dev server is in the committed observations file once, also when a session noted it from today's instructions before the flow host took the tests over.
   **Class:** Wrong behaviour
   **Failure:** If the flow host runs `note_unchecked_server` on a branch whose session already noted the unverified dev server under a heading of its own, then the committed observations file holds two entries for that one problem.
   **Fix:** In `task_10_plan.md`, give `note_unchecked_server` the arguments `repo_root`, `state_dir` and `branch`, and have it add nothing when a note of the session's already reports an unverified server. State the rule by which such a note is recognised, with its limit, as the file does for a blocked test, and add a case for a free heading and one for a note about the server that does not report it unverified. Restate the new signature in the `**Depends on:**` line of `task_11_plan.md`. In `task_23_plan.md`, extend the last Work bullet so that the first session also noted the unverified server under a heading of its own, and assert exactly one entry for it.

## Should Fix
1. **`task_6_plan.md`, `task_12_plan.md` — the quoted log is not the server's.** The shipped wrapper prints only `STARTING:` and `LOG: <path>` and sends the server's output to that path (`cli/templates/scripts/start-dev-server.sh`). The "last lines of its log" are then those two lines, not why the server failed. Follow a `LOG:` line of the command's output where there is one.
2. **`task_6_plan.md` — the server's environment is not stated.** The gate round runs the run copy's code under `host/agent_flags.py` → `session_env`. Say that the dev server gets the same environment.
3. **Story index, `## Scope register` row 28 — the reason for `docs/development.md` does not hold.** Its Gate 3 paragraph lists by path every graph that `npm run validate:graphscene-schema` validates, and Task 30 adds one. Make the row `change` and give the sentence to Task 30 or 32.
4. **Task files 5, 6, 7, 12 and 13 — signatures are left out.** `stop_dev_server(...)`, `ensure_dev_server(..., halted, call_ends)` and `merged_index_text(...)` are defined with an ellipsis, and their consumers name them without parameters. State the parameters on both sides, and whether `stop_dev_server` is a coroutine: Task 13 awaits it, Task 16 calls it from the command.
5. **`task_26_plan.md` — `**Depends on:**` names a later task.** "Task 27 writes the file step 6 of the command reads" is no dependency of Task 26. Move the sentence to a **Where this task stops** line.
6. **`task_18_plan.md` — an open target.** "any other suite there that expects a hand-over at `E` with nothing tested" leaves the target list to the implementer. Name the suites.

## Nice to Have
1. **Story index, `## Scope register` — row `9a` stands before row `9`.** Number the rows in one series.
