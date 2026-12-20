# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_14_plan.md` — the existing fix-planning suites cannot pass with "their commit assertions as they are"**
   Once the fix row runs, every one of these drives also makes the `chore: Flow progress R3 for feat_x` commit. `devscene-flow-host/tests/test_user_review_fix_plan_drive.py` compares whole commit lists. `test_a_first_pass_commits_the_plan_and_hands_off_r3` lists every subject of the drive. `_planning_commits` leaves out only the ledger, `R0` and observations commits, so the `R3` commit also enters the full-list comparisons of `test_a_failed_round_is_committed_before_the_writer_and_the_third_is_converging`, `test_a_review_with_no_valid_finding_gets_a_reviewed_and_committed_plan` and `test_a_second_user_review_round_leaves_the_first_rounds_files_unchanged`.
   The default plan is not the only index these drives use. `test_a_failed_round_is_committed_before_the_writer_and_the_third_is_converging` scripts its index as `# Revised <k>`, with no `## Phase 2 Readiness — Ordered Fix List` heading. `records/readiness.py` → `read_readiness` raises a `RecordError` on it, so `pick_entry` fails and the drive parks instead of handing off. Changing `fake_planning_agent.py`'s default does not reach that scripted text.
   **Raised against:** "Change `next: R3` to `next: RG` in those suites, and leave their commit assertions as they are."
   **Must hold:** the task's instructions leave every existing case of the suites it lists passing, with the `R3` commit accounted for and every index a handed-off drive reaches readable by `read_readiness`.
   **Class:** Wrong build
   **Failure:** If the implementer changes only the hand-off id and leaves the commit assertions of `test_user_review_fix_plan_drive.py` as they are, then four of its cases fail: the extra `chore: Flow progress R3 for feat_x` commit breaks the list comparisons, and the `# Revised <k>` index parks one of those drives.
   **Fix:** In `task_14_plan.md`, replace "leave their commit assertions as they are" with the changes needed: expect the `chore: Flow progress R3 for feat_x` commit, carrying the ledger, wherever a handed-off drive's commits are compared whole, or leave that subject out in `_planning_commits` and add it to the first-pass list. Give the scripted `# Revised <k>` indexes an empty readiness section. Update the docstring and test names that say the drive hands off at `R3`.

2. **`task_11_plan.md` — an answered park at `limit` or `advance` can continue without the earlier layers' edits**
   The start rule leaves the files alone for every answered park at a function node, and `decide_loop_entry` then continues the walk at that node with its saved `layer` counter. At `limit` or `advance` on a fix's second layer, the first layer's edits exist only in the working tree. Two routes remove them while the saved walk stays:
   - A GitHub job. The next job has a fresh checkout, while `hr_remote_bundle_restore` places the walker state and the clarification pair.
   - A relaunch before the answer. The park is unanswered, so this task's second arm restores the tree, and `decide_loop_entry` then answers `LoopStillParked` with the walk kept.

   The walk then implements the second layer alone and commits. `--require-work` does not stop it, because the second layer's files are work. A park at `commit` is safe, since an empty tree answers `no_work` and the fix runs again from `pick`.
   **Raised against:** "a saved park at a function node that has been answered (`answered_function_park`): publish only, and leave every file as it is, since the call runs again over them"
   **Must hold:** no resume commits or ticks a fix when the edits of any of its layers are missing from the working tree.
   **Class:** Wrong behaviour
   **Failure:** If the run driver resumes an answered park at `limit` on the second layer of a fix in a new GitHub job, then it commits and ticks that fix with the first layer's edits missing.
   **Fix:** In `task_11_plan.md`, continue in place only for an answered park at `pick`, `commit`, `push`, `close` or `close_push`. For one at `limit` or `advance`, undo the fix's edits, discard the saved walk and start at `pick`, so the fix runs whole. Add a two-layer case that resumes such a park over a clean tree and expects both layers implemented before the commit.

3. **`task_2_plan.md` — the fourth `**Work:**` bullet adds text that no reader acts on**
   `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy` is loaded by the orchestrators that apply the policy and by `layer-implementer`. Who later judges a recorded assumption changes nothing any of them does. `layer-reviewer` gets its own instruction from this task's first bullet, and Task 19 records the behaviour in `plugin/docs/AUTONOMOUS_FLOW.md`.
   **Raised against:** "Add that a unit reviewed by `layer-reviewer` has its lines judged there too."
   **Must hold:** the task adds to an instruction file only text that changes what the agent loading it does.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 2, then `task_plan_writing_instructions_autonomous.md` gains a clause saying `layer-reviewer` also judges the recorded lines, which changes nothing its reader does.
   **Fix:** In `task_2_plan.md`, replace the bullet with one that deletes the clause "where the branch reviewers judge it against the diff" from that policy bullet, keeping the rest of the sentence. Keep the `**Assumption:** ` literal, which `cli/test/assumption-line-corpus.test.mjs` requires there. Change row 5 of the story index's `## Scope register` to match.

## Should Fix
1. **`task_10_plan.md` — two rare states of an unfinished fix are read as a person's edit.**
   - The graph-change gate's `continue` discards the saved walk. If the setup row then parks in the same drive, the next launch has no walk. A fix interrupted before its first review left none of the listed evidence, so its leftover source edits park the round.
   - After a `no_work` refusal the walk returns to `pick`, where a PAUSE can stop it. The saved node is then `pick`, so the finding file the implementer annotated parks the next launch.

   Consider keeping a record that a fix is open, independent of the walk, and applying the evidence of step 4 at `pick` too.
2. **`task_18_plan.md` — one header statement becomes false and no bullet covers it.** `THE REMOTE STATE BUNDLE` says "Only planning is carried" and that "implementation-phase per-unit review folders never span a pause, which waits for a clean tracked tree". The third `**Work:**` bullet corrects only text that counts or lists the paths. Name this passage in it.
