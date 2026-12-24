### Task 2 — Move the park, ledger and running-count suites to launches that take the driver

**Goal:** the suites that check park resumes, the park-loop guard, ledger classification and the live-run count launch through the run driver, and still check what they check today.

**Depends on:** Task 1. It gives `createWatcherFixture(t, { driver: true })`: each launch goes to a stand-in driver that runs the suite's stub as one session, then answers `next: done`, `stopped: pause` after a `PAUSE_ACK`, `stopped: park` over an unanswered question, or exit `2` after a session that exits non-zero. `launches()` returns `{ engine, argv, topLevel }` per launch, `topLevel` being the clarification directory's top-level names when the driver was called. The stand-in's session gets a fixed prompt, so nothing can be asserted on the wording of a prompt any more. Task 6 later refuses a launch without a driver, which is why these suites move first.

### Targets

- `cli/test/watcher-park-resume.test.mjs`
- `cli/test/watcher-park-loop.test.mjs`
- `cli/test/watcher-remote-park-sequence.test.mjs`
- `cli/test/watcher-ledger-classification.test.mjs`
- `cli/test/watcher-running-count.test.mjs`

**Work:**

- [ ] All five pass `driver: true` wherever a case launches, count launches with `launches()`, and keep their assertions on the record, the archive, the notifications and the watcher log. `watcher-remote-park-sequence.test.mjs` starts jobs with its own agent stub and environment; check that both still reach the planted plugin records and the `uv` stub.
- [ ] `watcher-park-resume.test.mjs`: where a case asserts which answers the prompt named, assert instead that the driver found exactly those pairs at the top level when it was called. Replace the two cases on the prompt's Phase G wording with one per engine, `task` and `user_review`, asserting that a pair raised by Phase G is still at the top level when the driver starts: the prompt wording reaches no launch any more, but the pair must. Restate the header's second rule that way.
- [ ] `watcher-ledger-classification.test.mjs`: the two `note, …` cases assert the record's `pause_note_stale` in place of the prompt clause: `1` after an unfinished exit, empty after an exit with a `PAUSE_ACK`. Turn `phases.docs` on for the cases that run the docs engine, since a docs launch is ready only then.
- [ ] Correct each suite's header where it describes an engine session, a prompt or a case run red once that no longer matches.

**Verification:**

- The five suites pass, and every case that launches shows the expected number of entries in `launches()`.
- A failing session is still `failed`. Where a case asserted the session's own exit code in the notification, it now asserts the driver's `(exit 2)`.
- No case was removed except the two on the Phase G prompt wording, each of which has its replacement.

**Deviations from plan:**

- `watcher-park-loop.test.mjs`: the `pause-resume` subtest removes the finished ledger the resume before it wrote. Over a finished task ledger `planning_driver_ready` finds nothing pending and the launch would not take the driver.
- `watcher-ledger-classification.test.mjs`: the two `note, …` cases also read `pause_note_stale` as the relaunched session finds it, from a copy of the registry the stub takes, because the relaunch's own exit writes the field again. The header's red records were rerun against the fixture's installed watcher under eight mutations and restated from the results. The record for `spawn_engine`'s read kept job-mode only is gone, since that read reaches only the prompt.
- No case in the five suites asserted a session's own exit code in a notification, so none changed to `(exit 2)`. The failing-session case in `watcher-running-count.test.mjs` still asserts `failed`.
- **Assumption:** the cases that launch nothing (the four that call `classify_run_exit` directly, and the `running_count` cases that seed records) keep a fixture without `driver` — reversible, test-only.
