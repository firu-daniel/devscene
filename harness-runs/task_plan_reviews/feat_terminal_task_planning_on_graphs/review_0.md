# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_3_plan.md`: the judgement compares the record with a walk the same call has already moved on, so the user's edits count as the run's**
   `users_planning_files` treats every file as the run's when the record's `walk` is not the saved walk's digest, or when there is no record beside a saved walk. The guard asks it from inside a commit function, and `vouch` asks it again at the end of the call. By then the walk has changed: `graphscene/src/graphscene/engine/walker.py` → `Walker.start` and `Walker.next` write the store at every step, and `run_loop.py` → `_drive` records each return through `walker.next` before it runs the following function node. After a `returned` call takes the gates' returns, the saved walk is therefore never the one the last hand-out recorded. On a first `run`, `start_run` has written a walk before `vouch` is called, so "none beside a saved walk" holds. Task 5 states no earlier read: it calls `vouch` only when `AgentsNeeded` passes and at the other ends. Two cases of `task_10_plan.md` contradict the rule as written: the story index edited while only the reviewers are out, and the hand-written story index before the first run.
   **Raised against:** "With a record whose `walk` is the saved walk's digest, a file is the run's when its digest is recorded, or when a node of `out` or `taken` writes it. With a record of another walk, or none beside a saved walk, another route went on in between and every file is the run's."
   **Must hold:** Whether another route went on in between is decided once per call, from the record and the saved walk as they stand before that call starts or continues the walk. The guard, `act_on_exit`'s callable and `vouch` all use that one decision, so the call's own steps never turn a user's file into the run's.
   **Class:** Wrong build
   **Failure:** If the implementer builds `users_planning_files` as Task 3 states it, then a `returned` call that takes the three gates' returns finds a record of another walk at `commit_plan_round`, judges the story index the user edited meanwhile to be the run's, and commits that edit under `chore: Plan round <n> for <branch>`.
   **Fix:** In `task_3_plan.md`, split the judgement in two: a value read once at the start of a call (record, saved-walk digest, and which of the three situations holds), and `users_planning_files` / `vouch` / `GuardedPlanningFunctions` taking that value instead of re-reading the walk. State how the value is kept current within a call when `vouch` writes the record. Add a `test_planning_files.py` case in which the walk moves between the start of the call and the guard. In `task_5_plan.md`, restate the new signature under `**Depends on:**` and name the point where `run_planning` reads the value: before `start_run` / `continue_run`, on a resumed and on a fresh call. In `task_4_plan.md`, restate the signature it cites.

2. **`task_16_plan.md`: a sentence is added to `prompt_injection_screen.md` that changes nothing its reader does**
   After this task the file's steps are a user-review round's alone, and its script call reads `--engine user_review`. The session of such a round is the only one that follows the steps; the flow host only cuts the dispatch block. Who runs the screen for the other two engines gives that session nothing to do.
   **Raised against:** "and one sentence says that the flow host runs the screen for the `task` and `docs` engines."
   **Must hold:** `plugin/instructions/prompt_injection_screen.md` gains only text that the session of a user-review round acts on, or that a prompt is cut from. Who screens for the other engines is recorded in documentation.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 16, then `plugin/instructions/prompt_injection_screen.md` gains a sentence saying that the flow host runs the screen for the `task` and `docs` engines, which changes nothing its reader does.
   **Fix:** Drop that clause from the fourth `**Work:**` bullet of `task_16_plan.md`. The fact already has homes in `task_20_plan.md` (the screen's row of `AUTONOMOUS_FLOW.md`) and `task_22_plan.md` (the notes on the screen).

3. **`task_13_plan.md`: a `**Verification:**` bullet names a tree guard the task neither creates nor edits**
   `test/main-repo-resolution-corpus.test.mjs` is a `treeGuards` entry of `devscene.config.json`, and the same bullet names `cli/test/assumption-line-corpus.test.mjs`, which the task does not edit either. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 forbids a plan to name such a file in a `**Verification:**` bullet.
   **Raised against:** "`cli/test/assumption-line-corpus.test.mjs` and `cli/test/main-repo-resolution-corpus.test.mjs` need no change: the planning file keeps its ask-vs-assume section and its `<MAIN_REPO>` row."
   **Must hold:** No `**Verification:**` or `**Work:**` bullet of the task names a `treeGuards` test, or another test file, that the task neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer carries out this `**Verification:**` bullet of Task 13, then it runs two test files the unit neither created nor edited, a run the test-run rule forbids.
   **Fix:** Remove the bullet from `task_13_plan.md`. The property it relies on is already required where it matters: `task_18_plan.md` keeps `## Ask-vs-assume policy` and the `<MAIN_REPO>` row.

## Should Fix
- **`task_5_plan.md`: two names it needs cannot be imported at the top of `planning_run.py`.** `KillSwitchSignals` lives in `host/row_walk.py`, which imports `PlanningOutcome` from `planning_run`, and `BAD_ROW_STATE` lives in `host/single_row.py`, which imports `row_walk`. A plain import of either closes a cycle. Say how the task avoids it, for example by moving the name to a module below both, and add the files that touches to `### Targets`.
- **`task_3_plan.md` / `task_5_plan.md`: the source of `taken` is not named.** `TerminalDrive` has no accessor for the nodes whose returns this call took, and Task 1 adds none. Name where `GuardedPlanningFunctions` and the `users_files` callable get it.
- **`task_11_plan.md`: two more docstrings cite text Task 18 removes or may renumber.** `host/setup_functions.py` cites `plugin/commands/branch-start-plan-autonomous.md` → step 4's "Confirm the task prompt exists", and `records/worktree_branch.py` cites that command's step 3. The comment above `task_setup` in `devscene-flow-host/tests/core_agreement.py` speaks of the command's "session-start steps 1–4". Repoint them with the others.

## Nice to Have
- **`feat_terminal_task_planning_on_graphs_story_plan.md` → `## Scope register`:** the sentence "Rows 1, 2 and 62 are changed by this story though no entry reaches them" leaves out row 74, which neither command reaches either. Rows 62 and 74 also hold two files each, where the register's form asks for one row per site and per copy.
