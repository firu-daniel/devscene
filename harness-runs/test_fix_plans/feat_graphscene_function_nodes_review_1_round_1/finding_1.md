### 1. Replace the absolute plugin path in the architecture user-review review_0.md

**Site:** `harness-runs/architecture_user_review_reviews/feat_graphscene_function_nodes/user_review_1/review_0.md` → the `## Should Fix` item 2, the sentence ending `finding_grades.md` → `## Never a Must Fix on its own` never grades Must Fix.` (line 10 as a navigation hint).

**Failing test:** none — 6a no machine paths

**Class:** Broken contract

**Failure:** If the running program runs gate `6a no machine paths` (`scripts/check-machine-paths.sh`, reached through `commands.test`), then it prints `./harness-runs/architecture_user_review_reviews/feat_graphscene_function_nodes/user_review_1/review_0.md:10:2. ... which `<home>/Work/devscene/plugin/instructions/finding_grades.md` → `## Never a Must Fix on its own` never grades Must Fix.` and the test gate exits 1.

**Failure, as the log reports it** (machine path rewritten to `<home>/…`):

```
  FAIL  6a no machine paths (printed output, which is the finding, 2 s)
        ./harness-runs/architecture_user_review_reviews/feat_graphscene_function_nodes/user_review_1/review_0.md:10:2. **`feat_graphscene_function_nodes_fix_plan/finding_1.md` — `devscene-flow-host/README.md` → `## Where a planning walk enters` is left describing the old entry rules.** [...] This is prose that describes the project, which `<home>/Work/devscene/plugin/instructions/finding_grades.md` → `## Never a Must Fix on its own` never grades Must Fix.
```

**Diagnosis.** New this round. Gate 6a (`scripts/check-machine-paths.sh`) greps the working tree for the running user's home directory and fails on any printed line; `harness-runs/` is searched except its `test_run_logs`, `clarifications` subdirectories and the flow-walker state. The architecture reviewer that wrote this review artifact resolved the plugin-root token to its absolute on-disk location when it cited `finding_grades.md`, and the file was committed (`chore: Fix plan 1 round 0 for feat_graphscene_function_nodes`). A grep of the current tree's `harness-runs/` for the home directory finds this file and no other, and the log names no other hit, so this one citation is the whole failure. The self-containment rule (`.claude/context/conventions.md` → `## The testing bar`, *"nothing in this tree may name a location on the machine that wrote it"*) binds every commit, run artifacts included.

**Fix.**

- [ ] In `harness-runs/architecture_user_review_reviews/feat_graphscene_function_nodes/user_review_1/review_0.md`, `## Should Fix` item 2, replace the absolute path to the plugin's `instructions/finding_grades.md` (the text quoted above as `<home>/Work/devscene/plugin/instructions/finding_grades.md`) with `${CLAUDE_PLUGIN_ROOT}/instructions/finding_grades.md`, leaving the rest of the sentence, the `→ ## Never a Must Fix on its own` anchor and every other line of the file unchanged.
- [ ] Confirm by a grep of that file for the home directory that no absolute home path remains in it.

**Deviations from plan:** The finding names no test file (`none — 6a no machine paths`), so gate 6a (`scripts/check-machine-paths.sh`, reached through `commands.test`) was not run by this unit; deferred to the Run gates phase. The close rests on the fix-site fallback: the site still carried the absolute path, the fix was applied, and `grep -n "<home>" …/user_review_1/review_0.md` returned no match (exit 1).
