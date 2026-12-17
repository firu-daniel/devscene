# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_4_plan.md` — the `grep -F` verification cannot match a literal that carries placeholders.** The first `**Verification:**` bullet reads: "Each quoted literal in the edited text matches, character for character, the string Task 1 or Task 2 emits in `cli/templates/scripts/autonomous-watcher.sh` or `cli/templates/scripts/remote-run.sh`. Check each with `grep -F` against that script." The literals Task 4 tells its implementer to write carry placeholders: `; run summary on the branch: <state_dir>/run_summaries/<branch>.md` and `Run summary: <server>/<repo>/blob/<tip>/<state_dir>/run_summaries/<branch>.md`. The scripts build those strings from shell variables (`$state_rel`, `$branch`, `$FORGE_SERVER`, …), as `classify_run_exit`'s existing `notify completed … run /devscene:branch-qa-test $branch …` line does, so a character-for-character `grep -F` of the full literal finds nothing. The bullet also says "each quoted literal", which would include Task 3's `Run summary: none on <source> yet …` line, and that line is in `plugin/commands/branch-status.md`, not in either script. Fix: have the check grep each literal's fixed text, up to its first placeholder (`run summary on the branch: `, `Run summary: `, `**Outcome:** `). Grep the Task 3 line against `plugin/commands/branch-status.md`.

## Nice to Have

1. **`task_2_plan.md` — no `docs` bundle case.** The contract says "A `user_review` or `docs` engine is never read for a summary", but the planned cases in `cli/test/remote-deliver.test.mjs` cover a `user_review` bundle only. `verb_deliver` sets `noun=run` for every engine except `user_review`, so a `docs` bundle is the case the new engine check has to exclude. One `docs` bundle case would cover it.
2. **`task_3_plan.md` — a clause of rationale in the command's text.** In the **When it runs.** item, "On an unavailable source it prints nothing: step 5 already prints that note." Everything after the colon explains why. "prints nothing" is the instruction the reader acts on.
