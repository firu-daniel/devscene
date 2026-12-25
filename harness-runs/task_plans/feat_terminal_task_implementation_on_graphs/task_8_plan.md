### Task 8 — Carry the planning suites on to the implemented plan

**Goal:** The shared planted task run can implement a plan on both routes, and the three suites that end at the committed plan hold again now that a typed run goes on to `A`.

**Depends on:** Task 7. A typed run ends in `action: done` once `A` is ticked, its `next:` the first open entry after `A`. Task 1's `--leave-out <file>` is a NUL-separated list under the state directory that `ucl_stage_set` takes as its eighth argument.

### Targets

- `devscene-flow-host/tests/task_planning_run.py`
- `devscene-flow-host/tests/test_terminal_task_agreement.py`
- `devscene-flow-host/tests/test_terminal_task_interruptions.py`
- `devscene-flow-host/tests/test_terminal_task_users_changes.py`

**Work:**

- [ ] `task_planning_run.py`, the plan: `writes_plan` can be given its readiness entries. By default it writes one entry already `[x]`, so that both routes close `A` with no implementer, and the three suites stay about planning. The configuration gains two layers.
- [ ] The stub commit wrapper answers `--unit task` through the real library's functions: the stage set with `--leave-out`, the tick, `--require-work` with exit `5`, the subject and the return block. `kill_at_commit` takes a task's number as it takes a round's.
- [ ] The `STOP` file that ends a headless drive is written once `A` is ticked, not `P3`, so both routes are compared at the same place. An implementer's scripted answer can write, change and delete files anywhere in the checkout.
- [ ] The restore script can be the real `restore-run-copy.sh`'s effect: on request the fake puts every file outside the state directory back to `HEAD` and removes the untracked ones.
- [ ] The three suites: every typed run's end is `done` with the first entry after `A`, the ledger marks gain `A`, and the commit list ends in `chore: Flow progress A for feat_x`. No other expectation changes.

**Verification:**

- The three suites pass, each with the cases it had.
- `git diff` of the three suites touches the end of a run alone: its next entry, its ledger marks, its last commit.

**Deviations from plan:**

- The three suites also change the story index's expected text, which ends in `CLOSED_LIST` from `task_planning_run.py`. The plan's default readiness entry is part of that file, and the suites compare the whole file. Their docstrings say where a run ends now and that no task is left to implement.
- In `test_terminal_task_interruptions.py` the commit list does not always end in `chore: Flow progress A for feat_x`. Where a headless drive takes over a session after the writer's last return, `chore: Record run reports for feat_x` follows it. The drive's rows add nothing to the reports the session left uncommitted, so `run_driver.py` commits them when the drive ends, which is now after `A`.
- Three support modules outside the targets changed, because neither stand-in could delete a file: `fake_planning_agent.py` takes `deletes`, `ScriptedAnswer` in `docs_catalog_drive_run.py` has `deletes`, and `terminal_docs_run.py` removes those files. Each defaults to none.
- The stub wrapper also writes the body record of a task that was not implemented, through `ucl_record_cause` and `ucl_body_record`. The plan names the subject and the return block only.
- No committed case drives an open task, a deletion, `--leave-out`, exit `5`, a kill at a task's commit or the restoring fake; Tasks 9 to 11 do. A throwaway probe, run with `bash scripts/python-service.sh --package devscene-flow-host probe <file>`, drove three open tasks on both routes and found equal prompts, commits and files. It also showed a user's staged and untracked files left out, a restore of 3 tracked and 1 untracked files, and kills before and after Task 1's commit on both routes.
