### Task 11 — Prove a round's Run gates through whole drives

**Goal:** Show, through `devscene-run-driver` drives of a planted headless round with the agents and the gate launcher stubbed, that the driver runs the round's gates up to its test fixes, hands off where it should, parks where it should, and keeps every artifact the round's own.

**Depends on:** Task 10, after which the `user_review` engine's table ends with the row `user_review_run_gates` (prefix `[roundgates-drive] `), resolved by `RG`, and the drive prints `next: <entry>` on a hand-off. The behaviour each case checks is Tasks 4 to 8's: gate key `review_<n>`, `RG` ticked only on a `pass` verdict, parks raised as `user_review_run_gates <node>` with the line `Run gates: user-review round <n>`, and the not-fixable park naming `RG`.

**Where this task stops.** It adds tests only. Interruptions are Task 12's.

### Targets

- `devscene-flow-host/tests/review_gates_drive_run.py` (new)
- `devscene-flow-host/tests/test_user_review_run_gates_drive.py` (new)

**Work:**

- [ ] `review_gates_drive_run.py`, a test-support module opening *"The rule this module exists to enforce"*: plant a round whose ledger has `R1`–`R3` and `RU` resolved and `RG` open, as `tests/ui_test_plan_drive_run.py` plants one with `RU` open, plant `tests/fake_launcher.py` and `tests/fake_claude.py` scenarios under `tmp_path`, run one drive, and return its stdout, the ledger, the commits and the clarification folder. `PD_GATE_POLL_SECS` and `PD_BACKOFF_SECS` are `0`.
- [ ] Pass and fail: a `pass` on round 1 ticks `RG` in its own `chore: Flow progress RG for <branch>` commit, pushes, and prints `next: R5`, with no writer dispatched; a `fail` dispatches the writer and the architecture gate, commits `test_fix_plans/<branch>_review_<n>_round_1.md` with its review folder, pushes, and prints `next: RG` with `RG` open and the plan's entries `[ ]`; the next launch of that state runs no gate and no writer and prints `next: RG` again.
- [ ] Parks: a writer returning `fixable` `0` commits the plan, then parks naming the index and `RG`; answering it relaunches the writer in answer mode with that pair in its `Park answer:` clause and archives it only after the revision's commit; a `fail` on round 5 parks, naming every round's log; `in-session` from the launcher prints `next: RG` with no gate run.
- [ ] Isolation: a task run's `task_round_1` lane, index and open `task_run_gates` park on the same branch are neither read nor changed; an earlier round's open park of this flow does not hold the round; a round 2 starts at gate round 1; an answered pair the engine session raised in Phase G stays at the top level and is reported held on a park.
- [ ] The Done summary's figures, counted off the tree as `plan_orchestration_instructions_core.md` → `### D.2 Done summary` counts them: after a fail, a hand-off and a planted landed fix, the count of complete `review_<n>` indices plus 1 and their `[x]` entries give this round's gate round and fixes, and a task run's index beside them adds nothing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_run_gates_drive.py` passes.
- No case asserts a duration; its only waits are bounded waits on a file.
- **Deviations from plan:**
  - **Assumption:** "`RU` resolved" is planted as `RU` `[-]` with `phases.qa` off, as `tests/fix_item_drive_run.py` seeds it, so the UI-test plan row resolves without a writer. This can be undone: a `qa=True` plant with `RU` `[x]` changes only the support module.
  - **Assumption:** the driver never archives a pair itself; the watcher archives one from the command's `consumed:` line (`host/review_gates_run.py` → *"Deliberately not covered"*). So "archives it only after the revision's commit" is shown by `consumed: 1` in the drive whose revision commit landed with the pair still on disk (`Commit.questions == 1`). An added case also shows `held: 1` and no `consumed:` when the answer-mode writer asks instead. This can be undone: it is tests only.
