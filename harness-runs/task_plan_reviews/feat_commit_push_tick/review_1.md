# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_3_plan.md` — the new `OUTER_LOOP_SCRIPTS` row breaks `cli/test/init.test.mjs`, which the task neither targets nor edits**
   Task 3 adds `{ file: 'restore-run-copy.sh', mode: 0o755, agentInvocable: false }` to `OUTER_LOOP_SCRIPTS`. After that, every `init` writes `<scriptsDir>/restore-run-copy.sh`; Task 3's own suite asserts this ("`init` writes the script with mode `0755`"). `cli/test/init.test.mjs` → `writtenWrappers` lists every `.sh` file `init` wrote under the scripts directory. It treats each one as a commands wrapper unless its name is in the hand-written exclusion list `OUTER_LOOP_SCRIPT_FILES`. That list runs from `'commit-on-branch.sh'` to `'review-sweep.sh'` and is spelled out, not imported from the table (its doc comment, "Spelled out rather than imported from the shipped table"), so it lacks `'restore-run-copy.sh'`. Two cases then fail:
   - `'a command init could not detect gets no wrapper, and therefore no allow entry'` asserts `assert.deepEqual(await writtenWrappers(dir), [])` and gets `['restore-run-copy.sh']`.
   - Every caller of `assertWrapperPairing` requires each "written wrapper" to be allow-listed in exactly two forms, `Bash(bash <scriptsDir>/restore-run-copy.sh:*)` among them. An `agentInvocable: false` row has no profile entry, so the assertion fails with "the profile does not allow-list restore-run-copy.sh as …".

   Task 3's `### Targets` names `outerLoopScripts.ts`, its new suite, and `outer-loop-scripts.test.mjs` (conditionally), but not `init.test.mjs`. The suite is no tree guard. Under the test-run rule the unit never runs it, so the break first shows at the Run gates phase.
   **Raised against:** "`outerLoopScripts.ts`: add `{ file: 'restore-run-copy.sh', mode: 0o755, agentInvocable: false }` beside the worktree scripts."
   **Must hold:** Every existing `cli/test/` suite that holds a hand-written list of the shipped outer-loop scripts, and asserts against what `init` writes or allow-lists, is a target of the task that adds a row to `OUTER_LOOP_SCRIPTS`. That task updates the suite in the same change.
   **Class:** Wrong build
   **Failure:** If the Task 3 implementer follows its Targets and Work as written, then `npm test --workspace cli -- test/init.test.mjs` fails `'a command init could not detect gets no wrapper, and therefore no allow entry'`: `writtenWrappers` returns `['restore-run-copy.sh']` instead of `[]`. This is a test Task 3 never edited.
   **Fix:** In `task_3_plan.md`, add `cli/test/init.test.mjs` to `### Targets`. Extend the `outerLoopScripts.ts` Work bullet with a sub-bullet that adds `'restore-run-copy.sh'` to `OUTER_LOOP_SCRIPT_FILES` and changes nothing else in that suite. Name `npm test --workspace cli -- test/init.test.mjs` in `**Verification:**` as a file this task edits.

## Should Fix
1. **Scope register (`feat_commit_push_tick_story_plan.md` → `## Scope register`): disposition (ii). No derivation entry reaches these sites, and this branch makes each one stale.** This re-raises round 0's Should Fix 1, still verified against the unchanged tree.
   - `plugin/instructions/plan_orchestration_instructions_core.md` and `plugin/instructions/user_review_fixes_instructions_core.md` both say "The commit call prints 5 lines (incl. `pushed:`)". After Task 1, every front-end call also prints `ledger_flipped:`.
   - `docs/remote-execution.md`, at its two "Workflow edits are supervised-only" bullets, says `push-branch.sh` "refuses the first push" and "the watcher fails the run at once". The planning driver's push node now holds instead and parks the run.
   - `.claude/context/graphscene.md`, "otherwise checks 1, 2, 3, 8 and 9 in that order", is made stale by Task 8's check 13. It is a conventions document, so its row is `no-change`, with a `stale-rule` entry in `corpus_staleness`.
   - `docs/github-issue-trigger.md` (its `.github/workflows/*` bullet) and `docs/work-report-research/reviews/user-review-fix-plan-writer.md` are reached by the same probe. Each takes `no-change`: the first describes GitHub's token refusal, the second is a review record.

   Corrected derivation entry, strictly wider than C1–C5. Add C6: `git grep -lE 'prints 5 lines|commits to send|checks 1, 2, 3, 8 and 9|supervised-only' -- '*.md' ':!docs/run-phases-graph-research/**' ':!harness-runs/**' ':!examples/**'`. Every file it lists becomes a row.
2. **`task_12_plan.md`: existing planted cases in `devscene-flow-host/tests/test_core_agreement.py` mutate `graph["nodes"]["flip_p3"]`, which Task 4 removes.** The check-11 case (`graph["nodes"]["flip_p3"]["function"] = "commit_everything"`) and the three check-12 cases (`del graph["nodes"]["flip_p3"]["outcomes"]["error"]` and the two re-routings) raise `KeyError` after Task 4. Task 12 edits this file and runs it, but its Work names only the new check-14 cases and the real-graph case. Add a sub-bullet that re-points those cases at a surviving function node, for example `commit_task_plan`, with their expected texts rewritten as literals.
3. **`task_11_plan.md`: a `push_held` or `landed_wrong` park is logged as a failed call.** `host/run_exits.py` → `_ask` records every function-node park with `CALL_FAILURE_PROBLEM` ("A failed function call parked script-driven planning"). Task 11 leaves that module unedited. The new parks are expected outcomes, not failures, so the improvement-observations record mislabels them. Consider picking the observation's problem text by outcome, beside the new titles in `call_failures.py`.

## Nice to Have
1. **Story index `## Context` → "Out of scope"** still cites the owed real-run checks as "README §12 item 9". The task prompt places them at README §10 item 9.
2. **`task_11_plan.md`**: `commit_round` gains only `push: bool = True`. `commit_plan_round` also needs `commit_round` to pass `flip` through and to return the `CommitResult` that `landed_wrong_reason` reads. Stating that in the same bullet would save the implementer from rediscovering it.
