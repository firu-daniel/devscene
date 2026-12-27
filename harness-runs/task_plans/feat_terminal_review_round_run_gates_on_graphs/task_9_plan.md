### Task 9 — Hold a round's typed gates equal to headless ones

**Goal:** Prove that for the same branch, the same gate results and the same agent answers, a typed round and a headless one send the same prompts and leave the same plans, reviews, files, ticks, ledger entries, records and commits, up to the tick of `RG`.

**Depends on:** Task 7: `plant_updated`, the scripts of verdicts and agent answers on both routes, the stand-in session, and `outcome_of` with `assert_same_outcome`.

**The model to follow** is `test_terminal_gates_agreement.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_gates_agreement.py` (new)

**Work:**

- [ ] Each case drives one planted round headless and one typed, then compares the two outcomes field by field: a pass at once; a fail, a plan of two findings, one with two layers, and a pass in round 2; a plan review that fails once and is revised; a layer review that fails twice and then passes; an agent's answer that fails its check and is tried again; a fix that finds no work and is done again; a fix returned as `already_passing`, and one as `prohibited`.
- [ ] The questions, each asked and answered on both routes: the writer's; a blocker of each of the four agents; a plan with nothing to fix, answered in each of its two ways; a plan review that fails five times; a layer whose reviews fail five times; a fifth failed round; a gate script that refuses; a workflow change to make by hand; a refused commit; a held push. The answer reaches the gate round or the fix it is about, and no other prompt holds it.
- [ ] One case over three calls of a round that outlasts them: the round is started once, and the outcome equals the headless one's.
- [ ] One case from the review file to the ticked `RG` in one session with the interactive tests off, and one with them on, where the stand-in session ticks `R4` in between. In both the user types one command. The same two over a second round, `round 2`.
- [ ] One case that adds a byte to a writer's prompt and shows the comparison fails.

**Verification:**

- `forbid_agent_cli` finds no call of an agent CLI in any typed case, and every agent of a typed case was printed in an `action: dispatch`.
- Prompts, paths, subjects and ticks are literals beside the comparison, never taken from the code under test.
- A difference between the routes that must stay is a literal in the module docstring with its reason. The known ones are the improvement observations; the file a question names for a fresh gate run, `.verdict` in a typed round and `.commit` in a headless one; the script that refuses a start; and, with the interactive tests on, the ledger's `R4` and `remote-skipped:` with the session's own commit of that tick.

**Deviations from plan:**

- One more difference between the routes than the plan names is allowed, asserted and stated in the module docstring. After an answered blocker of a fix's implementer or layer reviewer, a headless round makes the fix again over the files the blocked attempt left and commits them with it. A typed round takes them back first. The headless side is unchanged from before this branch (`host/loop_run.py` → `start_fix_drive`, given a `parked_node` outside `RERUN_WHOLE_NODES`, publishes and restores nothing), and the story keeps headless runs as they are, so no source file was changed. Read, not tested: after a layer's fifth failed review the same path leaves the files in place too, although the next prompt says that the layer's edits have been undone. That case's attempts write the same bytes each time, so it does not show this.
- In a round's reviewed fix loop a fix whose implementer changed nothing and whose review passes lands with its review, and is not done again. That is a case of its own. The commit that finds no work, after which the fix is done again, is reached by a refused commit whose work the user takes back before he answers.
- The held push is asserted at the plan's commit and at a fix's, not at the tick of `RG`: the shared run cannot stop a headless drive once `RG` is ticked and its push held, so the drive goes on into the closing steps.
