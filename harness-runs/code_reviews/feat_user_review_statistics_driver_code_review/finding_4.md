### 4. The watcher suite still tests a round handed off at `next: R5`, which the driver can no longer produce

**File:** `cli/test/watcher-planning-driver.test.mjs` (`ROUND_GATES_PASSED_HANDOFF`, and the test "a round handed off at next: R5 over a ticked RG: one session told the round and its Run gates have run") — "stdout: 'consumed:\nnext: R5',"

This branch changed the fixture's ledger to `roundLedger(['R5d', 'R5s', 'R5o', 'R5c', 'R5'])`, and its doc comment now reads "the closing entries `R5d` to `R5` open". The fixture's driver stdout still says `next: R5`. After this branch the run driver never hands off at `R5` while an earlier closing entry is open. `host/engine_run.py` step 7 hands off at `R5d` while it is open. Once the round's statistics row has run, step 9 hands off at the first open entry, `R5o`. The test therefore checks a hand-off the driver does not emit. The hand-off the task prompt adds, at the observations entry after the driver's statistics, has no case at the watcher level.

This is a Should Fix rather than a Must Fix: the watcher passes `next:` through without branching on its value (`cli/templates/scripts/autonomous-watcher.sh`, where `next_entry` is only logged and compared with `done`). So no observable wrong result follows today; the test just covers the wrong input.

**Fix:** make the fixture the hand-off the driver now emits after its statistics. In `cli/test/watcher-planning-driver.test.mjs`:

```js
/** The hand-off after the driver's Run gates and branch statistics: `R0` to `R5s` ticked, `R5o` the first entry the session runs. */
const ROUND_GATES_PASSED_HANDOFF = {
  status: 0,
  stdout: 'consumed:\nnext: R5o',
  files: { [LEDGER]: roundLedger(['R5o', 'R5c', 'R5']) },
};
```

Rename the test that uses it from `'a round handed off at next: R5 over a ticked RG: one session told the round and its Run gates have run'` to `'a round handed off at next: R5o over a ticked R5s: one session told the round and its Run gates have run'`. Leave its body unchanged.

This fix edits that one test file, so it is the only test the fix runs. Run it from the repository root as one plain foreground command: `npm test --workspace cli -- test/watcher-planning-driver.test.mjs`.

**Deviations from plan:** The suite's header doc comment also named the stale hand-off (*"after a hand-off at `next: RG` or `next: R5` alike"*); changed it to `next: R5o` so the header matches the renamed case. No other line changed.
