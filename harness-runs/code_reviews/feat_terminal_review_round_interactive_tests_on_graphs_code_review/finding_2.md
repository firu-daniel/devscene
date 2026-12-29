### 2. Say in the shipped scripts README that the flow host runs a round's tests and ticks `R4`

**File:** `cli/templates/scripts/README.md`, the paragraph that opens "**The other family in this directory is not generated.**", at "`R4` is the one entry of a round that is the session's to flip"

**Problem.** This branch added the new graph to the list at the start of the paragraph, but three later passages still describe the round as it ran before:

- the graphs `run` and `returned` walk with `--engine user_review` go from `flows/user_review_ui_test_plan.graph.json` straight to `flows/user_review_run_gates.graph.json`, without the new graph;
- the session is said to go on with `R4` "when it is open after the UI-test plan update, whose interactive tests the session runs and which it flips before it issues `run` again";
- "`R4` is the one entry of a round that is the session's to flip".

A fourth says that only "a task run's dev server" can still be starting when a call ends, which now holds for a round too.

The paragraph therefore contradicts itself and the header of `flow-walker.sh` beside it. Task 1 recorded the passages as needing an owner, and no later task took them. The task prompt asks that the documentation says how these tests run and that the fixes still follow the session's instructions.

It is not a Must Fix: the text describes the tool and gives no step that fails.

**Fix.** In that paragraph, make these four replacements and change nothing else:

1. Replace

   ```
   then `flows/user_review_ui_test_plan.graph.json`, then `flows/user_review_run_gates.graph.json`,
   ```

   with

   ```
   then `flows/user_review_ui_test_plan.graph.json`, then `flows/user_review_interactive_tests.graph.json`, then `flows/user_review_run_gates.graph.json`,
   ```

2. Replace

   ```
   while a gate round still ran or a task run's dev server still started
   ```

   with

   ```
   while a gate round still ran or the dev server of the interactive tests still started
   ```

3. Replace

   ```
   or, in a user-review round, to go on with the ledger entry `R4`, when it is open after the UI-test plan update, whose interactive tests the session runs and which it flips before it issues `run` again. In a task run the flow host starts and stops the dev server, has each interactive test run by an agent the session starts, commits each pass and each failed round's findings, has each of those findings fixed by agents the session starts, commits each fix, tests again, and flips `E`.
   ```

   with

   ```
   or, in a user-review round, after a failed round of its interactive tests, to have the findings of the list that `findings:` names fixed by its own instructions before it issues `run` again. In a task run and in a user-review round the flow host starts and stops the dev server, has each interactive test run by an agent the session starts, commits each pass and each failed round's findings, tests again after the fixes, and flips `E` or `R4`. In a task run it also has each of those findings fixed by agents the session starts, and commits each fix.
   ```

4. Replace

   ```
   `R4` is the one entry of a round that is the session's to flip, and a task run has none — every other step of either is the flow host's, the gate rounds, the documentation phase, the closing steps and the flips of every other entry included, and the session calls the main checkout's copy of the script.
   ```

   with

   ```
   The session flips no entry of either: every step but those fixes in a user-review round is the flow host's, the gate rounds, the documentation phase, the closing steps and the flip of every entry included, and the session calls the main checkout's copy of the script.
   ```

**Verification:**

- `grep -c "the session's to flip" cli/templates/scripts/README.md` prints `0`.
- `grep -o "user_review_interactive_tests.graph.json" cli/templates/scripts/README.md` prints two lines.
