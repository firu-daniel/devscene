### Task 8 — Prove an interrupted start is made again

**Goal:** Show that a start stopped at any point leaves the checklist as it was, and that the next launch, in the same run copy or in a fresh checkout, makes the start again and hands off.

**Depends on:** Task 7, whose `devscene-flow-host/tests/docs_catalog_drive_run.py` plants the run copy and main checkout, drives `devscene-run-driver --engine docs`, returns each drive's answer, sessions and commits, and clones a copy to stand for a fresh checkout. The module sets `PD_BACKOFF_SECS` to `0` for every drive, one in a child process included, so retries go out with no backoff and this suite sets nothing itself. A completed start answers `0` with `consumed:` and `next: checklist`.

### Targets

- `devscene-flow-host/tests/test_docs_catalog_setup_interruptions.py` (new)

**Work:**

- [ ] Open the suite with a module docstring that begins *"The rule this file exists to enforce"*, states the behaviour the suite holds, and lists what it deliberately leaves uncovered: the ordinary start, the unsafe and the missing checklist and the failing reviewer to `tests/test_docs_catalog_setup_drive.py`, and anything else to the suite that holds it. Then write one parametrised case over the interruptions: a STOP file and a PAUSE file raised while the reviewer runs, the kill switch in the main checkout, three undelivered reviewer sessions in a row (an API overload), and a drive killed during the reviewer's session. For the kill, use the way `devscene-flow-host/tests/test_observations_kill.py` ends a drive.
- [ ] For each, assert the answer where there is one (`stopped: stop`, `stopped: pause`, `stopped: kill-switch`, `stopped: undelivered`), the checklist's bytes and its committed version unchanged, and that no ledger exists.
- [ ] For each, clear the cause and launch again, once in the same copy and once in a fresh clone. Both screen the checklist and hand off, and neither parks.
- [ ] Add the graph change: after an interrupted start, launch with a copy of the flows directory whose `docs_catalog_setup` graph differs in its `description` and in one node's name. The launch asks nothing and hands off. Do the same after a completed start.

**Verification:**

- `devscene-flow-host/tests/test_docs_catalog_setup_interruptions.py` passes, asserting no duration: its only clocks are bounded waits on a file.
- Its docstring opens with the required rule sentence and names what the suite leaves to others.
- Each case leaves the open entries of the checklist open, so the engine session goes on at the first one.
