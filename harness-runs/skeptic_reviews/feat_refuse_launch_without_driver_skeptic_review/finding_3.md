### 3. A new task over an earlier run's ledger does nothing, and is reported `completed` or paused for good

**File:** `cli/templates/scripts/autonomous-watcher.sh` (`planning_driver_ready`) — "if [ "$engine_kind" = "task" ] && [ -e "$ledger" ]; then"
**Class:** Wrong behaviour
**Failure:** If a user drops a new task prompt under a merged branch name whose ledger on the default branch is a finished task ledger, then the watcher runs no agent, records the run `completed` and notifies that it completed.

Ledgers are committed and merged with their branch. Once the branch is merged and swept, its name is free again. A new `<branch>_task_prompt.md` then gets a run copy cut from the default branch, which already holds the old ledger. `planning_driver_ready` asks nothing about whether the launch is new, so it answers `2`, nothing left to do, over the old ledger. What follows depends on that ledger:

- **A finished task ledger with every current entry:** `classify_run_exit` records `completed`, and the new task is never started.
- **An older finished task ledger, written before `Dd`, `Ds`, `Do` and `Dc` existed:** no entry is `[ ]`, but `hr_run_ledger_state` counts an absent entry as unsettled. The run is recorded `paused` / `unfinished`, and every resume repeats that. On `origin/dev`, 176 of the 221 task ledgers under `harness-runs/flow_progress/` have no `Dc` entry.
- **A finished user-review ledger:** `paused` / `unfinished` in the same way, because the ledger's engine is not the run's. 31 ledgers there have a user-review header.

Sending a user-review ledger to the driver would not help. The driver's `write_ledger` keeps any ledger that exists (`devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` → `_ensure_ledger`), so it would plan the task and then fail to tick `P1`, with "carries no P1 line".

The task prompt gives the `completed` exit only to "A task run resumed over a finished ledger". On `origin/dev` these launches went to an engine session.

**Proof.** A scratch probe on `createWatcherFixture(t, { driver: true })`, run with `bash scripts/scratch-run.sh`, planted each ledger and called `launch_run … task` once. The driver could start. The stand-in driver was launched 0 times in all three cases. The records were `completed`, `paused` / `unfinished` and `paused` / `unfinished`.

The probe then put the code of Fix steps 1 to 3, with Finding 1's condition, into the fixture's own temporary copy of the watcher and ran again. All three launches ended `failed` with the reason below and an empty `launch_refused`. A new launch with no ledger, or over a ledger with `G` open, still started the driver. A resume over a finished task ledger still ended `completed`, and a resumed `task` record over a user-review ledger was refused.

Not run: the merge, the sweep and the second drop, the job route, the test cases of step 5, and the driver's failure at `P1`. The drop and job routes were read in the code. The failure at `P1` rests on the meta-review's probe of the flow host's own functions.

**Fix:** refuse the launch, before any session. This is not a driver refusal: `launch_refused` stays empty and no `/devscene:branch-resume` hint is added, because a resume would meet the same ledger.

1. In `cli/templates/scripts/autonomous-watcher.sh`, directly above the comment block that opens `# planning_driver_ready <branch> <worktree> <state_rel> <engine_kind>`, add:

   ```bash
   # task_ledger_usable <ledger> <fresh>
   #
   # 1, with the reason and its remedy in TASK_LEDGER_REFUSAL, when a task run
   # cannot use the ledger its copy holds: a user-review round's, on any launch,
   # or, when <fresh> is not empty, one whose planning and Phase A are settled and
   # that has no open entry of PLANNING_DRIVER_REVIEW_ENTRIES. A new run's copy
   # is cut from the default branch, which carries the ledgers of merged runs.
   # Otherwise 0, an absent ledger and an unreadable one included:
   # planning_driver_ready refuses the second.
   TASK_LEDGER_REFUSAL=""
   task_ledger_usable() {
     local ledger="$1" fresh="$2" phases remedy
     TASK_LEDGER_REFUSAL=""
     phases="$(hr_ledger_phases "$ledger")" || return 0
     remedy="drop the task prompt again under a branch name no earlier run used"
     set -- $phases
     if [ "$1" != "task" ]; then
       TASK_LEDGER_REFUSAL="'$ledger' is a user-review round's ledger, which a task run cannot continue: $remedy"
       return 1
     fi
     if [ -n "$fresh" ] && [ "$3" = "done" ] && [ "$4" = "done" ] && ! planning_driver_review_pending "$ledger"; then
       TASK_LEDGER_REFUSAL="'$ledger' is an earlier run's ledger with no open entry: $remedy"
       return 1
     fi
     return 0
   }
   ```
2. In `spawn_engine`:
   - end its first `local` line with `fresh="${6:-}"`, after `pause_resume="${5:-}"`;
   - directly before the comment that opens `# EVERY HEADLESS RUN TAKES THE RUN DRIVER, in the header. Asked ahead of`, add:

     ```bash
       # Not a driver refusal: a resume would meet the same ledger.
       if [ "$engine" = "task" ] && [ -n "$state_rel" ] &&
         ! task_ledger_usable "$worktree/$state_rel/flow_progress/${branch}_progress.md" "$fresh"; then
         spawn_refuse "$branch" "$TASK_LEDGER_REFUSAL"
         return 1
       fi
     ```
   - in its header comment, `[resume_indexes] [pause_resume]` becomes `[resume_indexes] [pause_resume] [fresh]`, and directly before the paragraph that opens "Returns 1, with nothing spawned," add the sentence "The 6th argument marks a new run; only launch_run and a job started with resume `none` pass it."
3. Pass the argument from the two places that start a new run, and from no other:
   - in `launch_run`, `spawn_engine "$branch" "$worktree" "$log_path"` becomes `spawn_engine "$branch" "$worktree" "$log_path" "" "" 1`;
   - in `run_job`, the same change in the `*)` arm of `case "$resume" in`.

   Do not pass it from `resume_parked_run`, `resume_paused_run`, `check_stalled_runs` or `job_auto_resume`: a run that finished its own ledger must still end `completed`. A job needs nothing more: its supervision loop already stops, with no retry, when `SPAWN_REFUSAL` is set.
4. In `docs/watcher.md`, directly before the paragraph that opens `**A launch whose driver cannot start is refused.**`, add:

   ```markdown
   **A new task never starts over an earlier run's finished ledger.** A run copy is cut from the default branch, so it holds the ledger of a merged run that had the same branch name. Before the questions above, a new task launch, local or in a job, is refused when that ledger's planning and Phase A are settled and none of the entries listed above is `[ ]`. Any launch of a task run, a resume included, is refused when the ledger is a user-review round's. The record goes to `failed`, one `failed` notification reads `not launched: <reason>`, and no session runs. The reason names the ledger and says to drop the task prompt again under a branch name no earlier run used. `/devscene:branch-resume` does not start such a run (`autonomous-watcher.sh` → `task_ledger_usable`).
   ```
5. In `cli/test/watcher-planning-driver.test.mjs`:
   - in the header's rule, directly after the clause that opens "a task run with nothing" and ends "whether or not the driver could start;", add "a new task launch over a ledger with no open entry, and any task launch over a user-review ledger, is `failed` with neither, naming a new branch name as the remedy, with `launch_refused` empty;";
   - at the end of the file, where every constant these cases use is defined, add:

     ```js
     /** Asserts a task launch refused over a ledger it cannot use: nothing ran, and no resume is offered. */
     function assertLedgerRefused(f, what, detail = show(f)) {
       const reason = `'${f.dir}/${LEDGER}' is ${what}: drop the task prompt again under a branch name no earlier run used`;
       assert.deepEqual(f.calls(), [], detail);
       assert.equal(f.record().status, 'failed', detail);
       assert.equal(f.record().launch_refused, '', detail);
       const failed = f.notifications().filter((n) => n.event === 'failed' && n.branch === BRANCH);
       assert.deepEqual(failed.map((n) => n.detail), [`not launched: ${reason}`], detail);
       assert.deepEqual(completedNotices(f), [], detail);
     }

     const EARLIER_LEDGER = "an earlier run's ledger with no open entry";
     const ROUND_LEDGER = "a user-review round's ledger, which a task run cannot continue";

     for (const [name, ledger, what] of [
       ['a finished task ledger', ALL_DONE_LEDGER, EARLIER_LEDGER],
       ['a finished task ledger from before Dd, Ds, Do and Dc', ALL_DONE_LEDGER.replace(/^- \[x\] D[dsoc]\..*\n/gm, ''), EARLIER_LEDGER],
       ['a finished user-review ledger', roundLedger(), ROUND_LEDGER],
     ]) {
       test(`a new task launch over ${name}: refused, never completed`, async (t) => {
         const f = await finishedLedgerFixture(t);
         if (f === null) return;
         await writeFile(join(f.dir, LEDGER), ledger, 'utf8');
         await f.sourced(['launch_run "$branch" "$dir" "$log" "$engine"']);
         assertLedgerRefused(f, what);
       });
     }

     test('a task run resumed over a user-review ledger: refused', async (t) => {
       const f = await finishedLedgerFixture(t);
       if (f === null) return;
       await writeRoundLedger(f);
       await f.armPauseResume();
       await f.pass();
       assertLedgerRefused(f, ROUND_LEDGER);
     });

     test('a new task job over a finished task ledger: refused, stopped as failed and never relaunched', async (t) => {
       const f = await jobPilotFixture(t);
       if (f === null) return;
       await mkdir(join(f.dir, STATE_DIR, 'flow_progress'), { recursive: true });
       await writeFile(join(f.dir, LEDGER), ALL_DONE_LEDGER, 'utf8');
       const result = await f.job();
       const detail = `${result.stdout}\n${show(f)}`;
       assert.equal(result.stdout.trimEnd().split('\n').at(-1), 'job: failed stop', detail);
       assertLedgerRefused(f, EARLIER_LEDGER, detail);
       assert.equal(f.watcherLog().includes('auto-resume'), false, detail);
     });
     ```

   The existing cases that resume over a finished ledger must stay `completed`.

Leave `scripts/autonomous-watcher.sh`, the self-adopted copy, as it is: the story plan re-renders it after the merge. The fix edits `cli/test/watcher-planning-driver.test.mjs`, so run that file alone with the single-file command. A run the tool layer moves to the background counts as not run.

**Deviations from plan:**

- Step 4 (`docs/watcher.md`) is not done by the `cli` dispatch: the file is outside `cli`, and the readiness entry names `general` as its second layer. The `general` dispatch owes it, and has since landed it as written.
- Evidence downgrade: the claim that the five new cases of step 5 pass, and that the existing cases which resume over a finished ledger stay `completed`, was not executed to a result. `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` exceeded its 600 s foreground limit and the tool layer moved it to the background, so it counts as not run. The claim rests on reading the code and on the probe under **Proof.**; the Run gates phase's suite run verifies it.
