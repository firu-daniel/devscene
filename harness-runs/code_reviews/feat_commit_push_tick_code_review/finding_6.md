### 6. Two orchestration cores still say the commit call prints 5 lines, though its front-end return now prints 6

**Files:**
- `plugin/instructions/plan_orchestration_instructions_core.md` → the context-discipline bullet "The commit call prints 5 lines (incl. `pushed:`)" (near line 9)
- `plugin/instructions/user_review_fixes_instructions_core.md` → the same bullet, "The commit call prints 5 lines (incl. `pushed:`)" (near line 9)

This branch adds a sixth line to the front-end return of `commit-on-branch.sh`. `cli/templates/scripts/commit-on-branch.sh` → `fe_return` now always prints `commit_sha:`, `subject:`, `files_committed:`, `plan_flipped:`, `ledger_flipped:` and `pushed:`. `ledger_flipped:` prints `none` when there is no `--flip`, so the count is 6 on every front-end call, and the THE RETURN header comment lists the same six fields. On `origin/dev`, `fe_return` printed five lines (no `ledger_flipped:`), so the sentence was true there. Neither core is in this branch's diff, and both still carry it:

> The commit call prints 5 lines (incl. `pushed:`), plus one for each of `staged: index-only` and `index_sync: failed` it adds. Read that, do not re-verify.

The sweep `.claude/context/plugin.md` → `## Verifying a change in this layer` prescribes for a wire change (a grep of `plugin/` for each literal the branch adds or changes) finds these two sentences as the only stale readers. The other readers of `ledger_flipped:`, the five `pushed:` values, exit 4, `--flip` and `--require-work` are the prose this branch rewrote, and they match the wrapper. The orchestrator still reads the lines it is given, so no step fails. This is a stale count in operative prose that describes a wire, which `finding_grades.md` grades Should Fix.

**Fix:** in **both** cores, replace the bullet's first clause with this exact text:

```markdown
- The commit call prints 6 lines (incl. `ledger_flipped:` and `pushed:`), plus one for each of `staged: index-only` and `index_sync: failed` it adds. Read that, do not re-verify.
```

Leave the rest of each file unchanged. No test runs for this change. Verify it with `grep -rn 'prints 5 lines' plugin/`, which must return nothing.
