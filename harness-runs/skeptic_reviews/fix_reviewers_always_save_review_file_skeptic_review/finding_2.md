### 2. Both autonomous forks still describe a `noop:` return that their QA call can no longer give

**Files:**
- `plugin/instructions/plan_orchestration_instructions_autonomous.md` (``### `<commit_call>` — the main checkout's wrapper, with `--push` ``) — "the `ui_test_pass` already-`[x]` `noop:` commits and pushes nothing"
- `plugin/instructions/user_review_fixes_instructions_autonomous.md` (the bullet opening "**A no-commit return does nothing beyond what the wrapper states.**") — the same sentence

This branch adds `--extra <findings_file>` to the only `ui_test_pass` call these flows issue (`plugin/instructions/plan_orchestration_instructions_core.md` → `### E.1 Run QA (one qa-tester dispatch per test case)`). The user-review flow runs that same step.

With `--extra`, the wrapper never prints `noop:`. In `cli/templates/scripts/commit-on-branch.sh`, the `noop: UI test … already marked` line sits behind `[ -z "$extra_rel" ]`. For a test already `[x]`, the call commits the review file when it differs from the branch tip. Otherwise it prints `error: nothing to commit` and exits 3. E.1 and E.4 were updated to say this; the two forks were not.

**Proof:** `harness-runs/task_plans/fix_reviewers_always_save_review_file/task_16_plan.md` → **Deviations from plan:** records both notes as left unedited, with the same reason. The code review did not raise it.

This is a Should Fix: both forks already state that exit 3 is a no-commit return, so the orchestrator still acts correctly. Only the described return is wrong.

**Fix:** in each of the two files, replace

```
`error: nothing to commit` (exit 3) commits nothing and pushes only commits already landed; the `ui_test_pass` already-`[x]` `noop:` commits and pushes nothing.
```

with

```
`error: nothing to commit` (exit 3) commits nothing and pushes only commits already landed; a `ui_test_pass` call for an already-`[x]` test whose review file is unchanged ends this way too.
```

Leave the wrapper's `noop:` path as it is: a call without `--extra` still uses it. The edits are prose and need no test run.
