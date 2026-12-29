### Task 21 — Prove that no server is left and no other one stopped

**Goal:** Through whole runs, the dev server lives only while tests run, every stop and every question finds it gone, and a process the run did not start is never touched.

**Depends on:** Task 17's servers with `starts()` and `alive()`. Task 18's planted run. Task 13: every end of a call stops the server, but for a tester that is out and a server that is still starting. Task 16: a new `run` stops an older one first.

**On the number of cases.** `tests/test_dev_server.py`, `tests/test_dev_server_record.py` and `tests/test_interactive_tests_row.py` cover the start, the record and each end of a single call. Here a case must run over more than one call or more than one part of the run.

### Targets

- `devscene-flow-host/tests/test_terminal_tests_server.py` (new)

**Work:**

- [ ] One server serves every test of a round, with one start and one URL. It is gone before the findings are handed over, a new one is started for the next round, and none is alive when the gates start.
- [ ] The session cut while a tester is out: the server lives on. The next `run` stops it before it starts another, so that one is alive. The same with a question open, with STOP present and with `E` marked skipped: none is alive after the call.
- [ ] A listener that is not the run's on the first port: the run takes the next one, and that listener still answers at the end. The same when it takes the recorded port after the run's server died.
- [ ] A server that dies between two tests is started again on its port, and the next test runs. A server that does not start: the question, the answer, and the same session goes on. A tester's `blocker`, and three returns that cannot be read: the same, with the results so far kept.
- [ ] STOP, the kill switch and PAUSE between two testers, and three overloaded returns: `action: stopped` names the file and the command, no server is alive, and the run goes on once the file is deleted and the command typed.

**Verification:**

- After each case `alive()` is empty, but for a listener the case itself started.
- No case asserts a duration.

**Deviations from plan:**

- Evidence downgrade: the cases ran here against a stand-in for `ps`, not the real one, because the run's sandbox does not let `ps` run. The stand-in is first on `PATH` and lists the processes `lsof` shows, as `tests/test_dev_server.py` already does. Where `ps` runs, the same cases use the real one; that path was not executed in this unit.
