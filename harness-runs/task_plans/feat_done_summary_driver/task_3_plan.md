### Task 3 — Launch the run driver while the run-complete entry is open

**Goal:** Make the watcher take the run driver on a launch whose ledger still has the run-complete entry `D` open, so the driver's new run-complete row runs rather than an engine session. Today the watcher's ready test stops at `Dc`, so a launch with only `D` open is "off" and goes straight to an engine session.

**Depends on:** Task 1, which adds `RUN_COMPLETE_ENTRY: Final = "D"` to `devscene-flow-host/src/devscene_flow_host/records/ledger.py`. This task's mirror test reads that constant out of that file, as it reads the others.

**Story-wide facts this task acts on.**
- The run driver gains a row owning `D`. It ticks `D` with the run summary in one commit, after which the drive hands off `next: done`. The watcher already launches no engine session on `next: done` (`autonomous-watcher.sh` → `planning_driver_run`), so this task changes no hand-off code.
- Local and job mode share `planning_driver_run` and the ready test, so the one change covers both. `remote-run.sh` decides nothing about the driver.
- The self-adopted `scripts/autonomous-watcher.sh` is refreshed by the post-merge re-render. Do not edit it.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`: `PLANNING_DRIVER_REVIEW_ENTRIES`, its comment, the header's READY paragraph and `PLANNING_DRIVER_OFF_REASON`.
- `cli/test/watcher-planning-driver.test.mjs`: the header, `OFF_REASON`, the mirror test and the Phase D ready cases.

**Work:**

- [ ] `autonomous-watcher.sh`:
  - Set `PLANNING_DRIVER_REVIEW_ENTRIES="A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f G Ds Do Dc D"`.
  - Its comment's mirror list ends *"…, OBSERVATIONS_ENTRY, CLARIFICATION_DIGEST_ENTRY then RUN_COMPLETE_ENTRY"*, and its row list ends *"…, the clarification-digest row and the run-complete row"*.
  - In the header's READY paragraph, name the run-complete entry after the clarification digest, add `` `D` `` to the backticked id list, and end the mirror sentence *"…, clarification-digest row and run-complete row, the last owning RUN_COMPLETE_ENTRY"*.
  - In `planning_driver_ready`, set `PLANNING_DRIVER_OFF_REASON` to `the ledger's planning, Phase A, the implemented-branch reviews, the branch review, the skeptic review, the Run gates phase, the branch statistics, the improvement observations, the clarification digest and the run-complete entry are all done, so none is pending`. Change nothing else in the function.
- [ ] `watcher-planning-driver.test.mjs` → header: extend the entry list and the constant list in the bold rule paragraph with `D` and `RUN_COMPLETE_ENTRY`, as the clarification-digest branch extended them with `Dc`. Set `OFF_REASON` to the literal above.
- [ ] `watcher-planning-driver.test.mjs` → the mirror test: rename it to end *"…, OBSERVATIONS_ENTRY, CLARIFICATION_DIGEST_ENTRY then RUN_COMPLETE_ENTRY"*. Add `single('RUN_COMPLETE_ENTRY')` after `single('CLARIFICATION_DIGEST_ENTRY')`, and extend the failure message's list the same way.
- [ ] `watcher-planning-driver.test.mjs` → the Phase D ready cases:
  - Rename `'Dc done with D open, no answered pair waits: the driver is off, with the all-done reason'` to `'Dc done and D open, no answered pair waits: the driver is launched, then the engine session'`. Assert as the `'Do done and Dc open …'` case does: `['uv', 'engine']`, and no `planning driver off` line. The stub driver's hand-off decides the engine call, as in that case.
  - Make `phaseADoneLedger` take `D` like the other ids: add `'D'` to the end of its mapped id list (after `'Dc'`), so it defaults open through `reviews[id] ?? ' '`, and drop the hard-coded `` `- [ ] ${'D.'.padEnd(8)} label for D` `` line. Add `D?: string` to its `@param` type, and change its doc comment to list `D` among the ids carrying `reviews`' marks, dropping *"and whose `D` is open"*. Every existing call passes no `D`, so it still plants `D` open.
  - Update `REVIEWS_DONE_LEDGER`'s doc comment to say `D` is the one open entry.
  - Add `'every entry done, D included, no answered pair waits: the driver is off, with the all-done reason'`. Plant `phaseADoneLedger({ ...BEFORE_GATES, G: 'x', Dd: 'x', Ds: 'x', Do: 'x', Dc: 'x', D: 'x' })` and assert the old case's two expectations: `['engine']`, and exactly one off line ending in `OFF_REASON`.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes. On a host where the suite's pilot fixture skips (`pilotFixture` returning `null`), record those cases as skipped, never as passing.
- `grep -n 'PLANNING_DRIVER_REVIEW_ENTRIES=' cli/templates/scripts/autonomous-watcher.sh` prints exactly one line, ending `Dc D"`.
