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

**Deviations from plan:**

- No behaviour a case checks was found missing from Tasks 1–11, so no fault is reported against another task.
- `ReviewGatesRun` adds `init`'s `state/test_run_logs/*` ignore rule (`cli/src/generators/repoRoot.ts` → `CONTENTS_IGNORED_DIRS`), which `fix_item_drive_run.py` → `_IGNORED` leaves out. Without it the fixture's untracked `review_1_round_1.verdict` was swept into the first test fix's `review_item` commit by `ucl_stage_set`. This is a gap in the fixture, not in the product: an adopter's `init` ignores that directory's contents.
- `fix_item_drive_run.py`'s `review_item` wrapper writes no commit body (its header: *"The commit's body line … the `cli` suite's"*). The already-passing case needs `mark Finding <K> already passing — <cause>`, so `ReviewGatesRun` patches that wrapper (`_BODY_RECORD`) to add the body record with the real `ucl_record_cause` and `ucl_body_record`, the way `commit-on-branch.sh` does. The patch is anchored on two literals, and an assertion fails if either anchor drifts.
- The existing fail case, `test_a_fail_commits_the_gated_plan_pushes_and_hands_off_at_rg_then_runs_nothing`, is now `test_a_fail_commits_the_gated_plan_then_makes_its_fix_before_the_next_gate_round`. Its second drive ("the next launch runs nothing") is dropped: once the fix and gate round 2's `pass` land, `RG` is ticked, so a second drive would go on to `R5`'s row and has nothing of this row left to check.
- The existing round-cap case now runs after a fix: gate rounds 1–3 are complete, gate round 4's plan is open, its fix lands, and gate round 5 then fails. This replaces the run-arm version rather than sitting beside it.
- `test_the_done_summary_figures_count_this_rounds_indices_alone` became `…_count_this_rounds_gate_rounds_and_landed_fixes_alone`. It drives round 2 from a `fail` through two fixes to a `pass`, with round 1's complete index and a complete task-run index planted beside it. The old version hand-committed the engine session's fix, and the driver now makes that fix itself.
- `tests/test_user_review_run_gates_interruptions.py` imports `review_gates_drive_run.py` but was neither created nor edited here, so it was not run (`unit_loop_core.md` → `## The test-run rule` point 1). It is deferred to the Run gates phase, where `commands.test` runs it.
- **Assumption:** the task-run isolation case plants a task run's review file under `state/test_fix_point_reviews/feat_x_task_round_1/item_1/`. `host/fix_loop.py` → `gate_fix_row` gives a task run's fixes no findings folder, so no rule fixes that path. Moving it is a one-line change to `_TASK_REVIEW`.
