# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **Story index (`fix_manual_entry_run_gates_in_session_story_plan.md`) — `Top risks:` runs five sentences.** `task-plan-writer.md` → step 7 (a), the **story-level background only.** bullet, bounds `Top risks:` at 2–3 sentences. This paragraph has five: "the first is an orchestrator on the wrong arm." / "A headless run taking `none` …" / "Task 1 guards this …" / "The second is … held as data." / "The third is … Task 3 scopes it." The Context is otherwise admitted: the bullet's awk command counts 423 words (limit 500), tasks are named by number only in `Top risks:` and in the ship-order exception, and the index has no index-level `### Sources of truth` / `### Targets`. Graded Should Fix rather than Must Fix: no consumer reads the paragraph's sentence count, so no failure sentence with an observable wrong result can be completed (`finding_grades.md` → `### Checklist triggers`). Fix: merge each risk into one sentence that names its guarding task, or keep only the top three risks in three sentences.

2. **Task 3 (`task_3_plan.md`) — the first `**Work:**` bullet's rewrite claims something false under the opt-out.** The bullet says to make the clause read "a run under the generated permission profile never runs its gates unsandboxed". `docs/cli.md` §6, **Four scripts run outside the sandbox**, says: "Under the opt-out, `.sandbox.enabled` `false`, it answers `in-session` on every host and starts nothing, so the run form runs as before". So a profile run whose sandbox is turned off does run its gates unsandboxed, and the new wording would be false for that case. Fix: scope the clause to a profile run with the profile's sandbox on, which is the condition the paragraph's launcher refusals already assume.

3. **Task 3 (`task_3_plan.md`) — "a supervised flow" binds no `<gate_launcher>`.** The `**Goal:**` says "Supervised flows have always run their gates in-session", and the second `**Work:**` bullet says "a session under its own settings, whether a supervised flow or an autonomous engine started by hand …, never issues the launcher, because its `<gate_launcher>` binding is `none`". The supervised flow, `plugin/instructions/plan_orchestration_instructions.md`, is an item loop with no binding table and no Phase G. The flows whose `<gate_launcher>` is `none` are the two semi-autonomous forks (`plan_orchestration_instructions_semi_autonomous.md` and `user_review_fixes_instructions_semi_autonomous.md` → `## Mode contract — bindings`). Fix: name the semi-autonomous flows in the sentence Task 3 adds, and in the Goal.

## Nice to Have

1. **Task 1 (`task_1_plan.md`) — the first `**Verification:**` bullet gives no command for its `diff`.** "`diff` of the two rows, each taken with `grep -F …` on its file" in practice needs process substitution or temporary files, and an unattended run may refuse either. Task 2's case (a) asserts the same byte-identity. Fix: replace the bullet with a plain `grep -F` of each file whose two output lines are compared by eye, or cite Task 2's case (a) as the lasting check.
