### Task 10 — Carry the planted task run on to the gates

**Goal:** The planted run that the end-to-end suites share can take a task run through its gates on both routes, and the suites written for the earlier parts of the run end where they did.

**Depends on:** Task 9: with `E` open a typed run ends in `next: E`; with it skipped the same call goes on to the gates; a running round prints `action: wait` and `waiting_for:`, and its `then:` is a `returned` command.

**Where this task stops.** It gives the support code and keeps the older suites green. Tasks 11, 12 and 13 write the new cases.

### Targets

- `devscene-flow-host/tests/task_planning_run.py`
- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/fake_launcher.py`
- `devscene-flow-host/tests/test_task_planning_run.py`
- the suites `devscene-flow-host/tests/test_terminal_task_agreement.py`, `test_terminal_task_interruptions.py`, `test_terminal_task_users_changes.py`, `test_terminal_implementation_agreement.py`, `test_terminal_implementation_interruptions.py`, `test_terminal_implementation_users_changes.py`, `test_terminal_reviews_agreement.py`, `test_terminal_reviews_interruptions.py` and `test_terminal_reviews_users_changes.py`, only where a run's end changed

**Work:**

- [ ] Plant both gate scripts: the main checkout's launcher, answering `in-session` for a headless drive, and the run copy's `run-test-suite.sh`, both through `fake_launcher.py`. A script of verdicts gives each round `pass`, `fail`, a refusal, or a round that stays `pending` until the test ends it. As the real script does, the planted suite writes the lane's `<label>.commit` only when nothing outside the state directory is uncommitted at the round's start and finish, and answers a finished verdict without a run only over a clean tree with that file there. Each start is counted by label, so a case can assert that a round started once.
- [ ] The commit wrapper takes `--unit review_plan_file` and `--unit review_item` over a test fix plan, with paths and subjects from the real `unit-commit-lib.sh`, and `kill_at_commit` takes a fix by round and number.
- [ ] Answers for the writer (`fixable` findings, `0`, questions, a blocker), the reviewer in plan mode and a finding's implementer; `commit_reviews`, which plants a branch with every entry up to `C2f` ticked; and `drive(until="G")`.
- [ ] The stand-in session acts on `action: wait` by running `then:`, and can be cut while a round runs. It can play the interactive tests: it ticks `E`, commits, and issues `run` again.
- [ ] The older suites: a run that ended with `next: G` now stops before the gates by the smallest change, a `STOP` once `C2f` is committed or `E` left open. No expected prompt, commit or file of theirs changes.

**Verification:**

- `test_task_planning_run.py`: the wrapper's two new forms against the real library; a start counted once; a round over an uncommitted file that leaves a verdict and no `.commit`; a pending round ended by the test; a kill before the tick, after it and after the commit of a fix.
- Each older suite this task edits passes, run one file at a time. A case whose expectation moved for any reason but the run's end is reported as a deviation.

**Deviations from plan:**

- Of the older suites only the three `test_terminal_reviews_*` ones were edited. The task and implementation suites end at the first reviewer's hand-out, so their end did not change.
- Not run here, deferred to the Run gates phase: the six `test_terminal_task_*` and `test_terminal_implementation_*` suites and the other suites over `fake_launcher.py`, `test_gate_round.py` among them. This unit edited the support code they share but not the files themselves. That they still pass rests on reading and on the whole-tree typecheck.
- `test_terminal_reviews_agreement.py` and `test_terminal_reviews_interruptions.py` stop by a `STOP` once `C2f` is committed. `test_terminal_reviews_users_changes.py` leaves `E` open, because a prompt edited during the last fix is screened at a hand-over and not at a `STOP`. Its case with a headless drive uses a `STOP`, because a headless drive skips an open `E`.
- `test_a_finished_run_started_again_leaves_a_later_steps_files_alone` now ends in `next: E`: with `G` open and `E` skipped, the command typed again would start a gate round.
- The planted `.gitignore` also ignores `state/test_run_logs/`, and the planted run copy's `.git/info/exclude` its gate script.
- **Assumption:** a refused start is not counted as a start, since no round began; reversible, in `fake_launcher.py` alone.
- **Assumption:** `runs_on(kills_driver=True)` was added so that Task 12 can leave a round running behind a killed headless driver; reversible, as nothing but the tests uses it.
