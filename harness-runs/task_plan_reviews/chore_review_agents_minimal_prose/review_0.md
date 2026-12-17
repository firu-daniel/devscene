# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Scope register / Tasks 2 and 4 — two more shared blocks are changed in the ten files but not in the other files that carry them (`chore_review_agents_minimal_prose_story_plan.md` → `## Scope register`, `task_2_plan.md` to `task_6_plan.md`)**
   The register has only one derivation entry for shared blocks, and it reaches only the `## Unsolicited dispatch guidance` block. The tasks change at least two other blocks that files outside the ten carry word for word:
   - **The `## Resolved values` lead-in.** Tasks 2–6 each say "Cut the lead-in paragraph opening `The tokens below resolve from the adopting repository's`". Its sentences *"They are declared here once; after this table the body uses each one as an ordinary placeholder. Ordinary **path and template placeholders** are deliberately not listed — the body's own text resolves each where it appears:"* are identical in 20 files. `git grep -l -F "They are declared here once; after this table the body uses each one as an ordinary placeholder." -- plugin` prints the nine in-scope reviewers that carry it plus these carriers the plan never mentions: `plugin/agents/conventions-reviewer.md`, `plugin/agents/conventions-writer.md`, `plugin/agents/docs-writer.md`, `plugin/agents/layer-implementer.md`, `plugin/agents/qa-tester.md`, `plugin/agents/statistics-plan-writer.md`, `plugin/agents/task-plan-writer.md`, `plugin/agents/test-fix-plan-writer.md`, `plugin/agents/ui-tests-plan-writer.md`, `plugin/agents/user-review-fix-plan-writer.md` and `plugin/instructions/unit_loop_core.md`.
   - **The `<repo_root>` / `<app_dir>` row in `task-plan-reviewer.md`.** Task 4 rewrites it. The row's text, including *"The `layers[].path` scopes of `<layer_path_map>` do not resolve against it: like every path in `devscene.config.json`, they resolve against `<repo_root>`. No step in this file uses `<app_dir>`."*, is identical in `plugin/agents/task-plan-writer.md` and `plugin/agents/ui-tests-plan-writer.md`. Neither file is a row in the register.
   The prompt's `## Decided` says: when this branch cuts or rewords a shared block, *"it makes the same change in every file that carries a copy, wherever that file is"*. `## Done when` adds *"Every shared block this branch changes reads the same in every file that carries a copy."* The story index's `## Context` says *"One shared block changes"*, which is false as the tasks are written.
   **Raised against:** "Cut the lead-in paragraph opening `The tokens below resolve from the adopting repository's` in both files."
   **Must hold:** The register's derivation entries reach every file outside the ten that carries a copy of a block a task cuts or rewords. Each such file is a row. Every changed block ends the branch reading the same in every carrier. Alternatively, the plan does not change a block it does not also change in every copy.
   **Class:** Wrong build
   **Failure:** If the implementer follows Tasks 2–6 and Task 4 as written, then the `## Resolved values` lead-in disappears from nine agent files but stays in the eleven other carriers listed above, and the `<repo_root>` / `<app_dir>` row in `task-plan-reviewer.md` no longer matches its copies in `task-plan-writer.md` and `ui-tests-plan-writer.md`. That breaks the prompt's `## Done when` condition on shared blocks.
   **Fix:** In the story index's `## Scope register`, replace the single shared-block command with a wider derivation entry. Procedure: artifact, every Work bullet in `task_1_plan.md`–`task_6_plan.md`. Traversal: each sentence a bullet cuts or rewords. Decision rule: run `git grep -l -F '<that sentence>' -- plugin cli docs scripts .claude`; every file it prints that is outside the ten is a site. Alternatively add command entries for at least these two:
   - `git grep -l -F "They are declared here once; after this table the body uses each one as an ordinary placeholder." -- plugin cli docs scripts .claude`
   - `git grep -l -F "No step in this file uses \`<app_dir>\`." -- plugin cli docs scripts .claude`

   Then take one of two routes:
   - **(a)** Add a row for every site listed above and plan the identical edit in each, in a task or tasks within the granularity budget.
   - **(b)** Remove the lead-in cut from `task_2_plan.md`–`task_6_plan.md` and the `<repo_root>` / `<app_dir>` rewrite from `task_4_plan.md`, so those blocks stay as they are.

   Either way, make the story index's `## Context` sentence about shared blocks match the result.

2. **Index structure — `## Context` names tasks by number outside the places allowed (`chore_review_agents_minimal_prose_story_plan.md`)**
   `task-plan-writer.md` → `## Process` → step 7 (a), the **story-level background only.** bullet, allows a task to be named by number only in `Top risks:`, in `Manual setup required:` and in a ship-order exception. Every contract between tasks belongs in the per-task files that own it. The constraints paragraph of `## Context` states a dependency between tasks by number. That is not a ship-order exception: every task is in the `plugin` layer. The dependency is already stated in each `**Depends on:** Task 1` line of `task_2_plan.md`–`task_6_plan.md`. The Context word count is 405, within the 500-word cap.
   **Raised against:** "Tasks 2–6 each edit files Task 1 also edits, so each depends on it."
   **Must hold:** Outside `Top risks:`, `Manual setup required:` and a ship-order exception, the story index's `## Context` names no task by number, and it carries no contract between tasks.
   **Class:** Broken contract
   **Failure:** If `task-plan-reviewer` grades the story index against step 7 (a), then `## Context` fails that bullet's task-naming rule.
   **Fix:** Delete that sentence from the story index's `## Context`. The `**Depends on:** Task 1` lines in `task_2_plan.md`–`task_6_plan.md` already carry the dependency.

## Should Fix
- **The test rule in `task_2_plan.md`–`task_6_plan.md` contradicts the prompt.** Each **Tests.** bullet says *"A hit in a test file therefore means a cut this plan did not foresee. Leave that cut out"*. The per-cut check also treats a hit anywhere under `cli`, which includes `cli/test`, as a reason to keep the sentence. The prompt's `## Decided` says *"A test that pins a phrase this branch cuts or rewords changes with that cut, in this branch. A phrase is kept only when another file quotes it as a literal, never because a test pins it."* I grepped `cli/test`, the Python suites and `scripts` for the listed cuts: none is pinned by a test, so this rule never fires on the plan as written. It is still the wrong rule. Change it so that a listed cut a test pins is made, and that test changes in the same task. Limit the per-cut check's "sentence stays" outcome to hits outside test files.
- **The reason given for cutting the lead-in is incomplete (`task_2_plan.md`).** The note *"the body defines each path placeholder where it uses it"* is true only after `## Findings-folder / index-path convention` is deleted in the same task, because that section is the only place `<gate_key>` / `<gate_round>` are used. Say so, so the two cuts are made together.

## Nice to Have
- In `task_1_plan.md`, the **Why this block can be cut.** paragraph could cite `plugin/schemas/<agent>.return.json`. All ten carriers have one, which proves the prose-summary form is dead.
