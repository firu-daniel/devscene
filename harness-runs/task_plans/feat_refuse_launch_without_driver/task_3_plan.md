### Task 3 — Move the inbox-drop and completion suites to launches that take the driver

**Goal:** the suites that drop a file into the inbox, and those that read the `completed` notification, launch through the run driver and still check what they check today.

**Depends on:** Task 1. It gives `createWatcherFixture(t, { driver: true })`: each launch goes to a stand-in driver that runs the suite's stub as one session, then answers `next: done`, `stopped: pause` after a `PAUSE_ACK`, `stopped: park` over an unanswered question, or exit `2` after a session that exits non-zero. `launches()` returns `{ engine, argv, topLevel }` per launch, `argv` being the driver's whole argument vector. The stand-in's session gets a fixed prompt, so a prompt's wording can no longer be asserted. Task 6 later refuses a launch without a driver, which is why these suites move first.

### Targets

- `cli/test/watcher-review-drop-payloads.test.mjs`
- `cli/test/watcher-remote-dispatch.test.mjs`
- `cli/test/watcher-sandbox-refusal.test.mjs`
- `cli/test/watcher-completed-summary.test.mjs`
- `cli/test/watcher-headless-qa-skip.test.mjs`

**Work:**

- [ ] All five pass `driver: true` wherever a case launches locally, count launches with `launches()`, and assert no launch the same way where nothing may start. Every assertion on the placed file, the commit, the clone, the record, the archive and the `gh` calls stays.
- [ ] `watcher-headless-qa-skip.test.mjs`: assert the skip on the driver's arguments in place of the prompt's clause. With `phases.qa` on, a task launch and a round each carry `--remote-skipped qa`; with it off neither does, and a docs launch never does. The `completed` detail's assertions stay. Rewrite the header, which says no driver is ready.
- [ ] `watcher-completed-summary.test.mjs` and `watcher-headless-qa-skip.test.mjs`: for the cases that launch the docs engine, turn `phases.docs` on in the configuration the fixture commits and pushes to its default branch, so that the main checkout and the run copy cut from that branch both have it. Today a docs launch is ready only with it on in the main checkout, and Task 6 asks it of the run copy too.
- [ ] Correct each suite's header where it describes an agent launch without a driver.

**Verification:**

- The five suites pass, and every case that launches shows the expected entries in `launches()`, with the engine its file name routes to.
- In `watcher-remote-dispatch.test.mjs`, a remote drop still shows no local launch at all.
- No case was removed.
