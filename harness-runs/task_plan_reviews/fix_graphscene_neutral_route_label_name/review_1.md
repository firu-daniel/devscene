# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **Register gap: live text that names the old attribute or format 6 and has no row** — story index (`fix_graphscene_neutral_route_label_name_story_plan.md`), `task_3_plan.md`, `task_4_plan.md`.
   The register's command matches all 25 rows it lists, but it reaches neither of these. Every site below is descriptive text, and nothing fails while it is stale.
   - `devscene-flow-host/README.md` → **Check 15.** says "every `RouteEdge.ledger` of the row's graph" and "its graph routes no `RouteEdge.ledger`". Task 6 removes that attribute. Row 7 and Task 4's README bullet name only the usable-step paragraph and **The graph.**
   - The top-level `description` of six shipped graphs says "in format 6": `docs_catalog_documents`, `docs_catalog_setup`, `task_plan_writing`, `task_setup`, `user_review_fix_planning` and `user_review_setup`, each under `cli/templates/scripts/flows/` and again under `scripts/flows/`. Task 3 tells the implementer to leave the descriptions alone, and its `git diff` verification admits only `formatVersion` lines and the three keys, so these graphs would ship as format 7 while describing themselves as format 6.

   **Fix:** add `|RouteEdge\.ledger` to the existing command's pattern, and add a second command entry: `git grep -lE '[Ff]ormat 6' -- 'cli/templates/scripts/flows' 'scripts/flows'`. Give each new site a row: the template graphs to Task 3, their copies to Task 7, and Check 15 under row 7 to Task 4. The wider pattern also matches the dated `feat_setup_screen` entry of `docs/flow-graph-walker.md`, which stays as it is. In `task_3_plan.md`, have the six descriptions say format 7 and admit those lines in the diff check. In `task_4_plan.md`, add the Check 15 paragraph to the README bullet.
