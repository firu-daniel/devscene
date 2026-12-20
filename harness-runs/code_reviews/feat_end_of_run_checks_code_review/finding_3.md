### 3. The not-committed park misstates what happens to the fixed files

**File:** `devscene-flow-host/src/devscene_flow_host/host/end_of_run_templates/not_committed.md` — "The fixed files are left uncommitted in the run's working copy, and the resumed run commits them. Clear the cause first."

**Problem.** The sentence is wrong in two cases:

- **A GitHub job.** The job's checkout is gone once the job ends, and the state carried to the next job holds no source file (`cli/templates/scripts/lib/harness-run-lib.sh` → `THE REMOTE STATE BUNDLE`). The resumed job starts from a new checkout and runs the fixes again. It commits nothing that was left over.
- **A cause that cannot be cleared.** `commit-on-branch.sh` always refuses a file that selects a git filter driver, such as a Git LFS file. No resumed run commits it; a person has to.

**Why Should Fix.** In a job the outcome is the same, because the fixes run again. For a file the wrapper always refuses, the text leaves out the step the owner needs, but the cause it quotes names the file and the reason. The job case was confirmed by reading the bundle's description; no job was run.

**Fix.**

- [ ] In `not_committed.md`, replace that line with:

  ```markdown
  For a local run, the fixed files are left uncommitted in the run's working copy, and the resumed run commits them. A GitHub job starts from a new checkout, so its resumed run applies the fixes again.

  Clear the cause first. If the cause is that a file selects a filter driver, no run can commit that file: correct it and commit it to the branch by hand, in the run's working copy for a local run, or pushed to the branch for a GitHub job.
  ```

- [ ] In `devscene-flow-host/tests/test_end_of_run_parks.py` → `test_a_refused_commit_names_the_fixed_checks_and_the_cause`, update the literal body to the new text.
