### Task 10 — Drive a task run through a held push, its park and its resume

**Goal:** prove on the whole command, over the shipped graphs and real commits, that a task run parks at a held push, stays parked until the commits are pushed by hand, and then finishes without repeating work.

**Depends on:** Task 9, and through it Tasks 5 to 8. The behaviour under test: the driver answers `3` with `stopped: park` and one question raised by `held-push`, naming the workflow files, at a drive's start, at a row's start, after a row, at a commit that pushes, and around the end-of-run checks. A flow's own `push_branch` node still parks under its node's name. The drive passes `--hold-workflows` to `commit-on-branch.sh` only while an unpushed commit changes a workflow file.

### Targets

- `devscene-flow-host/tests/held_push_remote.py` (new) — the support module Task 11 also uses
- `devscene-flow-host/tests/test_held_push_drive.py` (new)

**Work:**

- [ ] `held_push_remote.py`, opening *"The rule this module exists to enforce"*: given a planted run copy and its main checkout's scripts directory, make a bare `origin` under `tmp_path`, push the run branch to it and set `refs/remotes/origin/<branch>`, then plant a `push-branch.sh` that does what the real script's header states: with `--hold-workflows` and a send set changing `.github/workflows/`, print the hold line and one path line per file and push nothing; without the flag, print the refusal line naming the files and append to a record file; else push to `origin`. Before judging, it refreshes the remote ref. It wraps the run's fake commit wrapper so that `--push` calls that script and answers `pushed: yes`, `held` or `refused` accordingly, on exit 0 and exit 3. Helpers: `commit_workflow(paths)`, `push_by_hand()`, `remote_tip()`, `refusals()`.
- [ ] Parks, over `observed_run.py`'s `ObservedRun`: a workflow commit already on the branch when the drive starts; one an earlier row left, met at the commit of the statistics, observations, digest and run-complete steps in turn; and one with every ledger entry closed. Each answers `(3, "stopped: park\n…")`, writes one question naming the files, leaves the remote's tip unmoved and `refusals()` empty.
- [ ] Resumes, for each of those parks: `push_by_hand()`, answer, drive again until `next: done`. Assert that the agent sessions started and the commit subjects over both drives equal those of the same run without a workflow commit, but for the workflow commit itself and the clarification digest's text, and that the remote ends at the branch tip.
- [ ] Answered without a push: the next drive writes a second question, runs no agent and moves nothing on the remote. Then a park at a `push_branch` node answered without a push: the drive parks again, the first answer is on the `held:` line, and after `push_by_hand()` and the second answer the walk continues at that node.
- [ ] STOP, the kill switch and PAUSE present with a held push answer `stopped: stop`, `stopped: kill-switch` and `stopped: pause` with no question. With `HARNESS_JOB_MODE=1` the drive exits `2`, writes no question, and `refusals()` names the files.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_held_push_drive.py` passes.
- Every expected value is a literal written from the rules above, never read from the code under test, and the file's docstring opens with *"The rule this file exists to enforce"* and names what it leaves out, the real wrappers among it.

**Deviations from plan:**

- "The commit subjects over both drives equal those of the same run without a workflow commit" does not hold as written. The park adds its observation (Task 7), and the parked drive's end commits it. Each resumed run therefore has one more `chore: Log improvement observations for feat_x`; the test states it as a literal and allows nothing else.
- The driver checks for a held push after every row, so a commit an earlier row left never reaches a later row's commit unless those checks' push calls fail. The support module has two more settings for that, `commit_workflow_after(kind, paths)` and `checks_fail_until(kind)`, and `holding_commits()`, which lists the commit calls that carried `--hold-workflows`.
- At the end of the `push_branch` node case, `consumed:` names the held-push answer alone. The planning row reports an answer as consumed only when a prompt carried it (`planning_run.py`), so the node's own answer is used and not listed.
- **Assumption:** `push_by_hand()` pushes to the remote's path, not to `origin`, so the run copy's remote ref stays stale and each resume also covers the refresh. Reversible: one line of the support module.
