### 3. Judge first-attempt convergence by the first check's result, not by the number of files

**Site:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override L — the run summary file (autonomous fork only)`, step 5, the bullet **Whether the code review converged on the first attempt** — "one means it did, more mean after iterations"

**Problem.** The bullet has the session count the `review_<n>.md` files in `<review_plan_review_folder>`. The same branch makes that count unreliable: the check files of an interrupted review stay, and the review done again adds one more (`devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` → `prepare_review`; `docs/flow-graph-walker.md` → **The meta-review files of an interrupted review stay**). A code review whose first check passed, and which was interrupted before its commit, therefore ends with two files, and the fallback Done summary reports "after iterations".

The run summary that this arm stands in for decides it differently: it takes the lowest-numbered file with no `## Must Fix` heading as the converging attempt (`devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → `branch_review`, `_has_must_fix`). The two then disagree for the same branch.

This is a Should Fix: one line of the summary is inaccurate, only on the fallback arm, and nobody is sent to a wrong step. It was confirmed by reading, not by a run.

**Fix.** Replace the bullet with:

```markdown
   - **Whether the code review converged on the first attempt** — from the files `grep -rL --include='review_*.md' '^## Must Fix' <review_plan_review_folder>` prints, which are the checks that passed. When the folder's lowest-numbered `review_<n>.md` is among them, it converged on the first attempt; otherwise after iterations.
```

The command prints file names only, so the core's rule against reading a findings file still holds. Change no other bullet.
