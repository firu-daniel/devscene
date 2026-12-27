### 1. Record gates that failed three or more times in a typed round's observations

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`## Override I — improvement observations intake (autonomous fork only)`) — "a test fix plan or a test fix with three or more failed reviews" and "Each gate round's plan is its own unit"
**Class:** Wrong behaviour
**Failure:** If the session of a round typed in a terminal follows `## Override I` after the round's gates failed three times and then passed, then the branch's observations file has no entry for the three failed gate rounds, while a headless round writes one.

**The requirement.** The task prompt says: "What went wrong in the gates still reaches the round's improvement observations".

**Why nobody records it now.** Two writers could, and neither does:

1. The flow host does not. A failed gate round adds no observation: `host/gate_round.py` and `host/gates_dispatch.py` never use `Observations`, and `host/run_gates.py` passes it only to `push_outcome`. The header of `devscene-flow-host/tests/test_terminal_round_observations.py` also says that the fifth failed round has "no entry of their own on either route".
2. The session is told not to. `## Override I` says "Nothing from the flow host's parts, the gates included", then lists the exceptions the session derives from committed files. The list has the failed reviews of a test fix plan or a test fix, test fixes closed without a fix, and index-only commits. It does not have the number of failed gate rounds. **Test-fix rounds** then makes each gate round's plan a unit of its own, so three plans are three units and never reach the three-round threshold.

**What a headless round does.** `devscene-flow-host/src/devscene_flow_host/host/round_closing_observations.py` → `_review_rounds` ends with `rounds.append(("the round's Run gates", len(plans)))`. With `ROUNDS_THRESHOLD` or more tracked test fix plans, that gives the entry `A unit needed three or more review rounds`, naming "the round's Run gates". Its module docstring counts "one per failed gate round". A typed round never runs that module: its caller is `host/observations_step.py`, and the session does the `R5o` step itself.

**Why it is a regression.** Before this branch the session ran the gates and was told to record what it met "from the hand-off on", so it could report repeated failures. This branch moved the gates out of its part and left this fact out of the exceptions.

**How this was confirmed.** By reading the files named above. No round was run.

**Fix.**

1. In `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override I`, in the list under **Nothing from the flow host's parts, the gates included.**, add this item directly after the one about a test fix plan or a test fix:

   ```markdown
     - three or more failed gate rounds, **Test-fix rounds** below;
   ```

   Keep it above the last two items, because the sentence before the list says "For the last two, take only commits after `<ledger_hash>`".

2. In the same section, change the sentence that names the units so that it ends "a UI test (Phase QA), a test fix plan, a test fix or the round's Run gates."

3. In the **Test-fix rounds** bullet, add this directly after "Each gate round's plan is its own unit, and so is each test fix in it.":

   ```markdown
   The round's Run gates are one more unit, with one round per committed `<test_fix_plan_path>` of this cycle, also one whose readiness list has no entry.
   ```

   The last clause is needed because the module's `**Counting rounds.**` otherwise leaves out an index with no entry, and the headless count includes it.

4. In `docs/instruction-files.md`, in the bullet that opens "**Some facts of the gates are in no entry of the flow host's**", add "three or more failed gate rounds" to the listed facts.

Change no Python file: the headless route already records this.
