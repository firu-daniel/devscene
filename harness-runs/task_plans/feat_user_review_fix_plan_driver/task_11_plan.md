### Task 11 — Prove fix planning through whole drives

**Goal:** Show, through the real command over the real graphs and the real plugin, that a round's fix plan is written, reviewed, revised, parked and committed as the task prompt asks.

**Depends on:** Task 10, after which `devscene-run-driver --engine user_review` runs the setup row, then the fix-planning row, and prints `next: R3` on a new round. The row narrates `[fixplan-drive] `, raises its parks as `user_review_fix_planning <node>`, and names its plan on a `Fix plan: <index path>` line.

**Where this task stops.** Interruptions, time limits and lost walks are Task 12's, which reuses the support module made here.

### Targets

- `devscene-flow-host/tests/fix_plan_drive_run.py` (new)
- `devscene-flow-host/tests/fake_planning_agent.py`
- `devscene-flow-host/tests/test_user_review_fix_plan_drive.py` (new)

**Work:**

- [ ] `fix_plan_drive_run.py`: a run copy that is a real git repository beside a main checkout, as `test_user_review_setup_drive.py` → `Round` plants one, with the real screen script. Its commit wrapper makes a real commit of the paths and under the subject `unit-commit-lib.sh` → `ucl_artifact` gives each kind, `--flip` included, so the cases read commits and not calls. It drives `main` and returns the answer, the agents started with their prompts, and the commits with their files.
- [ ] `fake_planning_agent.py`: give `user-review-fix-plan-writer` a default answer that writes the index, one finding file and, when the prompt names one, the revision note, at the paths its prompt gives. Existing agents keep theirs.
- [ ] Cases for the normal course:
  - Round 1 passes at once: the commits in order, `R1` ticked by the round's commit and `R2` by the fix plan's, which holds the review file when git did not track it yet; `next: R3`.
  - Parity off starts the architecture reviewer alone; parity on starts both in every round, and one failure sends the writer both files, parity first.
  - A failed round is committed before the writer runs again, and the third round's prompts say `converging`.
  - A review with no valid finding: a plan with no entry, reviewed and committed, then `next: R3`.
  - User-review round 2 writes its own plan, review files and notes, and every file of round 1 is byte-identical after it.
- [ ] Cases for the parks:
  - Questions before any plan: the lessons commit lands first, no reviewer starts, and the answer reaches an initial prompt. Questions during a revision: the answer reaches the feedback prompt, and the round after it is reviewed again.
  - Five failed rounds: one question naming each failed review and its file; the answer starts the limit again, and five more failures park again.
  - A writer's `blocker`, and a reviewer's beside a passing one, each park with the reason.
  - An answered Phase A question present in the same folder is in no prompt and is reported as held or left in place.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_fix_plan_drive.py` passes.
- Every expected subject, prompt line and question is a literal written from the task prompt and the core, never taken from a drive's output.
- Read `git diff devscene-flow-host/tests/fake_planning_agent.py`: it only adds the `user-review-fix-plan-writer` answer and changes no existing agent's answer.

**Deviations from plan:**

- **Assumption:** `Drive.sessions` in `fix_plan_drive_run.py` lists the fix-planning agents and leaves out `prompt-injection-reviewer`, whose sessions belong to the round's start and are asserted by `test_user_review_setup_drive.py`. Reversible: the support module's fake CLI can log them too.
