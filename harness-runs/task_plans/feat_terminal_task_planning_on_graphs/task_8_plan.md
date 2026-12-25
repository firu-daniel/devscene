### Task 8 — Hold a task run typed in a terminal equal to a headless one

**Goal:** Prove that for the same task prompt and the same agent answers both routes send the agents the same prompts and leave the same plans, review files, ledger entries, records and commits, up to the committed plan.

**Depends on:** Task 7, whose `run` and `returned` with `--engine task` print `action: dispatch`, `ask`, `stopped` or `done` with `next: <entry>`.

### Targets

- `devscene-flow-host/tests/task_planning_run.py` (new)
- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/test_terminal_task_agreement.py` (new)

**Work:**

- [ ] `task_planning_run.py`, opening with *"The rule this module exists to enforce"*: a planted task run under `tmp_path`, with a run copy, a main checkout, the real graphs, `plugin/` and screen script, and a wrapper that commits the paths `ucl_artifact` gives each planning kind, ticks `--flip` and answers exit `3` with nothing staged. It drives the run through `devscene-run-driver --engine task`, stopped after planning by a `STOP` file the wrapper writes on the `task-plan` commit, and gathers one `outcome_of(run)`: prompts in order, commits with subject, files and tree, the ledger, the plan and review files and the run reports record, machine paths replaced by one token per root.
- [ ] `terminal_docs_run.py`: let the stand-in for the session take the engine and the scripted answers as parameters, start all agents of one action before it hands any return back, and read `next:` on `done`. The docs suites that use it do not change.
- [ ] `test_terminal_task_agreement.py`: each case plants the run twice and compares the two outcomes field by field. The cases: one PASS round with QA off; a FAIL round and a revision; one gate's unreadable round file; the revision cap; parity on; QA on with a UI-test plan revised once, and with `no_ui`; a writer's questions answered; a `corpus_staleness` report; an edited, committed-before task prompt.
- [ ] The two permitted differences are asserted as literals, not left out of the comparison silently: with QA on, `E` is `[ ]` and `remote-skipped: none` in the terminal, `[-]` and `qa` headless; and only the headless run has an improvement observations file and its commit.
- [ ] No agent session is started by the terminal route: an agent CLI first on `PATH` fails the case when it is called.

**Verification:**

- Prompts are compared by their whole text. One byte more in one prompt fails a case.
- Each case states its ending, its commit subjects and its ledger marks as literals beside the comparison, so two equal wrong runs do not pass.
- The order of the agents of one set is compared as a set, since a headless round starts them at the same time.

**Deviations from plan:**

- *"The docs suites that use it do not change"* holds for their text: none of the three files that import `terminal_docs_run.py` was edited. That they still pass was not executed here, since this unit neither created nor edited them. It rests on the whole-tree typecheck and on reading the change, and is deferred to the Run gates phase.
