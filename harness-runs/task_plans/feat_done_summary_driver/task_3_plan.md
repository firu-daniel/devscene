### Task 3 — Launch the run driver while the run-complete entry is open

**Goal:** Make the watcher take the run driver on a launch whose ledger still has the run-complete entry `D` open, so the driver's new run-complete row runs rather than an engine session. Today the watcher's ready test stops at `Dc`, so a launch with only `D` open is "off" and goes straight to an engine session.

**Depends on:** Task 1, which adds `RUN_COMPLETE_ENTRY: Final = "D"` to `devscene-flow-host/src/devscene_flow_host/records/ledger.py`. This task's mirror test reads that constant out of that file, as it reads the others.

**Story-wide facts this task acts on.**
- The run driver gains a row owning `D`. It ticks `D` with the run summary in one commit, after which the drive hands off `next: done`. The watcher already launches no engine session on `next: done` (`autonomous-watcher.sh` → `planning_driver_run`), so this task changes no hand-off code.
- Local and job mode share `planning_driver_run` and the ready test, so the one change covers both. `remote-run.sh` decides nothing about the driver.
- The self-adopted `scripts/autonomous-watcher.sh` is refreshed by the post-merge re-render. Do not edit it.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`: `PLANNING_DRIVER_REVIEW_ENTRIES`, its comment, the header's READY paragraph and `PLANNING_DRIVER_OFF_REASON`.
- `cli/test/watcher-planning-driver.test.mjs`: the header, `OFF_REASON`, the mirror test, the Phase D ready cases, the new `ALL_DONE_LEDGER` constant and the parametrised `…resolved on the ledger and ${name}…` loop.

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
  - Update `REVIEWS_DONE_LEDGER`'s doc comment to say `D` is the one open entry. Its one remaining user is the renamed `'Dc done and D open …'` case above.
  - Add, after `REVIEWS_DONE_LEDGER`, `/** Every entry the driver takes resolved, `D` included. */ const ALL_DONE_LEDGER = phaseADoneLedger({ ...BEFORE_GATES, G: 'x', Dd: 'x', Ds: 'x', Do: 'x', Dc: 'x', D: 'x' });`.
  - The parametrised loop titled `` `planning, Phase A and the implemented-branch reviews resolved on the ledger and ${name}: the driver is ${withPair ? '' : 'not '}launched` `` plants `REVIEWS_DONE_LEDGER` today. With `D` in the ready list, that ledger launches the driver, so the `'no answered pair the driver raised waits'` arm (`withPair = false`, asserting `['engine']` and one off line ending in `OFF_REASON`) would fail. Change the loop's `writeFile(join(f.dir, LEDGER), REVIEWS_DONE_LEDGER, 'utf8')` to plant `ALL_DONE_LEDGER`, and retitle it `` `every entry resolved on the ledger, D included, and ${name}: the driver is ${withPair ? '' : 'not '}launched` ``. Keep both arms' assertions unchanged: the `withPair = true` arm still expects `['uv', 'engine']`, since an answered pair the driver raised launches it on any ledger (`planning_driver_ready`'s `planning_driver_answered_park` test), and the `withPair = false` arm is now the all-done case, expecting `['engine']` and exactly one off line ending in the new `OFF_REASON`. Add no separate all-done case: this arm is it.
  - Every other case in the file plants a ledger with an entry before `D` open or plants no ledger, so its expectation does not change.

**Verification:**

- `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passes. On a host where the suite's pilot fixture skips (`pilotFixture` returning `null`), record those cases as skipped, never as passing.
- `grep -n 'PLANNING_DRIVER_REVIEW_ENTRIES=' cli/templates/scripts/autonomous-watcher.sh` prints exactly one line, ending `Dc D"`.
