### Task 13 — Drive a round's completion end to end, with stubbed agents

**Goal:** Show through whole `devscene-run-driver --engine user_review` drives that a round is checked, its section committed with `R5` ticked in one commit and handed off `done`, that a failed check parks it, that no failure of the section stops it, and that every earlier section keeps its bytes.

**Depends on:**

- Task 10: `ReviewDigestRun(tmp_path, monkeypatch, *, r5o_open=False, r5s_open=False, planted=…, complete_mark="x")` in `tests/review_digest_drive_run.py`, whose round 2 is active, `R5c` open and every earlier entry resolved; its `digest_drive(…)`; and from its bases `tick`, `write`, `commit`, `read`, `questions`, `question`, `answer`, `marks`, `killed_drive` and `lose_walk`. Its commit wrapper commits only the paths of its call, under the shipped subjects (`unit-commit-lib.sh` → `ucl_artifact`).
- Task 11: the row `user_review_run_complete`, owning `R5`, narrating `[roundcomplete-drive] `, last in the table. It makes the call `--artifact run-summary --flip R5 --push`, subject `chore: Add run summary for feat_x`, or `--artifact ledger-flip --entry R5 --push`, subject `chore: Flow progress R5 for feat_x`.
- Task 8: a failed write or commit is logged as `D: the run summary was not written: <cause>` or `D: the run summary was not committed: <cause>`, adds a `silent-failure` observation and leaves no summary modified or staged.
- Task 5: the park of a failed check names each open entry and each differing `phases.*` value, and `R5` as the entry that stays open.

**Where this task stops.** Stops, pauses, kills, budgets and lost drives are Task 14's, end-of-run checks Task 15's. What the real `run-summary.sh write-round` writes is held by `devscene-run-report/tests/test_review_round_command.py`.

### Targets

- `devscene-flow-host/tests/review_complete_drive_run.py` (new)
- `devscene-flow-host/tests/test_user_review_complete_drive.py` (new)

**Work:**

- [ ] **The harness.** `ReviewCompleteRun(ReviewDigestRun)` plants `R5` open and ticks `R5c` unless `r5c_open`. It commits a summary, `PLANTED_SUMMARY`, holding a task-run section and round 1's. It plants a fake `run-summary.sh` beside the wrapper that takes `write-round feat_x`, appends `## User-review round 2` with a fixed outcome line unless the file holds that heading, prints `written:` or `unchanged:` and then the section, and records each call; a marker makes it exit `2` with one `run-summary: ` line. `complete_drive(…, refused=False)` returns the answer, commits, wrapper calls, script calls, log lines, ledger marks and every committed version of the summary; `refused` refuses the drive's first `run-summary` commit. It opens *"The rule this module exists to enforce"* and lists what the fake leaves out.
- [ ] **The ordinary round.** One drive answers `consumed:` then `next: done`, runs the script once, and makes one summary commit holding exactly the summary and the ledger, `R5` open before it and `[x]` in it; the committed text is `PLANTED_SUMMARY` byte for byte followed by round 2's section; each line the script printed after its first is in the log under the prefix. With `r5c_open`, one drive commits the digest, then the section. With no summary at `HEAD`, the file is created and committed.
- [ ] **Again.** A second drive makes no wrapper call naming `run-summary` or `R5`, runs the script no time and leaves the file as committed. A summary that already holds round 2's section at `HEAD`, written by hand, keeps its bytes, and `R5` is ticked alone.
- [ ] **A check that fails.** A committed `phases.docs` that differs from the ledger's recorded one parks: `stopped: park`, `R5` open in `HEAD`, no script call, one question raised by `user_review_run_complete check` naming `phases.docs`, `R5d` and `R5`. Answered with nothing changed it parks again; answered with the configuration put back and committed, the next drive lands the section and answers `next: done` with the pair consumed. An entry reopened while the check's park stands, `R5s` on the committed ledger, is run by its own row on the answered launch, and the round then finishes.
- [ ] **Failures go on.** A script that fails, and a refused summary commit, are each logged under the prefix, `R5` is ticked in its own commit, no question is written, the drive answers `next: done`, the failure is a committed observation, `git status --porcelain` lists no tracked file, and the launch of round 3 (`state/user_reviews/feat_x_review_3.md` planted) does not park on the working tree.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_complete_drive.py` passes. Its header opens *"The rule this file exists to enforce"* and names Tasks 14's and 15's files under *"Deliberately not covered"*.
- Every expected value is a literal, a short sha excepted.
