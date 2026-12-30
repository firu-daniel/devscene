### Task 15 — Prove takeovers and observations of these fixes

**Goal:** Prove what a headless run does that takes over in the middle of these fixes, and that what went wrong in them is in the round's committed observations once each, however many sessions took part.

**Depends on:** Task 6, by which a headless start with such a fix open restores the run copy before its gates; Task 7, whose step derives four conditions for these fixes and leaves out a session's note of the same; Task 8, whose `drive_session` plays the fixes' agents.

### Targets

- `devscene-flow-host/tests/test_terminal_round_tests_takeover.py`
- `devscene-flow-host/tests/test_terminal_tests_takeover.py` — the docstring only

**Work:**

- [ ] Takeover: a further parameter of the headless case cuts the round with the implementer of the list's second finding out, after it changed a tracked file and added a new one. The headless drive asks nothing, marks `R4` `[-]` with `remote-skipped: qa`, starts no server, tester, implementer or reviewer for the open finding, puts both files back before the gates, and ends the round as an untouched one does. In a parameter with a failed gate round, the test fix's commit holds nothing of the interrupted fix.
- [ ] The command typed after that takeover fixes nothing, leaves `R4` skipped and ends the round. Add it as a parameter of the existing case, for one stop alone.
- [ ] Observations, in the case of three sessions: among the fixes one needs three failed reviews, one is closed without a fix in the first session and one in the last, and one commit holds no work. The first session's notes file, in an earlier version's form, already reports the finding closed in it and one problem of its own. The committed file has each condition once, with the cause and the test round, and the session's own problem. The notes file is gone.
- [ ] The report: what the user is told at the end is still the blocked test and the unchecked server, with a `session_report` file of an earlier version on disk that nothing reads.
- [ ] Bring the header in line, and correct the last bullet of `test_terminal_tests_takeover.py`'s *"Deliberately not covered"*, which says that a round's session runs its tests itself.

**Verification:**

- `test_terminal_round_tests_takeover.py` and `test_terminal_tests_takeover.py` pass.
- A headless drive that finds a tester's leftovers and no open fix still leaves them byte for byte, as the unchanged parameter asserts.
