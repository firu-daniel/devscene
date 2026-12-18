### 6. Remove the autonomous fix-plan fork from the `plan_review_rounds.md` citer list

**File:** `plugin/instructions/plan_review_rounds.md` → `## Who may cite this` — "`${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md`"

The list opens "These documents point at a section of this file". The autonomous fix-plan fork did so before this branch, in Overrides 2, 3 and 6. The branch cut all of those citations, so the fork no longer names `plan_review_rounds.md` at all, and its entry is false. `docs/instruction-files.md` → `## 1. Who cites each shared module` says this list is closed for plugin files, so it has to match the files that really cite the module. `task_6_plan.md` noted the same dependency for the fix-plan core, which still cites the module and keeps its entry.

A comparison of each citer list with the files it names found this one entry stale and no other.

**Fix:** delete this one line from the list:

```markdown
- `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fix_plan_writing_instructions_autonomous.md`
```

- [ ] Keep the entries for `user_review_fix_plan_writing_instructions_core.md` and `user_review_fixes_instructions_autonomous.md`: both still cite the module.

**Verification:** `git grep -l 'plan_review_rounds' -- plugin/instructions` does not print the autonomous fix-plan fork, and the list no longer names it.
