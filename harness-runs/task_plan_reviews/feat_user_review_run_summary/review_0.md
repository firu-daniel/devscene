# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **The QA reader reports a turned-off QA phase as "the branch renders no UI"** — `task_6_plan.md`
   The `qa` bullet decides on the missing UI-test index before it takes the ledger gate's answer, for every gate answer. With `phases.qa` `false` the ledger seeds `RU` and `R4` `[-]` and no UI-test plan is ever written, so the index is always absent and the reader returns `NoUiTestPlan`, never `NotEnabled("qa")`. This repository's own `devscene.config.json` has `phases.qa` `false`. Task 8 then words it `skipped — nothing to run: the branch renders no UI, so it has no UI-test plan`. An open `R4` with no index is hidden the same way: it reads as skipped instead of `Unresolved`. It also contradicts the same file's first Work bullet, *"Every other field first asks `PhaseLedger.gate` over its entry"*, and the task prompt's *"A step that was skipped, turned off, or resolved without writing anything is reported as such"*. Today's Done summary uses the "phase not enabled" arm here: the no-plan line of `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override K — headless QA skip (autonomous fork only)` applies only where the ledger carries `remote-skipped: qa`.
   **Raised against:** "With no UI-test index on disk it is `NoUiTestPlan`, also where the gate answers `HeadlessSkipped`, because then nothing is owed. Otherwise the gate's answer, or `QaPassed`."
   **Must hold:** The `qa` field takes the ledger gate's answer first. An absent UI-test index gives `NoUiTestPlan` only where the gate answers `HeadlessSkipped` or gives no answer (`None`); `Unresolved`, `NotEnabled` and `SeededSkipped` are returned as they are, whether or not the index exists.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 6's `qa` bullet, then on a round whose ledger records `qa=false` the section's QA line reads "skipped — nothing to run: the branch renders no UI, so it has no UI-test plan" instead of "not enabled (authority: phases.qa is false …)".
   **Fix:** In `task_6_plan.md`, rewrite the opening of the `qa` bullet: ask the gate over `R4` first; return `Unresolved`, `NotEnabled` and `SeededSkipped` unchanged; on `HeadlessSkipped` or no gate answer, return `NoUiTestPlan` when the index is absent; otherwise return `HeadlessSkipped`, or `QaPassed` as the bullet already defines it. Add to the Tests bullet the cases with no index on disk and `R4` `[-]` under `qa=false` (`NotEnabled("qa")`), `R4` `[ ]` (`Unresolved`), and `R4` `[-]` under `remote-skipped: qa` (`NoUiTestPlan`).

## Should Fix
1. **The scope register does not reach three sites the plan already changes** — story index (`feat_user_review_run_summary_story_plan.md`), `## Scope register`. D1, D2 and D3 were re-run, and every site they reach has a row. No entry reaches these, each edited by a task:
   - `plugin/commands/branch-start-user-review-fix-autonomous.md` → step 5, **Tree-state precondition.** (Task 14);
   - the same file → step 7, the list of the fork's overrides, *"the improvement-observations intake (Override I)"* (Task 14);
   - `devscene-flow-host/README.md` → `## The layers`, and the round digest's **What an interrupted drive left.** (Task 3). Row 8 gives this file `no-change` for other passages only.

   Add a wider entry and its rows, for example D2 with these patterns added: `-e "Tree-state precondition" -e "the improvement-observations intake (Override I)" -e "What an interrupted drive left"`. Those patterns also reach `plugin/commands/branch-start-plan-autonomous.md` and the README's other three **What an interrupted drive left.** paragraphs, which take `no-change` rows. `## The layers` still needs its own pattern or a procedure entry.
2. **The new launch exception is not in the adopter's document** — `task_16_plan.md`. Task 3 stops a launch from parking on a modified run summary while `R5c` is resolved and `R5` is open, so a person's own edit in that window is committed with the round. `docs/watcher.md` states the same cost for the digest, and says a modified file parks the launch otherwise. Task 16 already edits that file and could add one sentence for the summary; Task 17 records the cost only in the maintainer's decision record.

## Nice to Have
1. `task_8_plan.md`: the UI-test plan forms are given for a written, unchanged and absent plan only. Say that `NotEnabled` uses the shared wording there too, so the line reads the same as the QA line on a round with `phases.qa` off.
