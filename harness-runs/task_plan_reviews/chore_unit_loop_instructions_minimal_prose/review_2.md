# Task plan review — round 2

verdict: FAIL
review_mode: converging

## Must Fix
1. **`task_7_plan.md` — the new `<layer_names>` row declares a token that `user_review_fixes_instructions_core.md` never uses**
   The three Must Fix items of round 1 are resolved, and D1 to D4, re-run, reach no site without a row. The new text for one copy repeats a ledger lesson. In `plugin/instructions/user_review_fixes_instructions_core.md`, `<layer_names>` occurs once, in its own `## Resolved values` row. The old row said so: "they appear here only as the `<layer-or-step>` field of the safety contract's heartbeat examples", and those examples spell `presentation` and `domain`, not the token. Task 7 cuts that sentence and writes a fresh declaration in its place. `harness-runs/lessons.md` → `## Agent prose`: "Never declare a `## Resolved values` token the file's body does not use: drop the row instead of adding a sentence saying it is unused."
   The reader Task 7 names for the row, an orchestrator that turns a layer name into an agent name, routes from `unit_loop_core.md` → `## Layer routing table`, whose own row carries the rule. The other four files that get a new row do use the token in their body.
   **Raised against:** "New row for `unit_loop_core.md`, `plan_orchestration_instructions.md` and `user_review_fixes_instructions_core.md`"
   **Must hold:** No file this branch edits gets a new or reworded `## Resolved values` row for a token its body does not use.
   **Class:** Broken contract
   **Failure:** If the Task 7 implementer writes the new row into `user_review_fixes_instructions_core.md`, then that file declares `<layer_names>` while a search for the token finds only the declaration, which the ledger forbids.
   **Fix:** In `task_7_plan.md`, delete the `<layer_names>` row from `user_review_fixes_instructions_core.md` instead of rewording it, giving the reason above: the file never uses the token, and the routing it cites is in `unit_loop_core.md`. Give the new row text to `unit_loop_core.md` and `plan_orchestration_instructions.md` only. Change "five files", the `### Targets` line for this file, "in the three loop files" in the Kept table, and the Verification line "byte-identical in the three loop files" to match, and add a check that `git grep -n -F -e '<layer_names>' -- plugin/instructions/user_review_fixes_instructions_core.md` prints nothing. In the story index, correct row 20's reason to say the row is deleted.
