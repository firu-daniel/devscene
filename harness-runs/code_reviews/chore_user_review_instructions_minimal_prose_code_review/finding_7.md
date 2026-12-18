### 7. Restore the final newlines and one blank line the cuts removed

**File:** seven files under `plugin/instructions/`, each at its last line, and `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md` → `## Mode contract — bindings`, between "carrying **this flow's value**." and "| Binding | Value for this flow |"

Cutting the last line or paragraph of a file also removed its final newline. All seven ended in a newline on the base branch:

- `plugin/instructions/code_review_fixes_instructions.md`
- `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`

In the last of these, the edit above the binding table also removed the blank line that separated the paragraph from the table. Every other fork keeps that line.

This is formatting only: no instruction changes.

**Fix:**

- [ ] End each of the seven files with exactly one newline.
- [ ] In `user_review_fixes_instructions_semi_autonomous.md`, put one blank line between the paragraph ending "carrying **this flow's value**." and the table's header row.

**Verification:** `git diff origin/dev -- plugin/instructions` shows no `\ No newline at end of file` line.
