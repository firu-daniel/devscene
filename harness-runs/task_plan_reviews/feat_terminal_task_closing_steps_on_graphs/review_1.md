# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_8_plan.md`: the bullet on the end drops the run reports commit at `E` and at a stop, and contradicts the bullet on the observations**
   The second Work bullet awaits `end_call` once after `run_engine`, "whether that returned, raised `AgentsNeeded` or `WaitNeeded`, or failed". The third bullet puts `end_call` and `commit_run_reports` only on the end with no `next_entry`, and closes with "An end at `E` runs none of this." Today `commands/terminal_run.py` → `_driven` calls `commit_run_reports` after every `run_engine` that returned, a hand-over at `E`, a park and a stop included. `devscene-flow-host/tests/test_terminal_task_run.py` states this in its docstring ("committed at every end, a stop before any row included") and holds it in `test_a_stop_names_its_file_and_commits_the_reports_left_uncommitted`; `devscene-flow-host/README.md` states it too. The task prompt keeps the run up to the end of its documentation phase as today.
   **Raised against:** "once `EngineOutcome` hands off with no `next_entry`: `end_call`, then `commit_run_reports`, then `end_drive` … An end at `E` runs none of this."
   **Must hold:** the task file states, without contradiction, that `end_call` follows every call, that `commit_run_reports` still follows every end but agents needed, a wait and a fault (`E`, a park and a stop included), and that `end_drive` alone is kept to a hand-off with no `next_entry`.
   **Class:** Wrong build
   **Failure:** If the implementer does what "An end at `E` runs none of this" says, then a typed run that stops, parks or ends at `next: E` leaves a run reports record uncommitted that today's command commits, and nothing in the task says whether the observations are suspended at `E`.
   **Fix:** In `task_8_plan.md`, reword the third Work bullet: after `end_call`, `commit_run_reports` runs at every end `run_engine` returned from, as today; only `end_drive`, with the note of its consumed pairs, is left out of an end at `E`. Add a Verification case for a refused reports commit retried at `next: E`.

2. **`task_4_plan.md`: the stated signature cannot apply the digest's own form rule**
   The rule for the digest compares the disk with "what `append_blocks` makes". `host/clarification_digest.py` → `append_blocks(existing, questions, clean)` takes a third argument, and the writer (`host/clarification_digest_step.py` → `_write_file`) builds it with `machine_path_cleaner(worktree=…, main_repo=…, home=…)`. `users_closing_changes(repo_root, state_dir, branch, *, observations, graphs)` and `runs_closing_changes(…)`, which Task 7 restates, carry neither the main checkout nor the home directory, and the task does not mention the cleaner. The form rule is the only one that answers for a digest a headless drive left, since only a typed run notes digests.
   **Raised against:** "the digest: the text is what `append_blocks` makes from `HEAD`'s text and the question files whose blocks the disk holds and `HEAD` does not"
   **Must hold:** the function that judges the digest has every input the writer used, so a digest the run wrote on either route is reproduced byte for byte, and each task that states or calls the signature states the same one.
   **Class:** Wrong build
   **Failure:** If the implementer builds `users_closing_changes` with the stated signature, then a digest that a headless drive killed before its commit left on disk, and that quotes a question naming a path in the main checkout, does not match the recomputed text, and the typed run that takes over asks the user about a file the run wrote.
   **Fix:** In `task_4_plan.md`, add the main checkout and the home directory to both functions' parameters (or one ready-made cleaner), and state that the digest rule uses the writer's `machine_path_cleaner`. Add a Verification case with a question that names a main-checkout path and no recorded digest. Restate the new signature in `task_7_plan.md`, and wherever Tasks 5, 6 and 8 supply its arguments.

## Should Fix
1. **`task_8_plan.md` and `task_19_plan.md`: "already finished" is also said of a run whose end-of-run checks are still going on.** `already_finished` is set by `run_engine` when no entry is open and no row ran. That also holds for the `run` typed after an end-of-run question was answered, and for one that goes on from a cut between a check's fix and its commit. Such a call commits fixes, or asks again, and still prints the note that the run was already finished, which Task 19 has the session tell the user. Print the note only when `end_drive` also had nothing to do: no question of the step answered, no record of a cut fix, no fix committed and no park.
2. **Story index, `## Scope register`: sites no derivation entry reaches.**
   - `plugin/instructions/terminal_walk.md`, which Task 19 changes, has no row.
   - `cli/templates/state-dir/scratch/README.md` and its self-adopted copy `harness-runs/scratch/README.md` have none either. Both say of the directory that nothing reads a probe file and count the named exceptions, and the plan adds a file there that the flow host reads (`scratch/session_observations/<branch>.md`). They would take `change` rows for Tasks 18 and 23.
   - A strictly wider entry A reaches all three: add the alternatives `action: done` and `Nothing depends on a probe file's name` to its pattern, over the same paths.
3. **`task_16_plan.md`: docstrings left stale.** `devscene-run-report/src/devscene_run_report/commands/run_summary.py` and `render/run_summary.py` say that the session of a flow typed in a terminal calls the command and commits the summary. After Task 8 that holds for a user-review round alone. The second file is already this task's target.
4. **`task_8_plan.md`: `**Depends on:**` leaves out Task 3**, which also edits `records/branch_artifacts.py`.
