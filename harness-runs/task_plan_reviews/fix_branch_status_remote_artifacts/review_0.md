# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 3 verification cannot pass on the current guide (`task_3_plan.md`)**
   `docs/remote-execution.md` already carries `git fetch origin` in its own fenced block in the `### Upgrading` procedure (the block under *"With `<branch>` the run's branch and `<version>` the `DEVSCENE_CLI_VERSION` …"*, followed by `git switch --detach origin/<branch>`). That text is outside this task's change, but the grep `'fetch origin'` matches it. So the second Verification bullet fails however the task is done. The implementer is left either reporting a failed verification or editing the Upgrading procedure, which is not one of its targets, to make the check pass.
   **Raised against:** "`grep -nE 'fetch origin' docs/remote-execution.md` hits only inside the new fenced block, never in a table cell or a prose sentence."
   **Must hold:** Every Verification bullet in `task_3_plan.md` can be met by a correct implementation of its Work alone, without touching text outside the rewritten `/devscene:branch-status` row and the new paragraph.
   **Class:** Wrong action from operative text
   **Failure:** If the implementer runs Task 3's second Verification bullet as written, then `grep -nE 'fetch origin' docs/remote-execution.md` prints the existing `git fetch origin` line in the `### Upgrading` procedure, which is outside the new block, so the check reports a failure for a correct change.
   **Fix:** In `task_3_plan.md`, narrow the check to the new command, for example `grep -nE 'fetch origin <branch>' docs/remote-execution.md` hits only inside the new fenced block. Alternatively, say explicitly that the existing `git fetch origin` block under `### Upgrading` is outside this check and stays unchanged.

## Should Fix
1. **Task 2 turns a correct count into a wrong one (`task_2_plan.md`).** The `### 1.7` paragraph's "Three consumers" already counts the branch-status command: the watcher, *"The branch-status command never opens the ledger at all"*, and `/devscene:branch-resume`. Replacing that sentence does not add a consumer, so the Work bullet's *"Change "Three consumers" to "Four consumers""* would leave the paragraph saying four while naming three. Drop that instruction and keep "Three consumers".
2. **Task 1's `fetch` grep contradicts its own Work (`task_1_plan.md`).** Work bullet 1 has the step-3 artifact-source bullet describe the source as *"the branch on GitHub as the main checkout last fetched it"*, and moves step 4's *"as of the main checkout's last fetch"* sentence into that bullet. The third Verification bullet says `grep -nE 'fetch'` shows `fetch` *"only as the command printed for the operator, and in the read-only paragraph"*. Text following the Work would hit outside both places. Widen the verification to allow the step-3 source bullet's freshness wording, or match only the command form (`fetch origin`).

## Incidental findings (not gating)
