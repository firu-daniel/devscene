## Goal

Change this repository's Run gates round so that its gates call the real `git` binary instead of Apple's `/usr/bin/git` shim, and so that gate 13j runs the `devscene-flow-host` tests on 4 parallel workers.

The round is now about 40% to 60% of a run's whole duration: 95 to 134 minutes on `feat_user_review_done_summary_driver`, `feat_docs_since_last_survey_driver` and `feat_user_review_docs_driver`. Gate 4 and gate 13j are at least 95% of it. Gate 13j took about 100 s in early December. It took 2,433 s, 2,882 s and 4,813 s on those three branches, and is now longer than gate 4. It runs one test at a time: while it ran on 2026-12-23, the 10-core Mac was about 78% idle.

The next branch, `feat_docs_catalog_setup_driver`, needed two rounds, which together took about 74% of its run (272 of 369 minutes):

| Round | Gate 4 | Gate 13j | Whole round |
|---|---|---|---|
| 1 (failed on gate 6d) | 3,028 s | 4,909 s | 8,154 s (136 min) |
| 2 (passed) | 3,107 s | 4,890 s | 8,206 s (137 min) |

Baselines to compare this branch with, measured by the maintainer's session on 2026-12-23 on `dev` at `1685c5f53`, outside the sandbox and outside a round, one gate at a time, with no harness run active:

| Gate | Command | Time | Result |
|---|---|---|---|
| 4 | `npm run test --workspace cli`, with the round's reporter arguments | 1,306 s | 5,207 tests: 5,203 passed, 4 skipped |
| 13j | `bash scripts/python-service.sh --package devscene-flow-host test`, serial | 1,522 s | 5,246 tests, all passed |

Inside the two rounds above, gate 4 took about 2.3 times as long and gate 13j about 3.2 times, so compare these figures only with runs made the same way. Both gates call `git` through Apple's shim, but outside a round the shim rarely starts `xcodebuild -license check`, so these baselines do not show the full cost of the shim.

## Decided

- 2026-12-22: both changes go on one branch.
- 2026-12-22: gate 13j gets 4 workers, not one per core. More parallelism in gate 4 was tried before and did not shorten it as expected, because gate 4 already keeps the machine busy. Gate 13j does not.
- 2026-12-22: no test is skipped, and no gate's earlier pass is reused in a later round. Changes have broken tests that nobody expected them to reach.
- 2026-12-22: the maintainer takes the before and after timing by hand after the merge, on an idle machine. The run takes no timing, records no figure and does not wait for one.
- Measured on 2026-12-22 on the maintainer's Mac, with Xcode selected and no other `git` installed: inside a live sandboxed round, 362 of 369 sampled `git` calls through the shim also started `xcodebuild -license check`, which took about half of the sampled time. The same calls outside the round did not start it, so a check outside a round does not show the full cost.

## Not this branch's work

- Making gate 4's test files faster, or changing how many of them run at once.
- Parallel workers for the other Python packages' tests.
- The `git` that a run uses outside its gates.

## Done when

- On a Mac where `git` resolves to Apple's shim, every `git` call that looks `git` up on `PATH` during a round, including one made by a script under test, reaches the real binary.
- On a host where `git` is not Apple's shim, Linux included, the round uses the same `git` as before.
- When the real binary cannot be found, the round says so and still runs with the `git` it has.
- Only `git` changes: every other tool the gates call resolves as it did before.
- Gate 13j runs on 4 workers, and runs and reports the same tests as a serial run of the same tree.
- The `devscene-flow-host` tests pass on 4 workers in three consecutive runs, and still pass serially.
- A failing `devscene-flow-host` test still fails gate 13j, and the round's log still names the test and shows its failure.
- Gate 13j is still reported as BLOCKED, not failed, where the package's environment is not provisioned.
- No test is removed, skipped or weakened to make it pass in parallel.
- The documentation of the gates says which `git` they use and how many workers gate 13j runs on.

