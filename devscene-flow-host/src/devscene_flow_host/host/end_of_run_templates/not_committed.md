The end-of-run fixes could not be committed, so the run cannot finish.

- <checks>
- Cause: <cause>

For a local run, the fixed files are left uncommitted in the run's working copy, and the resumed run commits them. A GitHub job starts from a new checkout, so its resumed run applies the fixes again.

Clear the cause first. If the cause is that a file selects a filter driver, no run can commit that file: correct it and commit it to the branch by hand, in the run's working copy for a local run, or pushed to the branch for a GitHub job.

## Q1 — Is the cause of the refused commit cleared?

Any answer runs the checks again. The run finishes only when they pass.
