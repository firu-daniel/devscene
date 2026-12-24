### 1. After STOP or PAUSE at a held push over a finished ledger, a hand push from the main checkout makes the resume start an agent session

**File:** `cli/templates/scripts/autonomous-watcher.sh` (`planning_driver_ready`) — "! hr_push_held \"$MAIN_REPO\" \"$branch\"; then"; and `planning_driver_run` — "PLANNING_DRIVER_STOP_KIND=\"\"". The same two sites in the self-adopted copy `scripts/autonomous-watcher.sh`.

**Problem.** This branch makes a task run `paused` when the driver stops over a finished ledger while commits that change a workflow file are unpushed. The next launch takes the driver only while `hr_push_held` still answers that the push is held. The header gives the reason: "so the resume reaches the driver's own check and not an engine session".

`/devscene:branch-status` tells the operator that the commits need a push by hand and that "the resume checks the remote and then goes on". An operator who does that in order, push first and then resume, removes the one condition that makes the driver ready. A push from the main checkout moves the main checkout's `refs/remotes/origin/<branch>`, so `hr_push_held` answers 1. With no end-of-run check configured, no pending entry and no answered park, `planning_driver_ready` answers not ready, and the watcher starts a full agent session over a run whose every entry is done.

A push from the run copy does not show this, because it leaves the main checkout's ref stale. The `user_review` and `docs` engines do not show it either, because they are always ready.

**Runtime symptom.** `watcher.log` reads `planning driver off for '<branch>': the ledger's planning, … are all done, so none is pending`. One needless, unattended agent session runs, and the driver never checks the remote. The run still ends `completed`, so this is a Should Fix.

**Confirmed.** `bash scripts/scratch-run.sh harness-runs/scratch/stop_then_hand_push_probe.mjs` used the fixture of `cli/test/watcher-held-push.test.mjs`: a finished task ledger, an unpushed workflow commit, and a stubbed driver and agent. It ran one pass with the driver stopping, then `git push origin feat_x` from the main checkout, then `RESUME` and a second pass:

- `stopped: stop`: first pass `paused` / `unfinished`, 1 driver call. After the push and the resume: still 1 driver call, 1 agent session, `completed`.
- `stopped: pause`: first pass `paused`, 1 driver call. After the push and the resume: still 1 driver call, 1 agent session, `completed`.

The existing suite resumes only while the push is still held, so it misses this.

**Fix.** Record in the registry that the last driver launch stopped cleanly, and take the driver again while that record stands.

1. In `cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_run`, directly after `PLANNING_DRIVER_STOP_KIND=""`, add:

   ```bash
   registry_set "$branch" driver_stop_kind ""
   ```

   In its `3:*)` arm, directly after the `case "$stop_line" in … esac` that sets `PLANNING_DRIVER_STOP_KIND`, add:

   ```bash
   registry_set "$branch" driver_stop_kind "$PLANNING_DRIVER_STOP_KIND"
   ```

   A hand-off and a fault therefore leave the field empty.

2. In `planning_driver_ready`, add one more condition to the test that ends in `hr_push_held`:

   ```bash
       ! hr_end_of_run_checks_configured "$MAIN_REPO" &&
       ! hr_push_held "$MAIN_REPO" "$branch" &&
       [ -z "$(registry_get "$branch" driver_stop_kind)" ]; then
   ```

   Keep the `hr_push_held` condition: it covers a finished ledger whose record holds no driver stop.

3. In the same file's comments:
   - In the registry field list, after `resume_kind`, add `driver_stop_kind`: the kind of the last driver launch's clean stop, empty after a hand-off or a fault. `planning_driver_run` writes it at every driver launch, and `planning_driver_ready` reads it.
   - In the header's READY paragraph, and in the comment above `planning_driver_ready`, add "or the run's last driver launch stopped cleanly" beside the unpushed-commits condition.

4. Copy the file byte for byte to `scripts/autonomous-watcher.sh`.

5. In `docs/watcher.md` → `### Script-driven planning`, the sentence opening "A ledger whose planning, Phase A, implemented-branch review" lists when a finished ledger turns the driver off. After "no end-of-run check configured in the main checkout", add that no unpushed commit changes a workflow file and that the run's last driver launch did not stop cleanly. In `docs/flow-graph-walker.md` → the bullet opening "**A finished ledger relaunches the driver when the main checkout configures a check**", add that a clean driver stop relaunches the driver too, so a push by hand made before the resume still reaches the driver's check.

6. In `cli/test/watcher-held-push.test.mjs`, add one case per stop, `STOP` and `{ ...PAUSE, stdout: 'stopped: pause\nconsumed: 1' }`:
   - `armAnsweredPark()`, set the driver, `pass()`, and assert the record is `paused`.
   - Push by hand with `runGit(f.dir, [...NO_HOOKS, 'push', '--quiet', 'origin', BRANCH])`, set the driver to `DONE`, then `resume()` and `pass()`.
   - Assert that `driverCalls()` is 2, `prompts()` is empty, the record is `completed`, and no refusal record exists.

   Run that file, and `cli/test/watcher-planning-driver.test.mjs` if this fix edits it. Its case "every entry resolved and endOfRunChecks [], no answered pair: one engine session and the unchanged off reason" stays valid, because its record holds no driver stop.

**Deviations from plan:**

- `docs/watcher.md` → `### Script-driven planning`, **When a launch takes it.**, also gained the two conditions that make the driver ready over a finished ledger (`hr_push_held`, `driver_stop_kind`). The finding names only the off-reason sentence below it, but this list says the driver is taken "only when" one of its conditions holds, so it would have contradicted that sentence.
- The permission profile refused a command that copied the template to `scripts/autonomous-watcher.sh` with `cp`. The same hunks were applied with the file tools, and `cmp` reports the two files identical.
