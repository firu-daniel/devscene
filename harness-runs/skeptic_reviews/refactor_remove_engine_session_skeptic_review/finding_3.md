### 3. The core sends the skipped-QA line of the Done summary to a wording the task fork does not have

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` (`## Override L — the run summary file (autonomous fork only)`, step 5) — "emit the core's `### D.2 Done summary` bullets instead"

**Problem.** `plugin/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done summary`, the QA bullet, says that where the ledger records the execution-environment skip, "this bullet is replaced by the driving fork's wording for it, and none of the arms above is used". `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3`, which this branch rewrote, says again that "the run driver's `qa` skip" takes its own wording in the Done summary.

The task fork has no such wording. This branch deleted its `## Override K — headless QA skip (autonomous fork only)`, whose last text pointed at the run summary of Override L. Override L's own fallback arm, step 5, is the one place where the core's bullets are printed, and it gives no line for the skip.

A terminal session reaches it when it finishes a task branch whose ledger the run driver wrote with `remote-skipped: qa`, and `run-summary.sh write` exits non-zero. The core then forbids every arm it lists and names a replacement that does not exist, so the session has no line to print, and the user may not learn that the interactive tests are still owed. The user-review fork handles the same case: its `## Override K` gives the exact line for Override M's fallback arm.

This is a Should Fix: the reference does not resolve, but what the session prints instead cannot be shown. Confirmed by reading; no live session was run.

**Fix.** In `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override L`, at the end of step 5, add this text as a continuation of the step:

> When the ledger's `## Run mode` block carries `remote-skipped: qa`, replace the core's QA bullet with this line, and use none of that bullet's arms:
>
> ``QA (Phase E): skipped — this run was launched headless by the watcher, locally or on GitHub Actions, and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` line the run's ledger recorded). Run /devscene:branch-qa-test <branch> from a terminal session before merging.``
>
> Where `<ui_test_index>` does not exist, use this line instead:
>
> ``QA (Phase E): skipped — nothing to run: the branch renders no UI, so it has no UI-test plan.``

The first line keeps the words of `devscene-run-report/src/devscene_run_report/render/run_summary.py` → `phase_form` and of the user-review fork's `## Override K`, so the three say the same thing. Do not bring back the `## Override K` heading in this fork.
