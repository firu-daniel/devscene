### 2. The could-not-be-run park gives a GitHub job's owner a repair that has no effect

**File:** `devscene-flow-host/src/devscene_flow_host/host/end_of_run_templates/not_run.md` — "Repair the main checkout's copy of `<script>`. The copy in the run's working copy is never used."
**Class:** Wrong action from operative text
**Failure:** If the owner of a run in a GitHub job follows "Repair the main checkout's copy of `<script>`" in their own main checkout and answers, then the resumed job checks out the run's branch again, finds the same broken script or check list, and parks again.

**Problem.** The template covers only a local run. In a GitHub job the main checkout and the working copy are one directory, the job's own checkout of the run's branch:

- `cli/templates/github/workflows/devscene-run.yml` checks out `ref: ${{ inputs.branch }}`.
- `cli/templates/scripts/autonomous-watcher.sh` says in its job-mode comments that the two are "the same directory, the job's own checkout".

So a repair in the owner's local main checkout never reaches the job, and the statement that the working copy's file is never used is false there.

Committing the repair to the run's branch does not work either. The workflow step `Refuse a branch that changed the job's own files` runs `doctor --job-surfaces`, which fails a branch whose own commits changed `devscene.config.json` or a script `endOfRunChecks` names. The route that works is the one that check's message gives: land the change on the default branch. The branch then has to take it by a merge, which the check allows because it compares from the merge base (`cli/src/doctor/checks.ts` → `JOB_SURFACES_CHECK`).

This was confirmed by reading those files. No GitHub job was run.

**Fix.**

- [ ] In `not_run.md`, replace the line "Repair the main checkout's copy of `<script>`. The copy in the run's working copy is never used." with:

  ```markdown
  - For a local run, repair the main checkout's copy of `<script>`. The copy in the run's working copy is never used.
  - For a GitHub job, land the repair on the default branch, then merge the default branch into this one and push it. A job refuses a branch whose own commits changed this file.
  ```

- [ ] In the same file, replace the question heading with `` ## Q1 — Is `<script>` repaired? ``.
- [ ] In `devscene-flow-host/tests/test_end_of_run_parks.py` → `test_a_script_not_run_names_the_script_the_cause_and_the_main_checkout`, update the literal body to the new text.
