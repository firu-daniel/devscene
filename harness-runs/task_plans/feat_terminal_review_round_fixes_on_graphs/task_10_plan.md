### Task 10 — Hold typed fixes equal to headless ones

**Goal:** Prove that for the same fix plan and the same agent answers both routes send the agents the same prompts and leave the same files, review files, ticks, ledger entries, records and commits, up to the tick of `R3`.

**Depends on:** Task 7: `round_planning_run.py` plants a round at `R3` with open findings, drives it on either route, and `outcome_of(run)` gathers prompts, commits with subject, body, files and tree, the ledger, the state files and what is uncommitted.

### Targets

- `devscene-flow-host/tests/test_terminal_fixes_agreement.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] Each case plants the round twice, drives it on both routes and compares the two outcomes field by field: a Must Fix, a Should Fix with each commit type and with none stated, and a Nice to Have; one fix over two layers; a new, a changed and a deleted file; a review that fails once and one that fails twice; `prohibited`, with its record in the commit body; `park_point_landed`; `flags` in a return; an unusable return and a review whose file is missing, each tried again; a commit with no work, redone.
- [ ] Questions answered on both routes, the headless one resumed by its next drive: a blocker of the implementer and one of the reviewer, the fifth failed review of a layer, a workflow change the user has to push, a refused commit. The answered fix's next prompt is the same, and no other fix's prompt holds anything of the answer.
- [ ] One case from the review file to `R3` in one session, planning included: nothing is asked and nothing is typed between the committed plan and the first fix, or between the last fix and the hand-off. A second one with a plan that holds nothing to fix.
- [ ] The differences are asserted as literals beside the comparison: with `phases.qa` on, `R4` is `[ ]` and `remote-skipped: none` in the terminal, `[-]` and `qa` headless; the observations file and its commit exist only headless up to here; the answer to a deleted remote branch, raised at `push`, reaches the next fix's prompt headless and none in the terminal. Any other difference found is a defect, unless the task prompt asks for it.
- [ ] No agent session is started by the typed route: an agent CLI first on `PATH` fails the case when it is called.

**Verification:**

- Prompts are compared by their whole text.
- Each case states its commit subjects, bodies and ledger marks as literals too, so two equal wrong runs do not pass.

**Deviations from plan:**

- Two more support modules changed. `fake_planning_agent.py` takes `review_text: null`, a review that saves no file, and `task_planning_run.py` → `AgentAnswer.for_a_session` passes it on when the answer writes no review file. Without them the headless reviewer always saved one. `task_planning_run.py`'s `_HOLD` is now `HOLD`, which `round_planning_run.py` imports.
- "A commit with no work, redone" is two cases. A fix whose implementer changed nothing and whose review passed is committed at once, with its review and the body record `mark Finding 1 done — …`, because `UnitNotes.report_reviewed` lifts `--require-work`. The commit finds no work, and the fix is done again, only once an answer at `commit` starts a new call over a tree the user has put back, so that case refuses the commit first and undoes the work before the answer.
- **Assumption:** "a workflow change the user has to push" is the push held at `push` after the first fix's commit. The implementer's blocker case covers a workflow change a person makes by hand, since that is an `outcome` of `blocker`. Reversible: one test case.
