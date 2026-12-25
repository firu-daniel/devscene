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
