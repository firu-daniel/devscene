### Task 7 — Leave the run's own leftovers out of the end-of-run question

**Goal:** In a typed run an end-of-run fix is not held up by a file the run itself left uncommitted.

**Why it is needed.** The closing steps are best-effort. A refused commit can leave a new statistics file, digest, summary or observations file on disk. A refused commit of the run reports leaves a new `<state_dir>/run_summaries/<branch>_reports.json` there too (`host/run_reports.py` → `commit_run_reports`: "an untracked record stays"). With `users_checkout` set, the end-of-run step counts every uncommitted file as the user's, so it would ask the user to commit a file they never touched, where a headless run goes on.

**Depends on:**

- Task 4: `runs_closing_changes(repo_root, state_dir, branch, *, main_repo, home, observations, graphs)` in `host/closing_files.py` names the changed closing files that are the run's own, and the run reports record while its bytes have the digest noted for it. The module's record of digests has `note(rel)` and `forget(rel)`. Nothing notes the reports record yet.
- Task 2, which also changes `host/node_sessions.py`.

**Where this task stops.** Task 8 passes the paths in. A docs catalog run passes none, and behaves as before.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`
- `devscene-flow-host/src/devscene_flow_host/host/drive_end.py`
- `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py`
- `devscene-flow-host/tests/test_end_of_run_step.py`
- `devscene-flow-host/tests/test_drive_end.py`
- `devscene-flow-host/tests/test_node_sessions.py`

**Work:**

- [ ] `EndOfRunRequest.own_changes: Callable[[], tuple[str, ...]] | None = None`, read only with `users_checkout`, and only when a first fix is due. The paths it answers are left out of the user's changes. An error of it leaves none out, so the run asks.
- [ ] Such a file is recorded with the tree before the first fix, as in a headless run. So a fix that does not touch it leaves it uncommitted, and one that changes it has it committed with the fixes.
- [ ] `end_drive` takes the same argument and passes it on. Both docstrings state the rule.
- [ ] `node_sessions.py` → `NodeSessions._record_report`, the one place both routes add a report: after `record_report` it notes the digest of the reports record. It does so only when the bytes the report was added to were the run's own: what `HEAD` holds, its absence included, or bytes with the noted digest. Otherwise it forgets the digest, so a user's edit that a report was added to is still asked about.
- [ ] A failure to check, note or forget changes nothing else: the report stays recorded, nothing is narrated, and at worst the run asks. A headless run gains only this entry in a file git ignores; its reports, commits and narration stay as they are.

**Verification:**

- `test_end_of_run_step.py`: a run's leftover alone lets the fix start and stays uncommitted; a leftover the fix rewrites is in the fix's commit; a leftover beside a user's change parks, and the question names the user's file alone; without the argument the older cases are unchanged.
- The same file, with `own_changes` over the real `runs_closing_changes`: a reports record whose commit was refused, untracked at `HEAD`, does not hold up a due fix; the same record with a user's edit parks, and the question names it.
- `test_drive_end.py`: the argument reaches the step, and a call without it behaves as before.
- `test_node_sessions.py`: one report and then a second leave the digest of the file on disk noted; a report added over a user's edit leaves none; a store that cannot be written changes neither the reports record nor the narration.
