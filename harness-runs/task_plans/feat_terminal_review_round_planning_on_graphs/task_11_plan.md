### Task 11 — Hold a typed round's planning equal to a headless one

**Goal:** Prove that for the same review file and the same agent answers both routes send the agents the same prompts and leave the same fix plan, review files, lessons, ledger entries, records and commits, up to the committed fix plan.

**Depends on:** Task 9: `run` and `returned` with `--engine user_review` print `action: dispatch`, `ask`, `stopped` or `done` with `next: <entry>`.

### Targets

- `devscene-flow-host/tests/round_planning_run.py` (new)
- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/test_terminal_round_agreement.py` (new)

**Work:**

- [ ] `round_planning_run.py`, opening with *"The rule this module exists to enforce"*: a planted user-review round under `tmp_path`, with a run copy, a main checkout, the real graphs, `plugin/` and screen script. Its commit wrapper is `fix_plan_drive_run.py`'s, imported. It drives the round through `devscene-run-driver --engine user_review`, ended after planning by a `STOP` file the wrapper writes on the `fix-plan` commit, and gathers one `outcome_of(run)` as `task_planning_run.py` does, machine paths replaced by one token per root. Take over that module's helpers by import where they hold no task planning.
- [ ] `terminal_docs_run.py`: the stand-in for the session takes the `user_review` engine and reads its actions.
- [ ] `test_terminal_round_agreement.py`: each case plants the round twice and compares the two outcomes field by field. The cases: one PASS round; a FAIL round and its revision; a lesson the writer added; one gate's unreadable round file; the round limit and its answer; `phases.parity` on; a writer's questions, answered; a plan with no findings; a review file that was committed and then edited; a missing review file and modified tracked files at the start, answered.
- [ ] The differences are asserted as literals beside the comparison, not left out silently. With `phases.qa` on, `R4` is `[ ]` and `remote-skipped: none` in the terminal, `[-]` and `qa` headless. The observations file and its commit exist only on the headless route up to this point. Any other difference the implementation needs is asserted and explained the same way.
- [ ] No agent session is started by the typed route: an agent CLI first on `PATH` fails the case when it is called. The gates of one round are started together: the stand-in takes all agents of one action before it hands any return back.

**Verification:**

- Prompts are compared by their whole text, and the agents of one set as a set.
- Each case states its ending, its commit subjects and its ledger marks as literals too, so two equal wrong runs do not pass.

**Deviations from plan:**

- `devscene-flow-host/tests/task_planning_run.py` is edited although it is no target, so that its helpers can be imported: `index_and_findings`, `recorded_sessions`, `IGNORED` and `SESSION_RECORDER` lost their leading underscore, `outcome_of` takes any `RecordedRun`, and `with_qa_skipped` takes the ledger entry. Its suites, and those over `terminal_docs_run.py`, were typechecked here but not run: *deferred to the Run gates phase*.
- The commit wrapper of `fix_plan_drive_run.py` is taken over by subclassing `FixPlanRun`, which plants it, not by importing its text.
- **Assumption:** `drive_session` gained `before_reply`, what the user does before he answers a question, because a missing review file is answered by putting it there. Reversible: one optional argument.
