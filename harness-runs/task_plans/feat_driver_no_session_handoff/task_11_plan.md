### Task 11 — Move the round's gates, statistics and end-of-run suites off the `R5d` hand-off

**Goal:** The suites that left the docs phase off with `R5d` or `Dd` open, only to stop the drive there, end at a stop the driver still has.

**Depends on:** Task 10. Its contract: a docs phase found off while the entry is open parks the run at `<flow> switched_off`, exit `3` with `stopped: park`; no drive answers `next: Dd` or `next: R5d`. With the entry `[-]` in the planted ledger and `docs=false` on its `- phases:` line, the docs row is resolved and the drive goes on.

These suites check the Run gates, the statistics and the end-of-run step, not the docs phase.

### Targets

- `devscene-flow-host/tests/review_statistics_drive_run.py`
- `devscene-flow-host/tests/test_user_review_run_gates_drive.py`
- `devscene-flow-host/tests/test_user_review_run_gates_interruptions.py`
- `devscene-flow-host/tests/test_user_review_statistics_drive.py`
- `devscene-flow-host/tests/test_user_review_statistics_interruptions.py`
- `devscene-flow-host/tests/test_user_review_end_of_run_drive.py`

**Work:**

- [ ] In the two Run gates suites, plant the ledger entries after `RG` as resolved, `R5d` as `[-]`, so a drive that ends after the gates answers `next: done`; replace each expected `next: R5d`, keeping its `consumed:` part.
- [ ] In the statistics helper and suites, plant `R5d` as `[-]` where the case is about the statistics. Turn the case that checked the statistics do not run while `R5d` is open into one that shows the park comes first and no statistics session starts.
- [ ] In `test_user_review_end_of_run_drive.py`, turn the case that checked no end-of-run check runs at a hand-off at `R5d` into one that shows none runs on the docs park, and that the check is applied once the answered run finishes.

**Verification:**

- The five suites pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -nE 'next: (R5d|Dd)\b' -- devscene-flow-host/tests ':(exclude)devscene-flow-host/tests/test_engine_run.py' ':(exclude)devscene-flow-host/tests/test_statistics_drive.py'` prints nothing; the two excluded suites are Task 12's.
- `git diff` shows no assertion about sessions, commits or prompts removed.
