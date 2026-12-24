# Review plan meta-review — iteration 1

## Should Fix
1. **Finding 3 treats every job started with resume `none` as a new run, a re-run of the same run's job included** — refers to review finding #3. File: `finding_3.md`.
   Fix step 3 passes `fresh` from the `*)` arm of `run_job`. A person who re-runs a GitHub job, or dispatches it again from the **Run workflow** form with `resume` `none`, reaches the same arm. When that run had already ticked its whole ledger and then failed in its end-of-run checks, the fix refuses it, because `task_ledger_usable` runs before `planning_driver_ready` asks about the checks. The reason then calls the ledger "an earlier run's" and tells the person to use a new branch name, although `resume` `pause` would finish the run. As the branch stands, a configured check sends such a job to the driver.
   This was read in `run_job`, `planning_driver_ready` and `docs/remote-execution.md` → `### Working a run from GitHub alone`, not run. Which commit a re-run checks out was not checked. That is why it is not a Must Fix.
   **Fix:** in `finding_3.md`, step 4, add one sentence to the `docs/watcher.md` paragraph: a GitHub run whose own ledger is finished is continued from the **Run workflow** form with `resume` `pause`, not `none`.

## Nice to Have
1. **Finding 2's remedy for a job does not say which `resume` value to use** — refers to review finding #2. File: `finding_2.md`.
   Its Fix step 2 says to "dispatch the job again with the **Run workflow** form". A job that was started to deliver an answer needs `resume` `answer` and the `answers` input again.
   **Fix:** add "with the same inputs" after "dispatch the job again".
