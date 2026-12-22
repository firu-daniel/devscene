### Task 14 — Drive a round's completion through every interruption

**Goal:** Show that a stop, a pause, the kill switch, an API overload, a job out of time or a lost drive never leads to a tick without its section, a park on what was left, or a second section, in the same run copy and in a fresh checkout.

**Depends on:**

- Task 13: `ReviewCompleteRun`, `PLANTED_SUMMARY`, its fake `run-summary.sh` and `complete_drive` in `tests/review_complete_drive_run.py`.
- Task 9: while `R5` is open in `HEAD`, a saved `Call` at `write`, `commit` or `tick` is discarded and narrated `D: the drive stopped before the round's section was committed; running the step again`; a saved park with no open question and no answered pair is discarded and narrated `D: the parked question is no longer open; running the step again`, both under `[roundcomplete-drive] `.
- Task 11: an `R5` tick on disk that `HEAD` does not hold is reopened before anything commits the ledger, and `check_tree` leaves the summary out while `HEAD` has `R5c` resolved and `R5` open.

**How the signals are planted.** As `tests/test_user_review_digest_interruptions.py` does: a replaced function that creates the STOP or `AUTONOMOUS_STOP` file while `write` runs (here `host/run_complete_step.py` → `write_summary`), the commit wrapper creating PAUSE as it makes the digest commit, `HARNESS_JOB_DEADLINE_EPOCH`, and a narrator that raises. A fresh checkout is the run copy with the summary returned to `HEAD`, or removed where `HEAD` holds none, and the saved walk kept.

### Targets

- `devscene-flow-host/tests/test_user_review_complete_interruptions.py` (new)

**Work:**

- [ ] **A stop between `write` and `commit`**, by STOP and by the kill switch, each with a summary `HEAD` holds and with none: the drive answers `stopped: stop` or `stopped: kill-switch`, no committed version gains the section and `R5` is open in `HEAD`. The next drive, in the same copy and in a fresh checkout, writes no question, narrates the re-run line, and makes one summary commit holding the section once with `R5` ticked in it.
- [ ] **A kill inside the commit.** The section is on disk, staged in one case, `R5` is `[x]` on disk and open in `HEAD`, and the walk is saved at `commit`. The next drive does not park, and the commit that ticks `R5` holds the section; no earlier commit of that drive holds it. The same leftover with the saved walk lost ends the same way, and so does a section an engine session left uncommitted with no walk of this row.
- [ ] **Stops before the step**, from a round with `R5c` open: a PAUSE raised by the digest commit, and a deadline short of a call once that commit lands, answer `stopped: pause` and `stopped: budget` with no section written; with `R5s` open, an undelivered statistics writer answers `stopped: undelivered`. Each next drive lands the section once and answers `next: done`. With the completion row first in its drive, the same short deadline does not stop `check`.
- [ ] **A drive lost right after the commit.** `R5` is `[x]` in `HEAD`; the next drive makes no further summary commit, runs the script no time, narrates no re-run and answers `next: done`, in the same copy and in a fresh checkout.
- [ ] **An answer the watcher archived unused.** The completion check has parked and is answered; a STOP ends that launch before any row, and the pair is moved to `answered/`, as the watcher does. With the cause cleared, the next drive narrates the second line above and finishes the round; with the cause standing, it parks with a new question.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_complete_interruptions.py` passes.
- One helper asserts, after every resumed drive, that each committed version of the summary opens with the planted text and holds `## User-review round 2` at most once.
- The header opens *"The rule this file exists to enforce"* and says that a real job's checkout and state restore are not covered.
