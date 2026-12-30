### Task 18 — Prove takeovers, observations and the report of a round's tests

**Goal:** A headless run that takes a round over skips its interactive tests for good. What went wrong in the tests is in that round's committed observations once each, and the user is told of it at the end, however many sessions took part.

**Depends on:**

- Task 12's planted round, which can go on headless.
- Task 4's headings, `UI test <T> was blocked in user-review round <n>` and `The dev server of the interactive tests could not be checked in user-review round <n>`, and its report lines, `interactive test <T> is still blocked: <cause>` and `the dev server of the interactive tests could not be checked: the process table could not be read`, which the call that ends the round prints as `note:` lines.
- Task 11: `the round's interactive tests: <k> rounds` in the entry on units with three or more rounds, from three on.

### Targets

- `devscene-flow-host/tests/test_terminal_round_tests_takeover.py` (new)

**Work:**

- [ ] A headless drive takes over with a test ticked, one failed and a tester out. `R4` becomes `[-]` with `remote-skipped: qa`, no server and no tester is started, and the round goes on to its end. What no commit holds stays as it is.
- [ ] The command typed after that, in a second case where the headless run stopped at the gates: `R4` stays skipped, nothing is tested, and a server the first session left is stopped.
- [ ] A round over three sessions, on a branch whose task run already noted `UI test 1 was blocked`: test 1 blocked in two test rounds, no readable process table, three failed test rounds, and a note a session wrote while it had a finding fixed. The committed file has each of the four once for this round, and the task run's entry as it was. The third session's last call prints both report lines.
- [ ] The same three failed test rounds, with `R4` then marked `[-]` and committed by the user at the question: the entry on three rounds is there all the same.

**Verification:**

- The headless cases compare with a headless round whose tests nobody began, but for the ticks and commits the session had made.
- Every expected text is a literal written from the rules above.

**Deviations from plan:**

- The takeover's comparison with the untouched headless round leaves the run summary's text out: it counts the branch's commits, and the session made one more.
- The command typed after a takeover has two cases, one where the headless run parked before the gates passed and one where it stopped right after.
