### Task 13 — Drive a round's clarification digest through every interruption

**Goal:** Show that a stop, a pause, the kill switch, an API overload, a job out of time or a lost drive never leads to a commit of a half-written digest, a tick without its digest, a park on what was left, or a second copy of a block, in the same run copy and in a fresh checkout.

**Depends on:**

- Task 12: `ReviewDigestRun`, `PLANTED_DIGEST`, `clarify` and `digest_drive` in `tests/review_digest_drive_run.py`. Its commit wrapper unstages whatever the index already held before each call, the working files untouched, so a call commits only the paths it names, as the shipped wrapper does: a digest left staged is not swept into the drive's first ledger commit.
- Task 8: while `R5c` is open in `HEAD`, a saved `Call` at `commit` or `tick` is discarded and narrated `D: the drive stopped before the clarification digest was committed; running the step again`, under `[rounddigest-drive] `.
- Task 9: an `R5c` tick on disk that `HEAD` does not hold is reopened before anything commits the ledger.
- Task 11: `check_tree` leaves the digest out while `HEAD` has `R5o` resolved and `R5c` open.

**How the signals are planted.** As `tests/test_user_review_observations_interruptions.py` does: a replaced function that creates the STOP or `AUTONOMOUS_STOP` file while `write` runs (here `host/clarification_digest_step.py` → `append_blocks`), the commit wrapper creating PAUSE as it makes the observations commit, `HARNESS_JOB_DEADLINE_EPOCH`, and a narrator that raises. A fresh checkout is the run copy with the digest returned to `HEAD`, or removed where `HEAD` holds none, and the saved walk kept.

### Targets

- `devscene-flow-host/tests/test_user_review_digest_interruptions.py` (new)

**Work:**

- [ ] **A stop between `write` and `commit`**, by STOP and by the kill switch, each with a digest `HEAD` holds and with none: the drive answers `stopped: stop` or `stopped: kill-switch`, no version of the digest gains a block and `R5c` is open in `HEAD`. The next drive, in the same copy and in a fresh checkout, writes no question, narrates the re-run line, and makes one digest commit holding each missing block once with `R5c` ticked in it. A question added between the two drives gets its block too.
- [ ] **A kill inside the commit.** The digest is on disk, staged in one case, `R5c` is `[x]` on disk and open in `HEAD`, and the walk is saved at `commit`. The next drive does not park, and the commit that ticks `R5c` holds the digest; in the staged case, no earlier commit of that drive holds it. The same leftover with the saved walk lost ends the same way.
- [ ] **Stops before the step**, from a round with `R5o` open: a PAUSE raised by the observations commit, and a deadline short of a call once that commit lands, answer `stopped: pause` and `stopped: budget` with no digest written; with `R5s` open too, an undelivered statistics writer answers `stopped: undelivered`. Each next drive commits each missing block once and answers `next: R5`. With the digest row first in its drive, the same short deadline does not stop `write`.
- [ ] **A drive lost right after the commit.** `R5c` is `[x]` in `HEAD`; the next drive makes no further digest commit, calls `append_blocks` no time, narrates no re-run and answers `next: R5`, in the same copy and in a fresh checkout.
- [ ] **The working tree check outside the step.** With `R5c` resolved in `HEAD`, a modified committed digest parks the next launch on the modified-files question; with `R5o` still open, it parks too.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_digest_interruptions.py` passes.
- One helper asserts, after every resumed drive, that each committed version of the digest opens with the planted text and holds each `## question_<n>` key at most once.
- The header opens *"The rule this file exists to enforce"* and says that a real job's checkout and state restore are not covered.
