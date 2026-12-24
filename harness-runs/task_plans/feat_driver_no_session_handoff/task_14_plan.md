### Task 14 — Bring the flow host's README in line with the driver's endings

**Goal:** `devscene-flow-host/README.md` describes the driver as the code now behaves, with no hand-off to an engine session.

**Depends on:** Tasks 4, 5, 7, 9, 10, 12 and 13, whose behaviour it documents. Read the module docstrings they changed, and write from those:

- `host/gate_round.py`: on the launcher's `in-session`, the driver starts the run copy's `run-test-suite.sh` itself, unsandboxed, in a process group of its own, and ends it on STOP, the kill switch or PAUSE.
- `host/ledger_skips.py` and `host/setup_functions.py`: the setup row marks an open `E` or `R4` `[-]` and records `qa` on the `- remote-skipped:` line.
- `host/docs_phase_off.py` and `host/docs_phase_off_park.py`: a docs phase found off parks at `switched_off`; the answered run writes the documents or records the phase as off. An unreadable committed list ticks the entry with its cause logged and observed.
- `host/engine_run.py` and `commands/run_driver.py`: an open entry no row owns is a fault, exit `2`, naming it; the only hand-off is `next: done`, after the end-of-run checks.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **The run driver.** and **The phase table.**: the setup row's skip, the fault, and `done` as the only hand-off; drop the passages on handing off at an unowned or still-open entry.
- [ ] **A user-review round's start.**, **… Run gates.** and **… docs phase**: drop *"An engine session takes over only at `R4`…"*, *"the drive hands off at `RG`"* and the paragraph **Where the engine session takes over.**; say what the driver does instead. Do the same for the task run's Run gates and docs rows.
- [ ] **Check 22 for the round's Run gates.**: the check now holds `resolve`'s `fix` edge alone.
- [ ] The `devscene-run-driver` section: its opening sentence, the exit-status rows `0`, `2` and `3`, and the paragraph on the watcher's launch.

**Verification:**

- `grep -nE 'hands off at|in_session|takes over only|leaves it open' devscene-flow-host/README.md` prints nothing.
- Every remaining `engine session` sentence is about a launch whose driver could not start, a ledger or record such a session wrote, or `devscene-run-reports`.
- Every module and symbol the changed paragraphs name exists.
