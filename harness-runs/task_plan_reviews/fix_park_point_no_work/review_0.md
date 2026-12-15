# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Index structure — the story index's `Top risks:` paragraph exceeds its sentence cap (`fix_park_point_no_work_story_plan.md`)**
   `plugin/agents/task-plan-writer.md` → `## Process` → step 7 (a), the **story-level background only.** bullet, admits `## Context` only when it ends with a `Top risks:` paragraph of "2–3 sentences, never a list, naming the plan's likeliest failure modes and the task guarding each". The index's `Top risks:` paragraph holds seven sentences: (1) "the shipped graphs and the flow host's canonical generator must agree exactly, or the walker refuses the outcome mid-run." (2) "Task 1 edits the graphs." (3) "Task 4 extends the generator and ships a static check …" (4) "The second risk is quietly weakening `--require-work`." (5) "Task 4 changes no `UnitNotes` logic and adds cases proving …" (6) "The third is a mid-version window after merge: …" (7) "Task 5 brings them byte-identical with the templates." The word count passes: the awk command reports 486, within the 500 cap. The other Context criteria also hold: no task is named by number outside `Top risks:`, and there is no index-level `### Sources of truth` / `### Targets`. The sentence count is the one criterion that fails.
   **Raised against:** "**Top risks:** the shipped graphs and the flow host's canonical generator must agree exactly, or the walker refuses the outcome mid-run. Task 1 edits the graphs. Task 4 extends the generator and ships a static check …"
   **Must hold:** The story index's `## Context` ends with a `Top risks:` paragraph of two or three sentences, not a list. It names the plan's likeliest failure modes and the task guarding each.
   **Class:** Broken contract
   **Failure:** If the task-plan-writer ships this story index, its `## Context` ends with a seven-sentence `Top risks:` paragraph, while `task-plan-writer.md` step 7 (a) admits only two or three sentences. The index then fails the story-index contract this gate grades.
   **Fix:** In `fix_park_point_no_work_story_plan.md` → `## Context`, rewrite the `Top risks:` paragraph in place as at most three sentences. Each sentence names one risk and the task guarding it: graph/generator drift (Tasks 1 and 4), weakening `--require-work` (Task 4), and the self-adopted `scripts/flows/` copies lagging the plugin (Task 5). Drop the per-task detail (the static check's routing rule, the test cases, "changes no `UnitNotes` logic"). `task_1_plan.md`, `task_4_plan.md` and `task_5_plan.md` already carry it, so nothing needs to move.

## Should Fix
1. **Register gap, disposition (ii) — no derivation entry reaches the non-Markdown corpus sites (`fix_park_point_no_work_story_plan.md` → `## Scope register`)**
   I re-ran E1, E2 and E3 verbatim, and every file they print is a row: E1 reaches rows 1–12 and 14, E2 reaches rows 1 and 15–20, E3 reaches rows 6, 7, 9, 11, 13, 21 and 22. I re-walked P1 over `harness-runs/lessons.md`, and the rules it reaches are rows 23–31. A case-insensitive probe for `park point` and `park and name` finds no further file. All three command entries are restricted to `-- '*.md'`, though. The plan's targets include durable corpus text that is not Markdown: adopter-facing graph templates, their self-adopted copies, and a plugin schema. A strictly wider command reaches sites no entry reaches today:
   `git grep -l 'already_passing' -- ':!harness-runs' ':!examples' ':!*.py' ':!*.md'`
   It newly reaches these sites:
   - `cli/templates/scripts/flows/task_implementation.graph.json`, `task_parity_review.graph.json`, `task_architecture_review.graph.json`, `task_branch_review.graph.json`, `task_skeptic_review.graph.json` and `task_run_gates.graph.json`: `change`, Task 1 (Copy: template).
   - `scripts/flows/` — the same six files: `change`, Task 5 (Copy: self-adopted).
   - `plugin/schemas/layer-implementer.return.json`: `change`, Task 2.
   - `cli/templates/scripts/lib/unit-commit-lib.sh` → the `ucl_body_record` signature comment (Copy: template) and `scripts/lib/unit-commit-lib.sh`, the same comment (Copy: self-adopted): `no-change`. The wrapper is unchanged, and the no-work path already writes `mark <token> done — <set>`.

   Every one of these sites that must change is already in a task's `### Targets`, so nothing would be built wrong. That is why this is graded Should Fix. Add the wider command as a derivation entry, or widen E1 to it, and add the rows above with one row per mirrored copy.

## Nice to Have
