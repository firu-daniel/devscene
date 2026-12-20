### Task 7 — Document when a run applies the checks, in the schema and `docs/config.md`

**Goal:** Replace every statement that no run applies `endOfRunChecks` with what a run now does, so an adopter knows when their checks run and what their scripts must allow for.

**Depends on:** Task 6, which makes the behaviour below true. The facts to document:

- The run driver applies the checks, so only a task run with `execution.scriptDrivenPlanning` on gets them. A run that an engine session finishes does not, nor does a user-review fix run or a docs catalog run.
- They run after every other step, once the run's last records are committed, over the whole tree, whatever caused a finding.
- The check list and the scripts are the main checkout's. Each script is started as `bash <script>`, with the run's working copy as its working directory, outside the sandbox.
- A failing check is fixed by its `fix` and checked again. What the fixes changed is committed once, as `chore: Apply end-of-run fixes for <branch>`. Because one fix can break another check, the checks repeat until all pass in one round, with at most three rounds of fixes.
- The run parks, with a question naming the check, when a check still fails after its fix, when a script cannot be run (missing or unreadable, exit 126 or 127, or ended by a signal), or when the fixes cannot be committed. Any answer runs the checks again, and the run finishes only when they pass.
- A fix's change to a file under `.github/workflows/` is put back, since an unattended run may not commit one, and the run parks for the owner to make that change.

### Targets

- `schemas/devscene.config.schema.json`
- `docs/config.md`

**Work:**

- [ ] Schema, `endOfRunChecks.description`: replace "No run applies them in this release." with one sentence saying that a run the run driver finishes applies them after its other steps, from the main checkout's scripts. Change no constraint.
- [ ] `docs/config.md` §5, the `endOfRunChecks` row: replace the "No run applies these checks in this release" sentence with when the checks run and who gets them, and point to the text below the table for the rest.
- [ ] `docs/config.md`, **What an `endOfRunChecks` entry's scripts must do.**: replace its opening with a short paragraph giving the facts above. Keep the existing script rules, and add that both scripts are run with `bash`, so a check in another language needs a bash script that starts it, and that a check must not exit 126 or 127 to report a finding. Keep the `npx devscene init --upgrade` block as it is.
- [ ] `docs/config.md` §5, the `execution.scriptDrivenPlanning` row: say that the driver applies the configured end-of-run checks after the run-complete step.

**Verification:**

- `git grep -nE "No run applies|no run applies" -- docs schemas cli/src` prints nothing.
- The schema's diff changes that one `description` string and nothing else.

**Deviations from plan:** The plan says the run parks whenever a fix's change to a file under `.github/workflows/` is put back. `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` → `_check_and_fix` parks only when the check still fails after the change is put back, so `docs/config.md` says that.
