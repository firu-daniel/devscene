### Task 14 — Bring the shipped texts and the corpus suites in line

**Goal:** Correct the texts `init` ships that say that the session of a task run fixes a failed round's findings, and free five suites from the instruction file that Task 18 deletes.

**Depends on:** Task 1, which added the new graph's name to `cli/templates/scripts/README.md`; Tasks 7 and 9: a task run typed in a terminal is driven to its end with no hand-over, its calls print no `findings:` line and no `next:` line, and a user-review round is still handed over at `R4`.

### Targets

- `cli/templates/scripts/flow-walker.sh` (comments only) and `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/scratch/README.md`, `cli/templates/state-dir/qa_reviews/README.md`
- `cli/test/workflow-park-point-corpus.test.mjs`, `cli/test/run-gates-park-answer.test.mjs`, `cli/test/review-questions-park.test.mjs`, `cli/test/gate-launcher-entry-points.test.mjs`, `cli/test/commit-step-calls.test.mjs`

**Work:**

- [ ] `flow-walker.sh`: in the `USAGE` paragraph on a task run and in the description of `action: done`, say that a task run goes through its interactive tests and their fixes to its end, and that `next:` names `R4` of a user-review round alone. `scripts/README.md`: the same in each passage that has the session fix a round's findings and issue `run` again.
- [ ] The state-directory READMEs: a round's merged list in `qa_reviews` is read by the flow host in a delivery run typed in a terminal, and by the session in every other flow. The session of such a delivery run flips and fixes nothing, and writes no notes. `<state_dir>/scratch/session_observations/<branch>.md` is there only when a session of an earlier version made such fixes; the run still takes it over and removes it. What they say of a hands-on-review round stays.
- [ ] `workflow-park-point-corpus.test.mjs`: point `AUTONOMOUS_INSTRUCTIONS` at `plugin/instructions/task_plan_writing_instructions_autonomous.md`, which holds the section heading and the blocker's prefix, and take that file out of the case for the implementer paragraph's label, which it does not cite.
- [ ] `run-gates-park-answer.test.mjs`: drop the task fork from cases (d) and (g), with the helpers and the planted cases only it used, and say in the header that no session of a task run reads a fork. The user-review fork's checks stay.
- [ ] `review-questions-park.test.mjs`, `gate-launcher-entry-points.test.mjs` and `commit-step-calls.test.mjs`: drop the task fork from the files they read, and correct each header that names it. Every other file they read stays.

**Verification:**

- The five suites pass while `plugin/instructions/plan_orchestration_instructions_autonomous.md` still exists.
- `git grep -ln "plan_orchestration_instructions_autonomous" -- cli/test` names no suite that reads the file.

**Deviations from plan:**

- `cli/templates/scripts/README.md` also names the fixes' graph in the order in which `run` and `returned` walk a task run's graphs, a passage the plan does not list; it said "all of the task run's graphs" and left that one out.
- The "Red once" note of `commit-step-calls.test.mjs` recorded a mutation of the task fork, which the suite no longer reads. The mutation was redone on `user_review_fixes_instructions_autonomous.md`, case (c) failed as the note now records, and the file was restored.
