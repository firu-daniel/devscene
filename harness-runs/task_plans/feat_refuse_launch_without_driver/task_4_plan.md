### Task 4 — Move the keep-awake, placeholder, stall and push-refusal suites to launches that take the driver

**Goal:** the suites that watch a running session's process — its keep-awake hold, its sandbox placeholders, its silence and its refused pushes — launch through the run driver and still check what they check today.

**Depends on:** Task 1. It gives `createWatcherFixture(t, { driver: true })`: each launch goes to a stand-in driver that runs the suite's stub as one session, then answers `next: done`, `stopped: pause` after a `PAUSE_ACK`, `stopped: park` over an unanswered question, or exit `2` after a session that exits non-zero. `launches()` returns `{ engine, argv, topLevel }` per launch. Task 6 later refuses a launch without a driver, which is why these suites move first.

### Targets

- `cli/test/watcher-keep-awake.test.mjs`
- `cli/test/watcher-placeholder-host.test.mjs`
- `cli/test/watcher-stall-host-sleep.test.mjs`
- `cli/test/watcher-stall-reset-payloads.test.mjs`
- `cli/test/watcher-push-refusal.test.mjs`

**Work:**

- [ ] All five pass `driver: true` wherever a case launches, and count launches with `launches()`. The process tree is now the launch subshell, the driver, then the session. Keep each suite's own way of ending a hung stub (`HUNG_BODY` and its release file), because inside the gate sandbox a kill reaches only the launch subshell.
- [ ] `watcher-keep-awake.test.mjs`: on a driver launch the watcher takes the hold for its launch subshell, writes that pid as `engine_pid`, and releases the hold when the driver ends (`autonomous-watcher.sh` → `planning_driver_run`). Assert that the hold waits on the recorded `engine_pid`, is gone once the run has ended, never changes the classification, and leaves no text in the stream. A session exiting 3 is now `failed` with the driver's `(exit 2)`. Restate the header's rule, which names the engine's own pid.
- [ ] `watcher-placeholder-host.test.mjs`: with the driver on, the manifest also lists `.mcp.json` under the planted plugin directory; add it to the exact lists. Where a case read the resume wording of the second prompt after a stall restart, assert the second launch and the watchdog's `resumed` notification instead.
- [ ] `watcher-push-refusal.test.mjs`: keep every outcome, in particular that a session exiting 0 after a refused push is `failed`. If a clean driver stop would hold such a push instead of refusing it, have the stub end on `next: done`, the answer after which a refusal still fails the run.
- [ ] Correct each suite's header where it describes the session as the watcher's own child.

**Verification:**

- The five suites pass, and every case that launches shows the expected entries in `launches()`.
- After each suite, no `sleep`, stub or holder process of a case is left running.
- No case was removed.

**Deviations from plan:**

- Evidence downgrade, *"After each suite, no `sleep`, stub or holder process of a case is left running"*: a process listing after the suites was refused (`pgrep: Cannot get process list`, `sysmon request failed`). What was executed instead: every keep-awake case that takes a hold asserts its holders gone; the host-sleep cases assert the stub gone; the hung-stub cases assert the stub was released before its bound. For the push-refusal stubs, and for the stub's and driver's processes elsewhere, the claim rests on reading: each pass script `wait`s and its pipes close only when the stub exits.
- `watcher-stall-reset-payloads.test.mjs`: the header's RED ONCE records were not rerun on driver launches. By reading, those saying a mutated case ends `completed` look out of date independently of this task: the relaunched stub writes no ledger, and `classify_run_exit` now makes a ledger-less exit after a stall restart `paused` / `unfinished`. Left unchanged, because restating them needs the mutations rerun.
- **Assumption:** fixtures shared with cases that launch nothing (`job-sweep`, `status`, start refusals) take `driver: true` too — reversible, test-only.
