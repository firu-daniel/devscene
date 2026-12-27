### Task 7 — Hold a typed update equal to a headless one

**Goal:** Prove that for the same fixes and the same agent answers both routes send the writer the same prompts and leave the same plan files, ticks, ledger entries, records and commits, up to the tick of `RU`.

**Depends on:** Task 5: `round_planning_run.py` → `plant_fixed` commits a round at `RU`, the run drives it on either route with a scripted `ui-tests-plan-writer`, and `outcome_of(run)` gathers prompts, commits with subject, body, files and tree, the ledger, the state files and what is uncommitted.

### Targets

- `devscene-flow-host/tests/test_terminal_ui_test_plan_agreement.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] Each case plants the round twice, drives it on both routes and compares the two outcomes field by field: a plan with a test added, one changed and one deleted; a branch with no plan, whose first one is written; nothing to add; `no_ui`; a second round, whose prompt names its own fix plan; an unusable return and one that names another path, each tried again.
- [ ] Questions answered on both routes, the headless one resumed by its next drive: the writer's questions, with an edit and without; its blocker; its third failure; a refused commit of the plan, of the tick and of the questions' edit; a held push; a deleted remote branch.
- [ ] The update made again too often: at each refused commit the user commits the plan's files by hand and answers, so they are no longer what the writer left, until the redo limit asks. Both routes ask the same question, and its answer starts the writer again.
- [ ] One case from the review file to `RU` in one session, fixes included: nothing is asked and nothing is typed between the last fix and the update, or between the update and the hand-off.
- [ ] The differences are asserted as literals beside the comparison: `R4` is `[ ]` and `remote-skipped: none` in the terminal, `[-]` and `qa` headless; the observations file and its commit exist only headless up to here. Any other difference found is a defect, unless the task prompt asks for it.

**Verification:**

- Prompts are compared by their whole text, and each case states its commit subjects, files and ledger marks as literals too, so two equal wrong runs do not pass.
- An agent CLI first on `PATH` fails the case when the typed route calls it.
- One byte more in one prompt fails the comparison.

**Deviations from plan:**

- The plan lists a deleted remote branch among the questions answered on both routes. The update has no such question on either route: `host/entry_ticks.py` → `report_push` only narrates `pushed: gone`, and the graph has no push node. The case asserts that both routes report the push after the questions' edit and after the update, and go on with no question of its own.
- The plan names two differences. A third was found and is asserted, not fixed: a typed run screens the answer to a held push at its archived path, a second time when the screen's agent was already out for that answer, and its ledger names that path. It comes from the start that every typed engine shares, `commands/terminal_run.py` → `archive_answered` over the pair `host/engine_run.py` consumes before the setup row, not from the update. `test_terminal_docs_phase_agreement.py` and `test_terminal_closing_agreement.py` already allow and assert it, and the task prompt keeps the other typed runs as they are.
- **Assumption:** the shared planted run may let a headless drive go on past a held push of `RU`'s commit and end the next drive at the screened answer's commit, since its `STOP` file would otherwise come before the question. Reversible: it is test support alone, and applies only while that push is held.
- The other suites that share `round_planning_run.py` were not run by this unit; they are deferred to the Run gates phase.
