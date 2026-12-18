### 1. Tell the UI-test plan writer to reset a revised test to `[ ]`

**File:** `plugin/agents/ui-tests-plan-writer.md` → `## Invocation contract`, **Augment after user-review fixes** — "**revise** any test case whose expected behaviour the fixes changed"

**Problem.** This branch removed a fact that Phase QA depends on, and no other file states it.

On `origin/dev`, `plugin/instructions/user_review_fixes_instructions_core.md` → `### QA.1+ Run the QA loop (Phase E, E.0–E.4)` said: *"After this flow's QA.0 augment adds/revises tests, those new/revised entries are `[ ]` and get run; previously-passed `[x]` tests are skipped."* The branch cut that bullet because Phase E owns the skip rule. Phase E does own the skip, but it does not say that a revised test is `[ ]`. The note under **Deviations from plan:** in `harness-runs/task_plans/chore_user_review_instructions_minimal_prose/task_11_plan.md` records this gap and leaves it open, because the writer's file was not a target of that task.

The writer's definition does not close it:

- The augment paragraph says to add and revise test cases, and nothing about the readiness mark of a revised one.
- `## Split output spec (mirror the `task-plan-writer` exactly)` says "you write every entry at `[ ]` and never flip one to `[x]`". That covers entries the writer creates. It does not say that an existing `[x]` entry goes back to `[ ]`.

**Runtime symptom.** After the task flow's QA, every passed test is `[x]` in the UI-test index. A user review then changes the behaviour one of those tests covers:

1. QA.0's writer revises `ui_test_3.md`. If it leaves entry 3 at `[x]`, nothing it was told is broken.
2. `plugin/instructions/plan_orchestration_instructions_core.md` → `### E.1 Run QA (one qa-tester dispatch per test case)` skips "any test whose readiness entry is already `[x]`".
3. When the augment only revised tests, every entry is still `[x]`. The **All-`[x]` short-circuit.** then ends QA with no test run, and the Done summary reports "already complete (every UI test was already `[x]`)".

The changed behaviour is never tested, and nothing reports it.

This is a Should Fix and not a Must Fix because the result depends on the writer: one that resets the mark without being told gives the right result. The gap was confirmed by reading the files named here and by searching `plugin/` and `cli/templates/` for any other statement of the reset. No live QA run was made.

**Fix.** State the rule in the file of the agent that writes the index. In the augment paragraph, replace

```markdown
and **revise** any test case whose expected behaviour the fixes changed.
```

with

```markdown
and **revise** any test case whose expected behaviour the fixes changed, setting its readiness entry back to `[ ]`.
```

- [ ] Change nothing else in the paragraph. "leave test cases the fixes don't touch alone" still keeps the `[x]` of every test the fixes did not reach.
- [ ] Do not put the cut sentence back into `user_review_fixes_instructions_core.md`: the orchestrator never edits the index, so the rule belongs to the writer.
- [ ] Leave the fenced augment prompt byte-identical. `user_review_fixes_instructions_core.md` and `qa_test_instructions.md` carry the same text.

**Verification:** `grep -n 'setting its readiness entry back to' plugin/agents/ui-tests-plan-writer.md` prints the augment paragraph alone.
