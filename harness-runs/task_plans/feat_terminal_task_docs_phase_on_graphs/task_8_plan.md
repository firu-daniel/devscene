### Task 8 — Hold a typed docs phase equal to a headless one

**Goal:** Prove that for the same branch and the same agent answers, a typed run and a headless one send the agents the same prompts and leave the same target list, documents, reviews, register, ticks, ledger entries and commits.

**Depends on:** Task 7: the planted run with `docs` on, `commit_gates`, its agent answers, its refused commits, `drive(until="Dd")`, the stand-in session, and `outcome_of` with `assert_same_outcome`.

### Targets

- `devscene-flow-host/tests/test_terminal_docs_phase_agreement.py` (new)

**Work:**

- [ ] Each case drives one planted run headless and one typed, then compares the two outcomes field by field. The documents: two targets and the `INDEX`; a review that fails and is revised; one that still fails after three revisions; a missed document that joins the list; a branch that needs no survey; a survey with nothing to write; targets taken over from an earlier run's section.
- [ ] What goes wrong without ending the phase: a survey that fails three times, or reports a blocker; a writer that fails; a review that cannot be made; a document whose commit is refused twice; a list whose commit is refused; a committed list that cannot be read. In each the run goes on to the tick of `Dd`, and the typed run printed a `note:` that names the cause.
- [ ] What both ask, asked and answered on both routes: the phase found off before the survey, by the survey's agent and before a document, each answered with the phase on and with it off; a refused commit of the tick; a held push.
- [ ] One case from the task prompt to the ticked `Dd` in one session, and one with the phase off, which ends after `G` with no agent of the phase started. In both the user types one command.
- [ ] One case that adds a byte to a writer's prompt and shows the comparison fails.

**Verification:**

- `forbid_agent_cli` finds no call of an agent CLI in any typed case, and every agent of a typed case was printed in an `action: dispatch`.
- A difference between the routes that must stay is a literal in the module docstring with its reason. The one known is the improvement observations file, which a headless run alone writes.
- Expected subjects, paths and list lines are literals, never taken from the code under test.

**Deviations from plan:**

- The plan names one difference that stays, the improvement observations file. There is a second: a typed run screens the answer to a held push twice, the second time at its archived path, and its ledger names that path. Task 6's plan records it as how every row behaves and leaves it. The module docstring states it with its reason, and `test_a_held_push` asserts it exactly and compares everything else.
- A headless drive never uses the answer to a refused commit of the tick. `Dd` is then ticked on disk, so the planted wrapper writes a `STOP` at every later commit, the observations' included. The headless side deletes the `STOP` and drives once more, up to the committed screen of the answer. The two outcomes are equal, and the module docstring lists the gap.
- **Assumption:** a change made while an agent is out (the phase turned off before a document, a commit refused at the tick, a hold on pushes) is left by that agent's scripted session, since a headless drive has no other moment for it. Reversible: it is the case's `while_out` alone.
- `tests/test_task_planning_run.py`, which this task did not create or edit, was run once before the new file was written. It passed.
