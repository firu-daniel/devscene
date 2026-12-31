# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

- **Six shipped graphs keep saying "in format 6" in their own description** — `task_3_plan.md`, and through its byte-for-byte copy step `task_7_plan.md`.
  The top-level `description` of `docs_catalog_documents`, `docs_catalog_setup`, `task_plan_writing`, `task_setup`, `user_review_fix_planning` and `user_review_setup` (`cli/templates/scripts/flows/<name>.graph.json`) states "in format 6, declaring its own vocabulary". Task 3 says "Leave everything else in the graphs alone", and its verification allows "only `formatVersion` lines and the three renamed keys", so each of these files will carry `"formatVersion": 7` beside a description naming format 6. Task 7's `format 6` search covers `*.md` and `*.sh` only, so it does not show the gap either.
  **Fix:** in Task 3, change "format 6" to "format 7" in those six descriptions, and admit those lines in the `git diff` verification. Add `*.graph.json` to the `format 6` search in Task 7 and to the story's derivation command.

- **Two documents keep naming `RouteEdge.ledger` after Task 6 removes it** — `task_4_plan.md`, `task_7_plan.md`, and the story index's `## Scope register`.
  `devscene-flow-host/README.md` → **Check 15.** ("every `RouteEdge.ledger` of the row's graph is one of the row's entries") and `docs/flow-graph-walker.md` → "**`P0` stays unowned by any row.**" ("its graph routes no `RouteEdge.ledger`") name the attribute the story deletes. No task edits either sentence, and the derivation command does not match `RouteEdge.ledger`.
  **Fix:** add the README sentence to Task 4 and the `docs/flow-graph-walker.md` sentence to Task 7, both becoming `RouteEdge.milestone`, and add `RouteEdge\.ledger` to the derivation command.
