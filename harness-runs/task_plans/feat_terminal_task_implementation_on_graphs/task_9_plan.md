### Task 9 — Hold a typed implementation equal to a headless one

**Goal:** Prove that for the same plan and the same agent answers both routes send the implementers the same prompts and leave the same files, ticks, ledger entries and commits, up to the tick of `A`.

**Depends on:** Task 8. `task_planning_run.py` plants a run whose plan can hold open tasks, drives it headless or through a stand-in for the session, and gathers `outcome_of(run)`: prompts, commits with subject, files and tree, the ledger, the state files and what is uncommitted.

### Targets

- `devscene-flow-host/tests/test_terminal_implementation_agreement.py` (new)
- `devscene-flow-host/tests/task_planning_run.py`

**Work:**

- [ ] `task_planning_run.py`: plant a run whose plan is already committed, with the ledger at `A`, so a case need not play the planning.
- [ ] Each case plants the run twice, drives it on both routes and compares the two outcomes field by field: three tasks in two layers; one task over two layers; a new, a changed, a deleted and an executable file; `prohibited`, with its record in the commit body; `park_point_landed`; `flags` in a return; an unusable return tried again; a commit with no work, redone.
- [ ] A blocker answered on both routes, the headless one resumed by its next drive: the prompt of the task's second implementer is the same, and the next task's prompt holds nothing of the answer.
- [ ] One case from the task prompt to `A`, planning included, in one session: nothing is asked and nothing is typed between the committed plan and the first task.
- [ ] No agent session is started by the terminal route: an agent CLI first on `PATH` fails the case when it is called.

**Verification:**

- Prompts are compared by their whole text, and one byte more in one prompt fails a case.
- Each case states its commit subjects, bodies and ledger marks as literals beside the comparison, so two equal wrong runs do not pass.
- The differences the planning suite permits, the interactive-test entry and the improvement observations, are asserted as literals here too. No other difference is allowed.

**Deviations from plan:**

- `test_terminal_task_agreement.py` changed too. Its comparison, its ledger-mark reader, its QA-ledger rewrite and its agent CLI on `PATH` moved to `task_planning_run.py`, so both agreement suites use one copy. No case or expected value of it changed.
- Neither stand-in could make a file executable, so `fake_planning_agent.py`, `ScriptedAnswer` in `docs_catalog_drive_run.py` and `terminal_docs_run.py` take `executables`, as Task 8 added `deletes`. It defaults to none.
- `LandedCommit` in `task_planning_run.py` gained `body`, so the planning suites compare commit bodies as well.
- The interactive-test entry's difference is asserted in the case that runs from the task prompt to `A`, the only one with the QA phase on. A planted plan has that phase off, because the two routes' ledgers differ with it on.
- **Assumption:** a return's `flags` reach neither a commit nor a state file, so the flags case also asserts the line that tells the task's commit, in the headless log and in the last call's notes. Reversible: it is one assertion in one test.
