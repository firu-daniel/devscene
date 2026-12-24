### Task 5 — Carry both Run gates rows to their end with the sandbox off

**Goal:** With the sandbox turned off, a task run and a user-review round each go through every gate round, the test fix plan, the test fixes, the next gate round and the park at the round cap on the driver.

**Depends on:** Task 4. Its contract: `run_gate_round` (`host/gate_round.py`) returns `pass`, `fail` or `interrupted` only. On the launcher's `in-session` it runs the run copy's `run-test-suite.sh` itself and narrates `UNSANDBOXED_LINE`. `tests/fake_launcher.py` → `plant_suite` plants a scripted `run-test-suite.sh` in the run copy, and `in_session()` is still the launcher step that leads to it.

**What this task does not do.** `RunGatesOutcome` and `RowOutcome` keep their `next_entry` field until Task 13 removes it; the two rows simply stop setting it. The suites that used an `in-session` answer only as a place to stop are Task 6's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_gates_run.py`
- `devscene-flow-host/tests/review_gates_drive_run.py`
- `devscene-flow-host/tests/test_run_gates_run.py`
- `devscene-flow-host/tests/test_run_gates_drive.py`
- `devscene-flow-host/tests/test_review_gates_exits.py`
- `devscene-flow-host/tests/test_review_gates_run.py`
- `devscene-flow-host/tests/test_user_review_run_gates_drive.py`
- `devscene-flow-host/tests/test_user_review_run_gates_interruptions.py`

**Work:**

- [ ] `run_gates_run.py` → `_act`: an `End` is `RunGatesOutcome("handed_off", consumed)`, with no ledger read. Remove `HAND_OFF_LINE` and what only it used. An `End` with `G` still open cannot be reached by the graph; the engine's own check (`host/engine_run.py` → `_ended_fault`) reports it, so add no second one.
- [ ] `review_gates_exits.py` → `act_on_review_gates_exit`: return the `StopKind` alone, an `End` being `"handed_off"`; remove `HAND_OFF_LINE` and the ledger read. `review_gates_run.py` returns `RowOutcome(kind, consumed)`. Bring the three module docstrings into line, including `run_gates_run.py`'s *"as they do when an engine session launches the round"*.
- [ ] `review_gates_drive_run.py`: let a run plant the scripted suite beside the launcher, in the scripts directory its configuration names, so a case can script `in-session` launches with the suite's own verdicts.
- [ ] Task-run cases: with every launch answering `in-session`, one drive goes fail, test fix plan, fix, next gate round, pass, `G` ticked; a fail at the round cap parks as `round_cap` with its log named; a suite that refuses parks at `gates`, and the answered park starts the round again; a drive stopped during the round resumes on the live round, and on a finished one takes its verdict with no second start.
- [ ] Round cases: the same four through `devscene-run-driver`'s `main`, on `RG`. Replace the cases that asserted a hand-off at `G` or `RG`; where a case used `in-session` only to stop after an earlier step, script a pass instead and assert what follows.

**Verification:**

- The suites named under Targets pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`, except where a case still ends at the docs entry `R5d`, which is unchanged by this task.
- With a launcher that refuses, both rows park with the launcher's message and the planted suite's record is empty.
- `grep -rn 'HAND_OFF_LINE' devscene-flow-host/src devscene-flow-host/tests` prints nothing.

**Deviations from plan:**

- `tests/test_user_review_run_gates_drive.py` and `tests/test_user_review_run_gates_interruptions.py` do not pass whole. Every failing case is one this task left unchanged that expects `next: R5d`; each drive exits `2` instead. One was read in full: `run-driver: the graph names function 'settle_docs_phase_off', which the function host does not provide`. The others show the same truncated answer. Task 1 put that function in the graph and Task 9 adds it to the host. The same cases failed before the test edits. What those cases assert after the hand-off line is unverified until Task 9.
- **Assumption:** the round cases this task adds or rewrites close every entry after `RG` through a new `ReviewGatesRun.close_after_gates`, so a pass ends at `next: done` and they run to their end before Task 9; reversible, since it is a planted ledger.
- `tests/fake_launcher.py`, not a target, gained `finish_once_joined`, which ends a live round only after the driver has read it as live. Both rows' suites use it, and it keeps the resume cases free of a timed wait.
- On a finished round the suite script is asked a second time and answers its kept verdict, as `host/gate_round.py` → `_start_suite` does; "no second start" is asserted as the verdict file left unwritten, not as an empty suite record.
- `test_an_unreadable_walk_restarts_at_resolve_and_writes_no_committed_plan_again` stops its first drive with a PAUSE rather than a scripted pass: it needs `RG` still open for the second drive.
- `host/engine_run.py`'s docstring still says a Run gates row can end with its entry open on an `in-session` gate round, which is no longer true. It is not a target here.
