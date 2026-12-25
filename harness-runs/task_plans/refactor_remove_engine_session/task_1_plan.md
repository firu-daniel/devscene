### Task 1 — Move the run driver suite to drives that end at `done`, and pin the vector the driver receives

**Goal:** every case of the run driver suite that is not about the engine session itself passes with a driver that finishes the run, and the arguments and environment the driver receives are asserted as literals. The watcher does not change in this task, so a pass proves the literals against the code as it is today.

**Where this task stops.** Task 2 removes the engine session from the watcher and deletes or rewrites the cases that need one. Leave those cases as they are here, and give them their ledger-entry answer explicitly:

- `a hand-off of consumed: 2 / next: A archives pair 2 and launches the engine session`
- `a round handed off at next: R5o over a ticked R5s: …`
- `a round with phases.qa on, handed off: the session is told to skip the QA run …`
- `a started round resumed on the engine session's own answered park: …`
- `a round with a check configured, handed off at next: R5d to a session that finishes the ledger: …`
- `the round-started literal is the one the user-review command reads`

### Targets

- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] Give the stub `uv` an answer that finishes the run: status `0`, `consumed:` then `next: done`, after closing every open entry of the ledger and of the docs checklist in the working copy, as the stub agent does today. Make it the default answer, so a case that plants a ledger of its own keeps that ledger until the driver is called.
- [ ] Move every case that only needs a launch to take the driver to that answer: the readiness cases, one per open ledger entry; the removed-setting cases; the job cases; and the round cases on the driver's arguments. Each now expects one driver call and no agent session. Drop "then the engine session" from their names.
- [ ] Split what a case checks today through the engine session. `a ready launch: …`, `a local round: …`, `a job round: …`, `a local launch with phases.qa true: …` and `a job with phases.qa true: …` keep their assertions on the driver's call, the archived pairs and the ledger. Their prompt assertions go to Task 2 with the prompts, so move them into the cases listed above where they are not already there.
- [ ] Rewrite `expectedUvArgv` so that it no longer reads the engine session's arguments. Spell the shared session flags after `--` as literals, in the watcher's order: the agent CLI, `--settings` with the run's profile file, `--permission-mode dontAsk`, `--model` with the configured model, `--effort` only when the configuration sets it, `--add-dir` with the run copy, `--add-dir` with the main checkout's state directory, and in a job one more `--add-dir` per other entry of the profile's `additionalDirectories`. Take the profile path from the registry's `run_profile` in a local run, and the base profile in a job. Cover a launch with `agentEffort` set and one without.
- [ ] Update the suite's header to what the suite now checks.

**Verification:**

- `cli/test/watcher-planning-driver.test.mjs` passes against the unchanged watcher.
- `git diff --name-only HEAD` lists no file but the suite.
- Every case listed under **Where this task stops** still asserts an engine session, and no other case does.
- No expected value of the vector is read from the watcher, from a recorded session or from the driver's own call.
