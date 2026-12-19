# Review plan meta-review — iteration 0

## Must Fix
1. **The review passes `validate:graphscene-schema` as clean, but this branch broke that script** — missed check, layer `general`. Offending file: the index, `harness-runs/code_reviews/feat_docs_survey_driver_code_review.md`, whose Context says "`general`, clean: … the graph listed in `validate:graphscene-schema`"; no finding file covers the defect.
   The branch added the docs-survey graph to the script in the root `package.json` without a space before the next `-d`: `cli/templates/scripts/flows/task_docs_survey.graph.json-d cli/templates/scripts/flows/task_branch_statistics.graph.json`. The base branch's line is well formed. `schemas/validate.mjs` → `parseArgs` then sees a second positional argument and refuses the whole command line.
   Executed: `npm run validate:graphscene-schema` exits 2, prints only the `usage: node schemas/validate.mjs validate -s <schema> -d <file>...` line, and validates no graph. It is leg `3g` of `scripts/run-gates.sh` and a documented command in `docs/development.md`.
   **Class:** Wrong build
   **Failure:** If the implementer follows the review's readiness list, which holds only Findings 1 and 2, then `npm run validate:graphscene-schema` still exits 2 with a usage line and gate leg `3g` fails.
   **Fix:** three changes by the review's author:
   - Add `harness-runs/code_reviews/feat_docs_survey_driver_code_review/finding_3.md`, anchored at root `package.json` (`scripts` → `validate:graphscene-schema`) — "task_docs_survey.graph.json-d". Give it **Class:** Wrong behaviour and **Failure:** "If a maintainer or `scripts/run-gates.sh` leg `3g` runs `npm run validate:graphscene-schema`, then it exits 2 with a usage line and validates no graph." Its fix is to insert the missing space, so the text reads `-d cli/templates/scripts/flows/task_docs_survey.graph.json -d cli/templates/scripts/flows/task_branch_statistics.graph.json`, and to change nothing else on the line. Do not ask the implementer to run the gate: the Run gates phase does.
   - In the index, add the `### 3. <title>` pointer under `## Must Fix`, above Finding 1 since its effect is wider, and a `[ ] **Finding 3** — <short title> _(layer: general)_` entry in `## Phase 2 Readiness — Ordered Fix List`.
   - In the index's Context, correct the `general` bullet so it no longer calls the `validate:graphscene-schema` entry clean.

## Nice to Have
1. **Finding 1 does not say that the plan asked for the sentence it deletes** — refers to review finding #1, `finding_1.md`.
   `harness-runs/task_plans/feat_docs_survey_driver/task_3_plan.md` asks for `### Survey (`mode: survey`)` to "open by telling the agent to run both commands before it classifies anything". The finding still holds, because the dispatch block already gives that instruction, but an implementer who compares the fix with the plan sees a contradiction.
   **Fix:** add one sentence to `finding_1.md` saying that the fix deliberately reverses that part of Task 3, because the dispatch block carries the instruction.
