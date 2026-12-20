# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **Scope register (story index) — sites the entries reach that no row covers.** Re-running entries B and C still reaches parts of three files whose rows name other parts only:
   - `docs/config.md` → the paragraph on which keys affect a run wherever it executes, "because it decides how a run's planning is driven";
   - `docs/watcher.md` → the sentence "A finished ledger makes the run `completed`, unless the run driver stopped on any kind but `park`"; the `paused` row of the state table; "Node sessions, and the run's time."; the policy-knobs sentence "The opt-in planning driver has no tunable"; the fenced `/devscene:branch-qa-test <branch>` command;
   - `docs/remote-execution.md` → the lifecycle paragraph on a `deadline` continuation; the unmeasured-table row "Script-driven planning in a job"; the `jobSurfacePaths` paragraph naming `<scriptsDir>/flows`.

   Add each as a row, or widen rows 12, 13, 18 and 19. The entries themselves reach every site, so no derivation entry changes. Two sites need `change` under Task 16: the "A finished ledger makes the run `completed`, unless …" sentence and the `paused` row of `docs/watcher.md` say that a clean driver stop over a finished ledger leaves the end-of-run checks owed, which Task 12 limits to the `task` engine. Both only describe behaviour, so neither is a Must Fix.

2. **`task_3_plan.md` — name the fork's two stale `QA.0` references in Work.** Moving the `<round>` resolution from QA.0 to QA.1+ makes two lines of `plugin/instructions/user_review_fixes_instructions_autonomous.md` wrong: Override I's "from the `<round>` QA.0 resolved onward", and Override L's "the writer of the core's `### QA.0` step 2". The Work bullet asks only for "the core's other mentions"; the `git grep` in **Verification** is the only thing that would catch these two.

3. **`task_6_plan.md` — `modified_tracked_files` leaves out every path with a `filter` attribute, deletions included.** The content of such a file cannot be judged without running its filter, so that exclusion is sound. A filtered path that `HEAD` holds and the disk does not is `absent` in `uncommitted_changes` and needs no filter to judge. Report it as modified, and have Task 16 state the remaining limit (an edited file with a filter, such as one stored through Git LFS, does not park the round) beside the working tree check it documents.

## Nice to Have
1. **`task_9_plan.md` — the modified-files question.** After an API-overload self-pause the tree may hold one unfinished unit's edits (`plugin/instructions/autonomous_pause_and_ledger.md` §2.5), so a driven round will ask this question on that resume. One sentence saying that discarding such edits is safe, because the unit is still `[ ]` and is done again, would help the person answer.
