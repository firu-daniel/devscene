# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_7_plan.md` — no action is stated for the `branch_gone` stop.** Still open from rounds 0 and 1. Task 2 routes every push node's `branch_gone` to `<escalate>`, and Task 5's new table now names that stop, but Task 7's parks cover only the reasons `cap`, `blocker` and `error`, a failed call and a refused step. State the park and its raiser, which must be the push node, so that its answer never counts as one for the writer. Add a case.
2. **`feat_user_review_fix_plan_driver_story_plan.md` → `## Scope register` — no derivation entry reaches these READMEs.** Still open from round 1. This round changed the plan's target set, so all four entries were run again, and the same gap remains.
   - `cli/templates/state-dir/architecture_user_review_reviews/README.md` and `cli/templates/state-dir/business_parity_user_review_reviews/README.md` say the cap counts rounds "since a resumed session's start". That is false for a round the driver plans.
   - `harness-runs/flow_progress/README.md` and `harness-runs/plan_revisions/README.md` are this repository's copies of templates Task 16 edits. `harness-runs/architecture_user_review_reviews/README.md` is a copy of the first template above.

   Replace entry D with the wider `git grep -nE "fix_plan_<N>_revision|plan_revisions|user_review_<N>|resumed session's start" -- plugin docs cli/templates "harness-runs/*/README.md" ":!docs/*research*" ":!*.sh" ":!*.json"`, and add `"harness-runs/flow_progress/README.md"` to entry B's paths. Give the two templates `change` rows under Task 16, the `harness-runs/` copies `change` rows under Task 17, and `plugin/instructions/user_review_fixes_instructions_autonomous.md`, which the wider entry also reaches, a `no-change` row.
