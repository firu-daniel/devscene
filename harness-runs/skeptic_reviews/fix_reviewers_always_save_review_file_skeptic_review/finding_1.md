### 1. The Setup table still says the QA-review folder is created only when QA finds issues

**File:** `plugin/instructions/plan_orchestration_instructions_core.md` (`## Setup`, the `<qa_review_findings_dir>` row of the path table) — "(will be created later, on the first round QA finds issues)"

This branch makes a passing interactive test save its review file, so the folder now exists after the first test that passes or fails. The same file says so in two places:

- `#### Notes on the QA-review paths`: "one index per test that passed or failed".
- `### E.1 Run QA (one qa-tester dispatch per test case)`: "The qa-tester creates `<qa_review_findings_dir>` itself with its first file, which a passing test writes too".

The table row still gives the old rule. An orchestrator that reads it would expect no folder after a clean round, while a clean round now leaves one.

**Proof:** `harness-runs/task_plans/fix_reviewers_always_save_review_file/task_16_plan.md` → **Deviations from plan:** records this row as "Left unedited because they sit outside `### Targets`". The code review did not raise it.

This is a Should Fix: the sentence is a false description, and no step acts on it. The steps that choose a round list the folders on disk.

**Fix:** in that row, replace

```
(will be created later, on the first round QA finds issues)
```

with

```
(will be created later, by the first test that passes or fails)
```

Change nothing else in the row. The edit is prose and needs no test run.
