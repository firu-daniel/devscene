### Task 12 — Prove a round's test fixes through whole drives

**Goal:** Show, through whole drives of the run driver, that a round's open test fixes are made, reviewed, committed and pushed by the driver before the next gate round. Show that its parks and answers reach the right fix, and that nothing of a task run or of another round is read or changed.

**Depends on:**

- Task 9: the round's Run gates row makes and reviews the fixes.
- Task 10: the engine hands the row `fix_unfinished`.
- Tasks 3 and 5: a fix is named `Finding <K> of gate round <j> of user-review round <n>` in its park, and every park opens with `Run gates: user-review round <n>`.
- Task 1: review files go under `<state_dir>/test_fix_point_reviews/<branch>_review_<n>_round_<j>/item_<N>/`.

**Where this layer stops.** Tests and their drive helper only. A behaviour a case finds missing is a fault of the task that owns it, reported in this task's deviations, not built here. Interruptions are Task 13's, which imports the helper this task extends.

### Targets

- `devscene-flow-host/tests/review_gates_drive_run.py`
- `devscene-flow-host/tests/test_user_review_run_gates_drive.py`

**Work:**

- [ ] `review_gates_drive_run.py`: let a drive script `layer-implementer` and `layer-reviewer` as `fix_item_drive_run.py`'s round fixes script them. That covers an implementer that edits a planted source file and returns `implemented`, `already_passing` with an `## Already passing` section, or `blocker`, and a reviewer that saves `review_<i>.md` in the item folder it is handed and returns `PASS` or `FAIL`. Let `plant_round` also plant a committed test fix plan of round `j` with open entries. Update the header for each new argument.
- [ ] Update the suite's existing cases that expect a hand-off at `RG` on G.0's `fix` arm: each now expects the fixes made, then the next gate round. A case planting `in_session()` still hands off at `RG`.
- [ ] New cases — the fixes and the next gate round:
  - Two open findings are each implemented, reviewed and committed with their review files and their readiness tick, then pushed. The next gate round runs; a `pass` ticks `RG`, the drive hands off at `R5`, and no gate round runs twice.
  - A `FAIL` review sends the fix back with the review's `findings_file` in the implementer's prompt.
  - A fix found already passing commits with the body line `mark Finding <K> already passing — <cause>` and no change outside the state directory.
  - A `fail` after the fixes writes round 2's test fix plan. A `fail` at the round cap parks as today, naming every gate round's log.
- [ ] New cases — parks and their answers:
  - A layer's fifth failed review parks the round. The question opens with the round's line and names the fix and its latest review file. Its answer reaches that fix's next implementer prompt, and the next drive counts the layer's failed reviews from zero.
  - An implementer `blocker` parks with its reason, and the answer reaches that fix's next attempt.
- [ ] New cases — isolation:
  - A task run's test fix plan, its review files and its answered park on the same branch are neither read nor changed.
  - Round 1's answered park for `Finding 1 of gate round 1 of user-review round 1` is not delivered to round 2's Finding 1.
  - `done_summary_figures` for `review_<n>` counts this round's gate rounds and landed fixes only.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_run_gates_drive.py` passes.
- After every case, each commit carrying a test fix also carries that fix's readiness tick and its review folder, and no commit touches `test_fix_plans/<branch>_task_round_*`.
