# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix
1. **`feat_docs_catalog_run_summary_story_plan.md` — the scope register leaves out the `plugin` conventions sentence Task 15 makes incomplete** — `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says a flow outside the `<commit_call>` families, *"such as the autonomous docs flow, commits through the wrapper's subject form `<path>... -- <subject>`"*. Task 15 has that flow commit the section with `commit-on-branch.sh … --artifact run-summary --push`. The `--artifact` form is the right one for this commit: `.claude/context/devscene-run-report.md` → `## Rendering and the summary file` and `.claude/context/conventions.md` → `## Commit-message policy` both require it for the run summary's fixed subject. The `plugin.md` sentence then describes only the flow's document commits.
   **Fix:** record the sentence as a stale rule for the supervised follow-up, as register rows 3 and 4 do for the two Python documents. Keep Task 15's command as it is.

## Nice to Have
1. **`task_11_plan.md` and `task_21_plan.md` — the model comment lands before the schema description it condenses** — `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` puts `schemas/devscene.config.schema.json` ahead of `cli/src/config/model.ts`. Only prose changes here, no key, so nothing breaks between the two commits. Task 11 could state that its wording must match Task 21's.
