### 1. Bound the grade suite's driver calls so a hang fails one case, not the whole file

**Site:** `cli/test/gate12-sandbox-round-grade.test.mjs`, its three `runRound` calls, none of which passes a `timeoutMs`:

- `async function grade(fixture, args = [])` → `const result = await runRound(fixture, ['grade', '--repo', GATE12_SLUG, ...args]);`
- `async function listedNotes(fixture)` → `const listed = await runRound(fixture, ['--list']);`
- the case `grade --row FR1 prints one FR1 not run line; --full-run with --row exits 1 with no result line` → `const refused = await runRound(fixture, ['grade', '--repo', GATE12_SLUG, '--full-run', 'x', '--row', 'FR1']);`

**Failing test:** `cli/test/gate12-sandbox-round-grade.test.mjs` — `test/gate12-sandbox-round-grade.test.mjs` (the file-level test, as the log reports it).

**Class:** Wrong behaviour

**Failure:** If the running program runs gate 4 (`npm test` in `cli`) and one driver call in this suite blocks, then `test/gate12-sandbox-round-grade.test.mjs` fails with `failureType: 'testTimeoutFailure'` and `error: 'test timed out after 1800000ms'`, failing the test gate.

**Failure as logged:**

```
  FAIL  4 npm test (exit 1, 2549 s)
        not ok 65 - test/gate12-sandbox-round-grade.test.mjs
          ---
          duration_ms: 1800003.621208
          type: 'test'
          location: 'cli/test/gate12-sandbox-round-grade.test.mjs:1:1'
          failureType: 'testTimeoutFailure'
          error: 'test timed out after 1800000ms'
          code: 'ERR_TEST_FAILURE'
          ...
```

and, from the slowest-files table:

```
  1927.0 s  test/gate12-sandbox-round-grade.test.mjs  (21 tests, 1 failed)
```

**Diagnosis:**

- **Class:** *new this round*. In round 1 the same file passed: 42 tests in 322.1 s (`harness-runs/test_run_logs/fix_run_analytics_driver_time/task_round_1.full.tests.tsv`).
- **One case blocked.** The 21 recorded tests are the file-level failure plus 20 finished cases, which took about 127 s together. The next case then blocked until the file timeout. Counting in file order, that is probably `SB2 pause-note: a paused status with the refusal question is not run, not parked, the question kept in its record`. This is an inference: the log names only the file.
- **This is not round 1's failure pattern.** There the 1800 s limits were reported 212 s to 780 s late, because the host slept. Here the timeout fired on time (`duration_ms: 1800003.621208`), so the test process was running while its child was blocked.
- **The root cause of the block is not established.** The suite calls the driver without a bound, so the log has no case name and no command. Reading `scripts/lib/gate12-sandbox-round/grade-state.sh` and `runs.sh` showed no wait or unbounded loop on this path, and their `gh` calls take `</dev/null`.
- **No link to this branch's change was found.** The branch does not touch this suite, `cli/test/helpers/`, `scripts/gate12-sandbox-round.sh`, `scripts/lib/gate12-sandbox-round/` or `cli/templates/scripts/lib/harness-run-lib.sh`. It does change `cli/templates/scripts/autonomous-watcher.sh`, but the suite only reads fixed strings from that file at load time, and a missing string throws rather than hangs.
- **The defect in the tree is the missing bound.** `cli/test/helpers/gate12-round.mjs` → `runRound` says of `timeoutMs` that "without it the call is unbounded". `cli/test/helpers/fixture.mjs`'s module header, choice 6, says a `--test-timeout` expiry kills the file's process and leaves a detached group running, and that "`timeoutMs` below the test timeout is the half that reaps". So one stuck call costs 30 minutes, loses every later case in the file and hides which case blocked.
- **The sibling suite had the same failure and this same fix.** `harness-runs/test_fix_plans/feat_graphscene_run_mode_task_round_1/finding_1.md` bounded `cli/test/gate12-sandbox-round-full-run.test.mjs` after an identical file timeout. `cli/test/gate12-sandbox-round-default-branch.test.mjs` uses the same bound.

**What this fix does not do:** it does not remove the unknown cause. If the block recurs, it shows as one named case failing with a `runBash timed out after … ms` rejection, and the remaining cases still run.

**Fix:**

- [ ] In `cli/test/gate12-sandbox-round-grade.test.mjs`, add `import { scaleBound } from './helpers/timing.mjs';` beside the other helper imports.
- [ ] Declare `const ROUND_BOUND_MS = scaleBound(120_000);` above `grade`, with the short comment its sibling `cli/test/gate12-sandbox-round-full-run.test.mjs` carries: it stays below `--test-timeout` at the maximum scale, so a stuck grade is killed with its group and fails its own case rather than cancelling the file.
- [ ] Pass `{ timeoutMs: ROUND_BOUND_MS }` as the third argument of all three `runRound` calls listed under **Site**.
- [ ] Keep every case and every assertion unchanged: none is deleted, skipped or weakened.
- [ ] Stay inside `cli/test/gate12-sandbox-round-grade.test.mjs`. Do not edit the shared helpers, `scripts/gate12-sandbox-round.sh` or `scripts/lib/gate12-sandbox-round/` under this finding.

## Already passing

**Cause:** already passing on a single-file run (42 of 42), with no earlier fix identified; the hang did not recur and the three driver calls are still unbounded

- **(a) Test run:** the file-level test `test/gate12-sandbox-round-grade.test.mjs`, the one file the finding names, before any edit.
- **(b) Command and result:** `npm test --workspace cli -- test/gate12-sandbox-round-grade.test.mjs` from the repository root printed `# tests 42`, `# pass 42`, `# fail 0`, `# cancelled 0`, `# duration_ms 52801.1455`. The case the diagnosis suspects, `SB2 pause-note: a paused status with the refusal question is not run, not parked, the question kept in its record`, passed in 1265.981458 ms. This was one run of the file alone, not under the full suite's load, so it does not show the intermittent block is gone.
- **(c) No code file was edited.** The **Fix** above is not applied: none of the three `runRound` calls passes a `timeoutMs`, so a recurrence would again cost the whole file.
