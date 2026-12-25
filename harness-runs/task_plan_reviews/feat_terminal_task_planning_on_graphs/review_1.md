# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_18_plan.md`: the ask-vs-assume policy is kept as it is, but it cites a subsection the same task removes**
   In `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`, the **Park-and-ask only for:** bullet ends "These go to the user live, through ``### `<escalate>` / `<ask>` — the clarification reroute`` above." The task's fourth `**Work:**` bullet removes that subsection and allows one change to the policy only, the convergence summary. `plan_orchestration_instructions_autonomous.md`, both autonomous user-review files and `plugin/agents/layer-implementer.md` send their readers to this policy. The task's own checks miss the dangling reference: the first `git grep` looks for `Override [2-7]`, and the second looks for the file's name, which a reference inside the file does not carry.
   **Raised against:** "The planning file loses its bindings table, the reroute and hand-off subsections and Overrides 2 to 7. `## Ask-vs-assume policy` stays as it is, but for the convergence summary it names, which is now the run summary."
   **Must hold:** After the task, every section the planning file cites exists. The policy says how a question reaches the user without naming a removed subsection, in words that hold for each flow that cites the policy.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 18, then `## Ask-vs-assume policy` tells its readers to take a question to the user through ``### `<escalate>` / `<ask>` — the clarification reroute`` above, a heading the file no longer holds.
   **Fix:** In the fourth `**Work:**` bullet of `task_18_plan.md`, name this second change to the policy: the bullet's last sentence points to the citing flow's own `<escalate>` or `<ask>` route, not to the removed subsection. Keep the `**Assumption:** ` literal and the heading as they are. Add a `**Verification:**` bullet: `git grep -n "clarification reroute" -- plugin/instructions/task_plan_writing_instructions_autonomous.md` has no hit.

## Should Fix
- **`task_5_plan.md`: two names it needs cannot be imported at the top of `planning_run.py`.** `KillSwitchSignals` lives in `host/row_walk.py`, which imports `PlanningOutcome` from `planning_run`. `BAD_ROW_STATE` lives in `host/single_row.py`, which imports `row_walk`. A plain import of either closes a cycle. Say how the task avoids it, for example by moving the names to a module below both, and add the files that touches to `### Targets`.
- **`task_3_plan.md` / `task_5_plan.md`: the source of `taken` is not named.** `TerminalDrive` has no accessor for the nodes whose returns this call took, and Task 1 adds none. `GuardedPlanningFunctions(inner, start, …)` leaves the parameter in its ellipsis, although the set grows while the walk runs. Name who collects it and how the guard, the `users_files` callable and `vouch` read it.
- **`task_11_plan.md`: more text cites steps Task 18 removes or may renumber.** `host/setup_functions.py` cites `plugin/commands/branch-start-plan-autonomous.md` → step 4's "Confirm the task prompt exists", and `records/worktree_branch.py` cites that command's step 3. The comment above `task_setup` in `devscene-flow-host/tests/core_agreement.py` speaks of the command's "session-start steps 1–4". Repoint them with the others.
- **`task_2_plan.md`: a third docstring becomes false.** `host/ledger_skips.py` says that `skip_interactive_tests` "is for a headless run, which every drive is". The task corrects the same claim in `setup_functions.py` only. Add the file to `### Targets`.

## Nice to Have
- **`feat_terminal_task_planning_on_graphs_story_plan.md` → `## Scope register`:** the sentence "Rows 1, 2 and 62 are changed by this story though no entry reaches them" leaves out row 74, which neither command reaches either. Rows 62 and 74 also hold two files each, where the register's form asks for one row per site and per copy.
