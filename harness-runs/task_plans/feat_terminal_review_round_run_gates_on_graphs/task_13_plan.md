### Task 13 — Bring the shipped texts and one check in line

**Goal:** What `init` ships says who runs the gates of a user-review round typed in a terminal, and the check on the round's instruction file accepts one whose session no longer runs them.

**Depends on:** Task 6. The facts to state:

- `run` and `returned` with `--engine user_review` drive a round's start, fix planning, fixes, UI-test plan update and gates, up to the tick of `RG`.
- They hand the round to the session twice: at `R4`, when it is open, for the interactive tests, after which the session ticks `R4` and issues `run` again; and at the first open entry after `RG`, from which the rest of the round is the session's.
- `returned` is issued again at once after an `action: wait`, in a round as in a task run.
- `observations` writes what the flow host noticed during the planning, the fixes, the UI-test plan update and the gates.
- The flow host starts the round's gates without a sandbox and asks no launcher, as in a typed task run.

### Targets

- `cli/templates/scripts/flow-walker.sh` (header), `cli/templates/scripts/run-test-suite.sh` (header), `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/test_fix_plans/README.md`
- `cli/test/run-gates-park-answer.test.mjs`

**Work:**

- [ ] `flow-walker.sh`: the passages on `run`, `returned` and `observations`, and in **OUTPUT** what `next:` can name for `user_review`. No line of code changes.
- [ ] `run-test-suite.sh`: the header's sentence on a task run typed in a terminal also names a user-review round typed in one. Keep the sentence on how the flow host finds the worker word for word.
- [ ] `README.md` of the scripts and the three state-directory READMEs, by the same facts. In `test_fix_plans/README.md` the flow host has the plan written, reviewed, committed and fixed on both routes, and the session starts the agents.
- [ ] `run-gates-park-answer.test.mjs`: the user-review fork may bind `<park_answer_lookup>` to the lookup or to `none`, and no longer owes the `Phase G test-fix-plan-writer` origin, which case (c) now holds in the core alone. Both the old and the new instruction file pass, since the plugin ships after this task. Case (g) keeps its sentence. Update the header and the data-driven cases that say a user-review fork with `none` is refused.

**Verification:**

- The suite passes over the plugin as it is and over a fork text, held as data, that binds `none` and names no origin.
- `git grep -nE "RU|updated UI-test plan|that session (does|runs)" --` over the edited files: every hit agrees with the facts above.
- The diff of the two shell scripts touches comment lines alone.
