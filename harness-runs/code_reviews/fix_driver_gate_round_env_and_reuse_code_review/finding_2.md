### 2. The supervised flows tell the user to re-run the phase after a `fail`, but the re-run collects the old `fail` when the cause was outside the branch

**File:** the `fail <log>` bullet of the gates step, at "Once the failure is fixed", in each of:

- `plugin/instructions/code_review_fixes_instructions.md`
- `plugin/instructions/code_review_instructions.md`
- `plugin/instructions/user_review_fixes_instructions.md`

**Class:** Wrong action from operative text
**Failure:** If the user fixes a gate failure by installing a missing tool and re-runs `/devscene:branch-implement-review` as the `fail` bullet says, then `run-test-suite.sh` prints the old `fail` and runs no gate.

Each bullet ends with a remedy: "Once the failure is fixed, re-running … re-runs this phase" (in `code_review_instructions.md`, "`/devscene:branch-implement-review` re-runs the gates in its Phase 3"). Each flow uses a fixed label (`task_supervised`, or `review_<n>_supervised`), so the second run finds the first run's finished verdict. When the fix changed nothing outside the state directory, the script reuses that verdict. The user sees the same `fail` every time, with no hint why.

The same-commit case existed before this branch. This branch widens it to every state-directory commit, and it rewrote the reuse sentence in the same list in all three files without correcting the remedy. The round-cap bullet in `plan_orchestration_instructions_core.md` → `### G.1 Run the gates` already states the way out for the autonomous flow.

Checked by a probe of the template `run-test-suite.sh` in a throwaway repository: after a `fail`, a second call on the same commit and a third after a state-directory commit both printed the old `fail` with no gate run. Deleting `<label>.commit` started a fresh run.

**Fix:** append this sentence, in the same words, to the end of the `fail <log>` bullet in all three files:

```
Where the cause was cleared outside the branch, so that nothing outside the state directory changed, tell the user to delete `<log>` with `.log` replaced by `.commit` first; otherwise the re-run collects this same `fail`.
```

Change nothing else in the three bullets.
