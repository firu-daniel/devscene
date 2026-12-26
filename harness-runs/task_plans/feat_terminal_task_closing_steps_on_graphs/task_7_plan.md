### Task 7 — Leave the run's own leftovers out of the end-of-run question

**Goal:** In a typed run an end-of-run fix is not held up by a file the run itself left uncommitted.

**Why it is needed.** The closing steps are best-effort. A refused commit can leave a new statistics file, digest, summary or observations file on disk. With `users_checkout` set, the end-of-run step counts every uncommitted file as the user's, so it would ask the user to commit a file they never touched, where a headless run goes on.

**Depends on:** Task 4: `runs_closing_changes(repo_root, state_dir, branch, *, observations, graphs)` names the changed closing files that are the run's own.

**Where this task stops.** Task 8 passes the paths in. A docs catalog run passes none, and behaves as before.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`
- `devscene-flow-host/src/devscene_flow_host/host/drive_end.py`
- `devscene-flow-host/tests/test_end_of_run_step.py`
- `devscene-flow-host/tests/test_drive_end.py`

**Work:**

- [ ] `EndOfRunRequest.own_changes: Callable[[], tuple[str, ...]] | None = None`, read only with `users_checkout`, and only when a first fix is due. The paths it answers are left out of the user's changes. An error of it leaves none out, so the run asks.
- [ ] Such a file is recorded with the tree before the first fix, as in a headless run. So a fix that does not touch it leaves it uncommitted, and one that changes it has it committed with the fixes.
- [ ] `end_drive` takes the same argument and passes it on. Both docstrings state the rule.

**Verification:**

- `test_end_of_run_step.py`: a run's leftover alone lets the fix start and stays uncommitted; a leftover the fix rewrites is in the fix's commit; a leftover beside a user's change parks, and the question names the user's file alone; without the argument the older cases are unchanged.
- `test_drive_end.py`: the argument reaches the step, and a call without it behaves as before.
