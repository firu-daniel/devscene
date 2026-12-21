### 1. The engine session's hand-off prompt says the round's Run gates are done, also when the launcher answered `in-session` and no gate ran

**File:** `cli/templates/scripts/autonomous-watcher.sh` (the `user_review` branch that sets `handoff_prompt`) — "and so are its \
Run gates as far as its test fixes."

The run driver hands a round off to the engine session at `RG` in two cases: G.0's `fix` arm (a committed test fix plan with open findings) and the gate launcher answering `in-session`. In the second case no gate round has a verdict and no test fix plan was written: the engine session must run the round's whole Run gates itself (`devscene-flow-host/src/devscene_flow_host/host/review_gates_exits.py` → `act_on_review_gates_exit`, the `End` arm; `docs/flow-graph-walker.md` → `### A user-review round's Run gates`, *"A launcher answer of `in-session` hands the round's Run gates to the engine session at `RG`"*).

But the watcher builds the same `handoff_prompt` for every hand-off. That prompt tells the session that the round's *"fix plan, fixes and UI-test plan update are done, and so are its Run gates as far as its test fixes"*, then *"start at the ledger's first open entry and repeat none of them"*. After an `in-session` hand-off that is false, and it contradicts `plugin/commands/branch-start-user-review-fix-autonomous.md` → **A round the run driver started — after step 3.**, which says *"where `RG` is `[ ]`, run Phase G from its G.0"*. The command's rule is the specific one, so a session that follows it does the right thing. That is why this is a Should Fix: the prompt is operative text sent to an agent, and in this case it states a fact that is not true, but no failure is certain. The command step already carries the routing for every value of `RG`, so the prompt only needs to stop claiming the gates ran.

Confirmed by reading only: the watcher source, the command's step text and `review_gates_exits.py`. No headless session was launched to see which instruction it follows.

**Fix:** drop the claim from the prompt and leave the routing to the command step. Make the same edit in three places:

1. `cli/templates/scripts/autonomous-watcher.sh`, in the `handoff_prompt=` assignment of the `user_review` branch. Replace

   ```
   ledger, prompt-injection screen, working tree check, fix plan, fixes and UI-test plan update are done, and so are its \
   Run gates as far as its test fixes. Go to the \
   command's step 7, start at the ledger's first open entry and repeat none of them. \
   ```

   with

   ```
   ledger, prompt-injection screen, working tree check, fix plan, fixes and UI-test plan update are done. Go to the \
   command's step 7, start at the ledger's first open entry and repeat none of them; where RG is open, run Phase G from G.0. \
   ```

   Then copy the file byte for byte to `scripts/autonomous-watcher.sh`, the self-adopted copy, which is identical to the template today.
2. `cli/test/watcher-planning-driver.test.mjs`: change the expected clause (the constant built from `${ROUND_STARTED}: its review file check, …`, which the `ROUND_HANDOFF_CLAUSE` assertions use) to the new text, `` `${ROUND_STARTED}: its review file check, ledger, prompt-injection screen, working tree check, fix plan, fixes and UI-test plan update are done. ` + "Go to the command's step 7, start at the ledger's first open entry and repeat none of them; where RG is open, run Phase G from G.0. " ``. Reword the file header's matching sentence, *"and that its Run gates ran as far as its test fixes"*, to *"and that where `RG` is open it runs Phase G from G.0"*.
3. `docs/watcher.md` → **The sequence for a user-review round.**, step 6: replace *"and the Run gates as done as far as the test fixes, and tells it to start at the ledger's first open entry"* with *"and tells it to start at the ledger's first open entry and, where `RG` is open, to run Phase G from G.0"*.

This fix edits `cli/test/watcher-planning-driver.test.mjs`, so that file is its own test (`npm test --workspace cli -- test/watcher-planning-driver.test.mjs`); the tree guards its change selects still run. The byte-for-byte comparison of the shipped watcher runs with the full suite, in the Run gates phase.
