### Task 5 — Move the job, run-profile and analytics suites to launches that take the driver

**Goal:** the job-mode suite, and the suites on the per-run profile, the run analytics and the work intervals, launch through the run driver and still check what they check today.

**Depends on:** Task 1. It gives `createWatcherFixture(t, { driver: true })`: each launch goes to a stand-in driver that runs the suite's stub as one session, then answers `next: done`, `stopped: pause` after a `PAUSE_ACK`, `stopped: park` over an unanswered question, or exit `2` after a session that exits non-zero. `launches()` returns `{ engine, argv, topLevel }` per launch, `argv` being the driver's whole argument vector and `topLevel` the clarification directory's top-level names when the driver was called. The stand-in's session gets a fixed prompt, so a prompt's wording can no longer be asserted. Task 6 later refuses a launch without a driver, which is why these suites move first.

### Targets

- `cli/test/watcher-remote-job.test.mjs`
- `cli/test/watcher-run-profile.test.mjs`
- `cli/test/watcher-run-analytics.test.mjs`
- `cli/test/watcher-work-intervals.test.mjs`

**Work:**

- [ ] All four pass `driver: true` wherever a case launches, and count launches with `launches()`. `watcher-remote-job.test.mjs` uses its own agent stub and environment; check that both still reach the planted plugin records and the `uv` stub. Its assertions on the session's own arguments (`--settings`, the `--add-dir` order) stay, since the stand-in passes the shared flags on.
- [ ] `watcher-remote-job.test.mjs`, prompt wording. In the `answer:` case, assert that the driver found the restored pair at the top level. In the pause-note cases, assert where the note file ends up, the log line, and the record's `pause_note_stale` while the launch runs, which the stub can copy from the registry. In the auto-resume and in-job usage cases, assert the second launch and the bundle's `pause_note_stale`. Every assertion on the status, the decision, the counters, the notifications and the reports stays.
- [ ] `watcher-remote-job.test.mjs`, the `phases.qa` case, which runs a `task`, a `user_review` and a `docs` job for each value of `phases.qa`. Set `phases.docs` to `true` in the configuration the case writes, for both values: the watcher takes the driver for a docs launch only with it on, and the fixture leaves it as `init` writes it. In a job the main checkout and the run copy are one checkout, so that one write covers both. In place of the prompt clause, assert on the driver's arguments (`argv`): the `task` and `user_review` jobs carry `--remote-skipped qa` with `phases.qa` on and no `--remote-skipped` with it off, and the `docs` job never carries it.
- [ ] `watcher-remote-job.test.mjs`, header: bring its account of the prompts, and the record of cases run red once, in line with what the cases now assert.
- [ ] `watcher-run-profile.test.mjs`, `watcher-run-analytics.test.mjs` and `watcher-work-intervals.test.mjs`: keep every assertion on the profile a session was started with, the analytics commits and pushes, and the one start and one stop per launch. Correct the headers where they describe the session's place in the launch.

**Verification:**

- The four suites pass, and every case that launches shows the expected entries in `launches()`, the bounded auto-resume cases included. The `phases.qa` case shows three per value of `phases.qa`, with the engines `task`, `user_review` and `docs`, and each job still ends `job: completed stop`.
- No case of the job suite was removed. Each assertion on prompt wording has one of the replacements above.
- No other suite still launches without a driver. For each suite `git grep -l 'createWatcherFixture(' -- cli/test` lists, either it passes `driver: true`, or it plants its own driver (`watcher-planning-driver.test.mjs`, `watcher-held-push.test.mjs`), or reading it shows that it launches nothing. Name any other in the task's record: Task 6 would break it.
