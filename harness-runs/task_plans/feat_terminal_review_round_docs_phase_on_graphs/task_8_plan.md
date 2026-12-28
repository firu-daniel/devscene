### Task 8 — Hold a round's typed docs phase equal to a headless one

**Goal:** Prove that for the same branch and the same agent answers, a typed round and a headless one send the same prompts and leave the same target list, documents, reviews, registers, ticks, ledger entries and commits, up to the tick of `R5d`.

**Depends on:** Task 6: `plant_gated` with earlier sections, the docs agents' answers on both routes, the stand-in session, `drive_headless(until="R5d")`, and `outcome_of` with `assert_same_outcome`.

**The model to follow** is `test_terminal_docs_phase_agreement.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_docs_agreement.py` (new)

**Work:**

- [ ] Each case drives one planted round headless and one typed, then compares the two outcomes field by field. Three starting points: the first round after a task run that documented the branch, one after a task run that did not, and a second round after a first one with open targets.
- [ ] Over these: a new document and an update; a review that fails once, and one that fails until the limit; a document a review reports as missed, with and without a file; the `INDEX`; a survey that finds nothing; a branch that needs no survey, with and without open targets of an earlier section.
- [ ] What goes wrong, each with a `note:` in the typed round: a failed survey, a writer's and a reviewer's blocker, an answer that fails its check three times, a reported instruction, a commit refused once and one refused twice, a list at `HEAD` that does not parse, and a push that failed.
- [ ] The questions, asked and answered on both routes: the phase found off by the check, between two documents and by an agent, answered with it on and with it off; a refused tick of `R5d`; a tick that landed wrong; a held push of a document and of the tick.
- [ ] One case from the review file to the ticked `R5d` in one session in which the user types one command, and one case that adds a byte to a writer's prompt and shows the comparison fails.

**Verification:**

- `forbid_agent_cli` finds no call of an agent CLI in any typed case, and every agent of a typed case was printed in an `action: dispatch`.
- Prompts, paths, subjects, ticks and the target list are literals beside the comparison, never taken from the code under test.
- A difference between the routes that must stay is a literal in the module docstring with its reason, and is asserted. The expected ones are:
  - the improvement observations, which a typed round holds outside the branch;
  - a document no target names that an agent changed, which a headless round puts back at the end of the phase and a typed one leaves on disk, uncommitted;
  - an older round's answer about the switched-off phase, which a headless round takes and a typed one does not;
  - the second screen of an answer to a held push.

**Deviations from plan:**

- The cases of `**Work:**` bullet 2 run from all three starting points. The failures and the questions run from the first round after a task run that did not document the branch, but for the failed survey, which also runs from the second round, and the older round's answer, which needs the second one.
- **Assumption:** `round_planning_run.py` has no commit that lands wrong and no push that fails, and it is not a target. The new suite puts a small script in front of the planted commit wrapper that changes one line of one answer. Reversible: the helper is local to the suite and can move to `round_planning_run.py` if a later task needs it.
- After a tick that landed wrong, `R5d` is ticked at `HEAD`, so the headless drive that takes the answer would go on to the statistics. The case stops it by a `STOP` at the commit of the answer's screen, before the docs row. The headless row's own use of that answer is not covered, and the module docstring says so.
- A document's commit that is refused once has no `note:` about the refusal: the flow host tries again and says nothing. The case asserts the note of the commit that landed.
