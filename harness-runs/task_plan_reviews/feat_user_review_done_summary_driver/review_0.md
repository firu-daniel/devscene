# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **The round's completion park gives a configuration remedy that parks the next launch — `task_5_plan.md`**
   Task 5 reuses `host/run_complete_templates/incomplete_park.md` for a round and changes only the two spellings of `` `D` ``. That text says answering re-runs the check "once the ledger or the configuration is put right" and never says to commit. A task run has no working tree check, so an uncommitted correction works there. A round runs `check_tree` on every launch, before any row (`host/engine_run.py` step 4, `host/setup_functions.py` → `check_tree`), and `devscene.config.json` is tracked. While `R5c` is resolved and `R5` open, the only path left out for the round is the run summary (`host/open_round_summary.py` → `unfinished_summary_paths`). A corrected but uncommitted `devscene.config.json` therefore raises a second park, `The working copy has modified files`, and the check does not run again. The task prompt says of this park: *"Once that is answered, the check runs again."* Task 13 only tests the correction *"put back and committed"*, so no planned test shows the gap. A ledger correction is not affected, because the setup row commits the ledger before `check_tree`.
   **Raised against:** "**The park.** `incomplete_park(node, detail, entry)`: in the template, the two spellings of `` `D` `` become `` `<entry>` ``"
   **Must hold:** The question a round's failed completion check raises states every step its operator must take for the answer to re-run the check, including that a correction to `devscene.config.json` must be committed to the branch, and pushed for a GitHub job. The task run's title and body stay byte for byte as they are.
   **Class:** Wrong action from operative text
   **Failure:** If the operator answers a round's completion park after restoring `devscene.config.json` in the run copy, as its text "once the ledger or the configuration is put right" tells them, then the next launch parks on "The working copy has modified files" and the completion check does not run.
   **Fix:** In `task_5_plan.md`, extend the park bullet so that for `R5` alone the body also says to commit a correction to `devscene.config.json` to the branch in the run's working copy, or push it for a GitHub job, before answering. Keep the sentence as template package data, not a string literal in code. In the tests bullet, add the literal round text to the `entry="R5"` case, and keep the task run's existing expectations unedited.

## Should Fix
1. **Register gap: two sites no derivation entry reaches — story index (`feat_user_review_done_summary_driver_story_plan.md`), `task_19_plan.md` and `task_18_plan.md`.** D1, D2 and D3 were re-run verbatim, and every site they reach has a row. These two are reached by none of them:
   - `docs/remote-execution.md` → the paragraph opening *"A job takes script-driven planning on the same terms as a local run"*. It says that in a round the driver runs up to the Run gates *"and the engine session continues at the ledger's next open entry"*, which is false once the driver finishes the round. Task 19 already targets this file, but only its **The walker state.** text.
   - `docs/cli.md` → the paragraph opening *"Two families land in `scriptsDir`"*. It names only *"a user-review round's engine session"* as running `run-summary.sh` to write the round's section.

   Corrected D2, strictly wider (run in this review, it reaches both sites and no other new file):
   `git grep -n -o -e "at its last entry" -e "hands off at .R5.[^a-z]" -e ".R5. rides" -e "write-round" -e "unfinished_summary_paths" -e "RunCompleteFunctions" -e "RUN_COMPLETE_FUNCTIONS" -e "incomplete_park" -e "completion_check" -e "run-complete step" -e "Override M" -e "after the driver's closing steps" -e "row_ran" -e "steps from .R5" -e "engine session continues" -e "round's engine session" -e "write the round's section" -- plugin docs schemas cli/README.md cli/templates/state-dir cli/templates/scripts/README.md devscene-flow-host/README.md devscene-run-report/README.md ":!docs/*-research/**" ":!docs/*-research.md"`
   Neither sentence gives a step that fails, so this is not a Must Fix.

## Nice to Have
1. **`task_19_plan.md` names a heading that Task 20 creates.** Task 19 has `docs/watcher.md` name `### A user-review round's completion` in `docs/flow-graph-walker.md`, and does not say that Task 20 adds that section. One clause saying so would keep its implementer from reading the missing heading as an error.
