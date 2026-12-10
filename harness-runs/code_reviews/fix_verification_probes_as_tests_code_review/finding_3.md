### 3. The new corpus test's header names this branch's "Task 4", which means nothing once the branch has merged

**File:** `cli/test/probe-becomes-test-corpus.test.mjs` (the opening doc comment) — "Registered as a tree guard by the `general` unit of Task 4"

The header is a durable code comment, but it points at a task number from this branch's run-artifact plan (`harness-runs/task_plans/fix_verification_probes_as_tests/task_4_plan.md`). Once the branch merges, a reader of the test has no way to tell which "Task 4" is meant. The sibling guard `cli/test/must-fix-triggers-corpus.test.mjs` words the same fact without a run-specific number: "Registered as a tree guard by the `general` half of the unit that adds this file, which adds its `treeGuards` entries to `devscene.config.json`." This is wording only, so the grade is Nice to Have.

**Fix:** replace these two header lines

```
 * Registered as a tree guard by the `general` unit of Task 4, which adds its `treeGuards` entry to
 * `devscene.config.json`.
```

with

```
 * Registered as a tree guard in `devscene.config.json` → `treeGuards`, one entry per file it reads.
```

Change no code. This fix edits this test file, so it runs that file with `npm test --workspace cli -- test/probe-becomes-test-corpus.test.mjs`, as one plain foreground command from the repository root.
