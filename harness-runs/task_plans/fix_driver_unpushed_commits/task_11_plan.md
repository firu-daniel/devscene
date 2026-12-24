### Task 11 — Drive a user-review round and a docs catalog run through a held push

**Goal:** prove the same park and resume on the other two engines, whose rows, records and answer handling differ from a task run's.

**Depends on:** Task 10, which provides `tests/held_push_remote.py`: a bare `origin`, a planted `push-branch.sh` that holds, refuses or pushes as the real one states, the commit wrapper's `--push` wired to it, and `commit_workflow(paths)`, `push_by_hand()`, `remote_tip()` and `refusals()`. The behaviour under test is Tasks 5 to 9's: the driver answers `3` with `stopped: park` and one question raised by `held-push`, holds every answered question it did not use on a `held:` line, and continues where it stopped once the commits are on the remote.

**What differs here.** A round opens some rows with `publish_landed` alone and never restores the run copy there. A docs catalog run keeps no ledger, discards its saved walk at each launch and finds its next step from the committed checklist.

### Targets

- `devscene-flow-host/tests/test_held_push_round_drive.py` (new)
- `devscene-flow-host/tests/test_held_push_docs_drive.py` (new)
- `devscene-flow-host/tests/fix_plan_drive_run.py`

**Work:**

- [ ] `fix_plan_drive_run.py`: its fake commit wrapper refuses an argument it does not know, so accept `--hold-workflows` after `--push` and note it in the module's docstring. No existing case passes it.
- [ ] Round, parks and resumes, over `review_complete_drive_run.py`'s run: held at the drive's start with fixes still open; held at the commit of the statistics, observations, digest and round-complete steps; held with every ledger entry closed, `R5` included. After `push_by_hand()` and the answer the round reaches `next: done` with one commit per closing step and no agent session run twice.
- [ ] Round, answers: a question of another row, answered and not yet used when the drive parks at the held push, is on the `held:` line, stays at the top level, and is used by the next drive. Archive the pairs the driver did not hold, as the watcher does, between the drives.
- [ ] Docs, over `docs_catalog_drive_run.py`'s run: held at the commit of the first of two entries parks there with the second not started; after the hand push and the answer the second is written, and the first is neither written nor reviewed again; held at the `INDEX` and at the run summary section's commit; and held with every box ticked and committed.
- [ ] On both engines: answered without a push parks again with nothing pushed, STOP answers `stopped: stop` with no question, `HARNESS_JOB_MODE=1` exits `2` with `refusals()` naming the files, and a run with no workflow commit never passes `--hold-workflows` to the commit wrapper.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_held_push_round_drive.py` and the same for `tests/test_held_push_docs_drive.py` pass.
- Each park case asserts the remote's tip and an empty `refusals()`, not the answer alone.

**Deviations from plan:**

- "One commit per closing step" holds for each step's own work, with two kinds of commit beside it. The setup row screens every answer and commits `chore: Flow progress R0 for feat_x` for each, and the observation of those screens is committed too. The round suite states both as literals. After a park at the observations step's own commit, the resumed drive enters that step again at its commit node, so the screen's observation lands there and not at the drive's end.
- `fix_plan_drive_run.py` has one more change: `Commit.questions` is `0` for a commit its wrapper did not make. Without it, a workflow commit made during a drive, which `commit_workflow_after` makes, is a `KeyError` in every round drive.
- **Assumption:** "Fixes still open" is planted by opening the landed fix of `review_complete_drive_run.py`'s round 2 again, with `R3` and `RG`, inside the round suite. Reversible: one helper of the test file.
