### 1. A task ledger with `E` its one open entry is taken for "nothing left to do", so the run pauses on every resume and never starts its driver

**File:** `cli/templates/scripts/autonomous-watcher.sh` (`planning_driver_ready`) — "if [ "${3-}" != "pending" ] && [ "${4-}" != "pending" ] &&"
**Class:** Wrong behaviour
**Failure:** If a user resumes a task run whose ledger has `E` as its one open entry, then the watcher launches nothing, records the run `paused` / `unfinished`, and repeats that on every `/devscene:branch-resume`.

`planning_driver_ready` answers `2`, nothing left to do, when planning and Phase A are settled and no entry of `PLANNING_DRIVER_REVIEW_ENTRIES` is `[ ]`. That is wider than "finished": `E` is not in that list. `spawn_engine` then runs neither the driver nor a session and calls `classify_run_exit`, which asks the stricter `hr_run_ledger_state`. That reads the ledger as unfinished, so the run is recorded `paused` with `pause_reason` `unfinished`, and its notification says to run `/devscene:branch-resume`. The resume takes the same path, so the run can never go on.

The driver marks an open `E` `[-]` at the start of every drive (`devscene-flow-host/src/devscene_flow_host/host/ledger_skips.py` → `skip_interactive_tests`), so it would have finished this run, but it is never started.

Before this branch the launch went to an engine session. The task prompt asks that only a finished ledger end without a session, and that a launch whose driver can start behave as today. Task 6's **Deviations from plan** records the behaviour ("Each resume repeats that") without fixing it.

A ledger that another run left, a user-review round's included, is Finding 3's. The two fixes are independent and can land in either order.

**Proof.** A scratch probe on `createWatcherFixture(t, { driver: true })`, run with `bash scripts/scratch-run.sh`, wrote the ledger, launched a `task` run and resumed it twice. The driver could start. The stand-in driver was launched 0 times and the record stayed `paused` / `unfinished`. Each launch logged:

```
nothing is left to do for 'feat_x': its ledger has no pending entry — launching neither the run driver nor a session
run 'feat_x' paused (unfinished) — the session exited 0 before its ledger finished (ledger task - done done pending done); resume with /devscene:branch-resume feat_x
```

A second probe put the condition below into the fixture's own temporary copy of the watcher. A resume over the same ledger then launched the driver once, and a resume over a finished task ledger still ended `completed` with no launch. That the real driver marks `E` was read in the code, not run.

**Fix:**

1. In `planning_driver_ready`, answer `2` only when the classification will also read the ledger as finished. Put the test first in the existing condition and keep the others:

   ```bash
       set -- $phases
       # classify_run_exit's own test: a ledger it reads as unfinished goes to the driver.
       if hr_run_ledger_state "$worktree/$state_rel" "$branch" task >/dev/null &&
         [ "${3-}" != "pending" ] && [ "${4-}" != "pending" ] &&
   ```

   `hr_run_ledger_state` returns 0 only for a finished ledger.
2. In the same file, make the header comments agree:
   - in the READY bullet, "and either the run's ledger is absent or its planning phase, Phase A or" becomes "and either the run's ledger is absent or is not one `hr_run_ledger_state` reads as finished for the `task` engine, or its planning phase, Phase A or";
   - in the **NOTHING LEFT TO DO NEEDS NO DRIVER.** bullet, "A `task` run whose ledger has none of the above pending" becomes "A `task` run whose ledger is finished, with none of the above pending,".
3. In `docs/watcher.md`, under "Something is left to do, and the driver is needed, while any of these holds:", add as the first bullet:

   ```markdown
   - the ledger is not finished, such as one with `E` alone open (`lib/harness-run-lib.sh` → `hr_run_ledger_state`);
   ```
4. In `cli/test/watcher-planning-driver.test.mjs`, after the case "a finished ledger relaunched while the stall watchdog still holds stall_killing: completed, never left running", add:

   ```js
   test('a task ledger with E alone open: not finished, so the driver is launched', async (t) => {
     const f = await finishedLedgerFixture(t);
     if (f === null) return;
     const ledger = ALL_DONE_LEDGER.replace(/^- \[x\] E\./m, '- [ ] E.');
     assert.match(ledger, /^- \[ \] E\./m);
     await writeFile(join(f.dir, LEDGER), ledger, 'utf8');
     await f.armPauseResume();
     await f.pass();
     assert.equal(f.calls()[0]?.kind, 'uv', show(f));
     assert.equal(watcherLines(f, 'nothing is left to do').length, 0, show(f));
   });
   ```

Leave `scripts/autonomous-watcher.sh`, the self-adopted copy, as it is: the story plan re-renders it after the merge. The fix edits `cli/test/watcher-planning-driver.test.mjs`, so run that file alone with the single-file command. A run the tool layer moves to the background counts as not run.

**Deviations from plan:**

- Evidence downgrade (`cli` layer): `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passed the 600s foreground limit and the tool layer moved it to the background, so it counts as not run. That the new case passes, and that the file's other cases still do, rests on this file's **Proof** probe and on reading the changed condition. The harness later reported the background command's exit code as 0; its output was not collected. The Run gates phase's suite run verifies it.
