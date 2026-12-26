### Task 11 — Hold typed gates equal to headless ones

**Goal:** Prove that for the same branch, the same gate results and the same agent answers, a typed run and a headless one send the same prompts and leave the same plans, reviews, files, ticks, ledger entries, records and commits.

**Depends on:** Task 10: the planted run's `commit_reviews`, its scripts of verdicts and agent answers, `drive(until="G")`, the stand-in session, and `outcome_of` with `assert_same_outcome`.

### Targets

- `devscene-flow-host/tests/test_terminal_gates_agreement.py` (new)

**Work:**

- [ ] Each case drives one planted run headless and one typed, then compares the two outcomes field by field: a pass at once; a fail, a plan of two findings, one with two layers, and a pass in round 2; a review that fails once and is revised; an answer that fails its check and is tried again, for the writer and for the reviewer after it wrote its file; a fix that finds no work and is done again; a fix returned as `already_passing`.
- [ ] The questions, each asked and answered on both routes: the writer's, a blocker of each of the three agents, a plan with nothing to fix answered in each of its two ways, a review that fails five times, a fifth failed round, a launcher or suite that refuses. The answer reaches the agent, round or finding it is about, and no other prompt holds it.
- [ ] One case over three calls of a round that outlasts them: the round started once, and the outcome equals the headless one's.
- [ ] One case from the task prompt to the ticked `G` in one session, with the interactive tests off, and one with them on, where the stand-in session ticks `E` in between. In both the user types one command. `with_qa_skipped` bridges the two ledgers where the interactive tests are on.
- [ ] One case that adds a byte to a writer's prompt and shows the comparison fails.

**Verification:**

- `forbid_agent_cli` finds no call of an agent CLI in any typed case, and every agent of a typed case was printed in an `action: dispatch`.
- A difference between the routes that must stay is a literal in the module docstring with its reason. The known ones are the improvement observations, the file a question names for a fresh gate run (the round's `.verdict` in a typed run, its `.commit` in a headless one) and, with the interactive tests on, the ledger's `E` and `remote-skipped:`.
- Expected subjects and paths are literals, never taken from the code under test.

**Deviations from plan:**

- Two allowed differences are in the module docstring beside the known ones. A typed run asks no launcher, so a headless launcher's refusal is compared with the gate script's refusal in the terminal, and the question names the script that refused. With the interactive tests on, the session's tick of `E` is a commit of its own, which `with_qa_skipped` does not take out; the case asserts that commit and removes it before comparing.
- **Assumption:** where the user deletes the round's file before answering, the stand-in session answers and types `run` again instead of the printed `then:`; reversible, in the new suite alone. The other questions are answered through `then:`.
