### Task 1 — State a Should Fix's commit type in the user-review fix plan

**Goal:** Have `user-review-fix-plan-writer` write, in each Should Fix finding file, whether its fix commits as `refactor` or `chore`, so a program can read the choice.

Today the engine session makes this choice when it commits. It reads the finding's first paragraph and applies `plugin/instructions/unit_loop_core.md` → `#### Row UR-A — user-review fix items`: `refactor` for a code-structure or architecture change, `chore` for anything else. The run driver cannot read prose, so the plan must state the answer. A Must Fix always commits as `fix` and a Nice to Have as `chore`; neither needs a line.

**Where this task stops.** Reading the line is Task 6's. It reads exactly this, anywhere in the finding file, on a line of its own:

```
**Commit type:** refactor
```

or the same with `chore`. The engine session's own rule in `unit_loop_core.md` stays as it is.

### Targets

- `plugin/agents/user-review-fix-plan-writer.md`
- `plugin/samples/sample_user_review_fix_plan/finding_3.md`

**Work:**

- [ ] `user-review-fix-plan-writer.md` → `## Process` step 4, the per-finding files paragraph: only on a file the index lists under `## Should Fix`, the line `**Commit type:** refactor` or `**Commit type:** chore` follows the site anchor (after `**Review comments:**` where that line is present), chosen by `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `#### Row UR-A — user-review fix items`. Cite that rule, do not restate it.
- [ ] The same file → step 5's quality checks: every file listed under `## Should Fix` carries exactly one such line, and no other file carries one.
- [ ] `sample_user_review_fix_plan/finding_3.md`, the sample's Should Fix: add `**Commit type:** refactor` directly after its `**File:**` line. Finding 3 routes a hook through a use case, which is a structure change.

**Verification:**

- `grep -rn "Commit type:" plugin` reaches only the writer's definition and the Should Fix sample.
- The line sits after the site anchor in both files, and the writer states it for Should Fix files only.
