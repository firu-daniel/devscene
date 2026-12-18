### Task 4 — Shorten the `## Resolved values` lead-in in every copy

**Goal:** The paragraph above each `## Resolved values` table sorts names into vocabularies before it says where any of them resolves. Its reader needs only the second part. Rewrite it in every file that carries it.

**Depends on:** Task 3, which edits rows of the same tables. Change no table row here.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** The copies are the files printed by `git grep -l -F -e 'they resolve from three different places' -e 'are neither Mode-contract **bindings**' -- plugin`. Replace only that paragraph. Where a template below says *(list)* or *(sources)*, carry over what the file's own paragraph names now.

### Targets

- Cores: `plugin/instructions/plan_orchestration_instructions_core.md`, `task_plan_writing_instructions_core.md`, `user_review_fixes_instructions_core.md`, `user_review_fix_plan_writing_instructions_core.md`
- Autonomous forks: `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `task_plan_writing_instructions_autonomous.md`, `user_review_fixes_instructions_autonomous.md`, `user_review_fix_plan_writing_instructions_autonomous.md`
- Supervised and semi-autonomous forks: `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md`, `task_plan_writing_instructions_semi_autonomous.md`, `user_review_fixes_instructions_semi_autonomous.md`, `user_review_fix_plan_writing_instructions.md`
- Files that declare no binding: `plugin/instructions/plan_orchestration_instructions.md`, `task_plan_implementation_instructions.md`, `user_review_fixes_instructions.md`, `code_review_instructions.md`, `code_review_fixes_instructions.md`, `docs_orchestration_instructions_autonomous.md`, `docs_phase_instructions.md`, `qa_test_instructions.md`, `clarification_digest_instructions.md`, `dispatch_discipline_instructions.md`, `improvement_observations_instructions.md`, and `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] **Cores.** ``Mode-contract **bindings** resolve from the binding table of the fork you were dispatched via. **Path placeholders** (list) resolve from (the place the paragraph names now). The tokens below resolve from (sources).`` In the orchestration core, the place is `` `## Setup` when this file is the flow's entry core``; keep that condition.
- [ ] **Autonomous forks.** ``Mode-contract **bindings** are the values this fork supplies to the core. **Path placeholders** (list) resolve from (the core section the paragraph names now). The tokens below resolve from (sources).`` Cut the closing parenthesis about counters, ids and quoted wrapper paths: each is bound where it is written.
- [ ] **Supervised and semi-autonomous forks.** ``The tokens below resolve from (sources). `<branch>` and every other path placeholder resolve from (the core section the paragraph names now).`` `user_review_fix_plan_writing_instructions.md` names no section: keep its own clause about `<findings_file>` and `<feedback>`, bound by the core at their points of use.
- [ ] **Files that declare no binding.** ``The tokens below resolve from (sources). Every other `<…>` name in this file is resolved where it appears.`` In the three files with a `**Placeholder resolution.**` note (`clarification_digest_instructions.md`, `dispatch_discipline_instructions.md`, `improvement_observations_instructions.md`), end the second sentence instead with `resolves as the **Placeholder resolution.** note below states.` In `AUTONOMOUS_FLOW.md`, keep the fact that `<per_unit_review>` is supplied by each flow's own fork.

**Kept, and who needs it:**

| Kept sentence | Who reaches the wrong answer without it |
|---|---|
| Where bindings resolve | An orchestrator that meets `<escalate>` and, finding no value in the core, guesses one. |
| Where path placeholders resolve | An orchestrator that enters a core from another family and takes that core's paths instead of its own, writing a QA review into another round's folder. |
| Where the table's tokens resolve | Any reader of the table, which would otherwise look for a config value in the fork. |

**Verification:**

- The `git grep` under **How to edit** prints no file.
- For each file, `git diff HEAD` shows one changed paragraph, with every source and every listed placeholder the old paragraph named still named, or covered by `every other`.
