### Task 23 — Prove takeovers and the observations of the tests

**Goal:** A headless run that takes a run over skips the interactive tests as today, and a session after it leaves them skipped. What went wrong in the tests is in the committed observations once each, however many sessions took part.

**Depends on:** Task 18's planted run, which can go on headless. Task 10's entries: `UI test <N> was blocked`, `The dev server of the interactive tests could not be checked`, `The interactive tests needed three or more QA rounds`; the first is not added when a note of the session's already reports that test as blocked, nor the second when one already reports an unverified dev server. Task 15: a headless drive never runs the row.

**Where the session's notes come from.** During the fixes the session writes to `<stateDir>/scratch/session_observations/<branch>.md`, and the run's observations step takes that file over (`host/observations_step.py`). That does not change.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_takeover.py` (new)

**Work:**

- [ ] A headless drive takes over in the middle of round 1, with one test ticked and one failed, and in a second case while the fixes of round 1 are open. In both `E` becomes `[-]` with `remote-skipped: qa` in one commit, no server and no tester is started, and the run goes on to the gates. The files of the unfinished round stay uncommitted as they were.
- [ ] The command typed after that: `E` stays skipped, nothing is tested, and a server the first session left is stopped.
- [ ] A run over three sessions with a test blocked in two rounds, an unreadable process table, three failed rounds and a note of the session's from the fixes. The committed observations file has each of the four entries once.
- [ ] The same run when the first session had begun the tests from its instructions and noted the blocked test itself, under a heading of its own such as `The login test could not run`, with `test <N>` and `blocked` in the evidence. It had also noted the unverified server under a heading of its own, such as `The server was used without a check`, with `the dev server's liveness was not verified` in the evidence. The committed file has exactly one entry for that test and exactly one for the server, both the session's, and none headed `UI test <N> was blocked` or `The dev server of the interactive tests could not be checked`.

**Verification:**

- The headless cases compare with a headless run whose tests nobody began, but for the ticks and commits the session had made.

**Deviations from plan:**

- Two files beside the target changed. The stand-in for `ps` that `test_terminal_tests_server.py` held moved to `fake_interactive_tests.py` as `plant_process_table`, since the typed command after a takeover can stop a server only with a readable process table. `refuse_process_table`, beside it, plants the unreadable one.
- **Assumption:** in the last case the first session's round is planted as its commit and its notes, with the recorded graph digest unchanged, so the run asks nothing about changed graphs. Task 20's suite proves that question. Reversible: one function of the new test file.
- **Assumption:** the fixes of round 1 are open with one of the two made, not with none. Reversible: one argument.