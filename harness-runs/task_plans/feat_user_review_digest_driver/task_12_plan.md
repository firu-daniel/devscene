### Task 12 — Drive a round's clarification digest end to end, with stubbed agents

**Goal:** Show through whole `devscene-run-driver --engine user_review` drives that a round's digest is written, committed with `R5c` ticked in one commit and handed off at `R5`, that every earlier block keeps its bytes, and that no failure stops the round.

**Depends on:**

- Task 10: `ReviewObservationsRun(tmp_path, monkeypatch, *fixes, docs_mark="-", r5s_open=False, digest_mark="x")` in `tests/review_observations_drive_run.py`, whose round 2 is active, `R5o` open and `RG`, `R5s` ticked; its `observations_drive(writer=…, refused=…)`; and from its bases `tick`, `write`, `commit`, `read`, `questions`, `marks`, `machine_paths` and `home`.
- Task 11: the row `user_review_clarification_digest`, owning `R5c`, narrating `[rounddigest-drive] `, last in the table. It makes the call `--artifact clarification-digest --flip R5c --push`, subject `chore: Record clarification digest for feat_x`, or `--artifact ledger-flip --entry R5c --push`, subject `chore: Flow progress R5c for feat_x`.
- Task 7: a failed write or commit adds a `silent-failure` observation and leaves no modified or staged digest.

**The driver's block.** As `tests/test_clarification_digest_drive.py` → `_quoted` and `_block` write it, over the state directory `state`. A suite writes its own copy of those literals.

**Where this task stops.** Stops, pauses, kills, budgets and lost drives are Task 13's.

### Targets

- `devscene-flow-host/tests/review_digest_drive_run.py` (new)
- `devscene-flow-host/tests/test_user_review_digest_drive.py` (new)

**Work:**

- [ ] **The harness.** `ReviewDigestRun(ReviewObservationsRun)` plants `R5c` open and ticks `R5o` unless `r5o_open`. Before the drive it commits a digest, `PLANTED_DIGEST`, holding a task run's driver block for question 1 and an engine session's block for question 2 with its ` — ` heading and **carries beyond this branch** line. `clarify(files)` writes question and answer files under `state/clarifications/feat_x/`, `answered/` included. `digest_drive(…, refused=False)` returns the answer, commits, wrapper calls, log lines, ledger marks and every committed version of the digest; `refused` refuses the drive's first `clarification-digest` commit. It opens *"The rule this module exists to enforce"*.

  **Its commit wrapper.** The inherited fake wrapper (`tests/fix_plan_drive_run.py` → `_WRAPPER`) ends in a plain `git commit`, which also commits whatever the index already held; the shipped `cli/templates/scripts/commit-on-branch.sh` commits only its call's own paths. So `ReviewDigestRun` puts a layer in front of the inherited `commit-on-branch.sh`, by the rename and `exec` `ReviewStatisticsRun.__init__` uses for its call log: it runs `git -C "$2" reset --quiet`, `$2` being the run copy after `--repo`, then hands on every argument unchanged. The reset changes no working file, and `exec` keeps the driver the parent a kill is sent to. The module's docstring states that each call commits only its own paths, why, and the one difference left: the shipped wrapper leaves other staged paths staged, this layer unstages them. `fix_plan_drive_run.py` and the other suites stay as they are.
- [ ] **The ordinary round.** Question 1 and 2 files are on disk with other text than their blocks; question 3 is archived with its answer, question 4 top-level with its answer, question 5 has none. One drive answers `next: R5`, makes one digest commit holding exactly the digest and the ledger, `R5c` open before it and `[x]` in it, and the committed text is `PLANTED_DIGEST` byte for byte followed by the blocks of 3, 4 and 5. With `r5o_open` one drive commits the observations, then the digest.
- [ ] **Nothing to add, and again.** With no question that lacks a block, no digest commit, `R5c` ticked alone, `next: R5`; the same with no digest and no question at all, no file being created. A second drive after the ordinary one makes no call naming `R5c` or the digest and leaves the file as committed.
- [ ] **Failures go on.** A refused digest commit, and a digest directory that cannot be written (skipped for root), are each logged under the prefix, `R5c` is ticked in its own commit, no question is written, the drive answers `next: R5`, the failure is a committed observation, and a further drive does not park.
- [ ] **No machine path.** Question and answer texts naming the run copy, the main checkout, `HOME` and another absolute path of this machine reach no committed version of the digest: none of `machine_paths()` is in any.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_digest_drive.py` passes. Its header opens *"The rule this file exists to enforce"* and names Task 13's file and the block's own suite, `tests/test_clarification_digest.py`, under *"Deliberately not covered"*.
- Every expected value is a literal, a short sha excepted.
