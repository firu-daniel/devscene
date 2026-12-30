# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_5_plan.md` — the tick of `R4` goes through a function that refuses `R4`**
   `tick_interactive_tests` flips its entry through `devscene-flow-host/src/devscene_flow_host/host/commit_points.py` → `flip_ledger_entry`, which raises a `ValueError` for every entry outside `_FLIPPABLE_ENTRIES`. That tuple holds `QA_ENTRY` and not `REVIEW_QA_ENTRY`. `devscene-flow-host/tests/test_commit_points.py` → `test_the_rounds_qa_entry_is_still_refused` pins the refusal and its exact message. No task of the plan names either file.
   **Raised against:** "`tick_interactive_tests` flips and commits `scope.entry`, `R4` for a round, whose subject the commit wrapper builds."
   **Must hold:** A task that lands no later than the first flip of `R4` by the flow host targets `commit_points.py` and `test_commit_points.py`, makes `R4` flippable, and changes the case that pins the refusal.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 5 within its `### Targets`, then `flip_ledger_entry` raises `ValueError` "flip_ledger_entry takes … not 'R4'" at the `tick` node, and no round ever ticks `R4`.
   **Fix:** In `task_5_plan.md`, add `devscene-flow-host/src/devscene_flow_host/host/commit_points.py` and `devscene-flow-host/tests/test_commit_points.py` to `### Targets`. In an existing Work bullet, add `REVIEW_QA_ENTRY` to `_FLIPPABLE_ENTRIES`, to the `ValueError` text and to the module docstring. Replace `test_the_rounds_qa_entry_is_still_refused` and the header's "the round's QA entry `R4` included" with a case that flips `R4` and leaves its neighbours open, and keep the refusal of an unknown entry covered with the new message.

2. **`task_22_plan.md` — removing the reading of answered pairs breaks a `cli` test no task edits**
   `cli/test/run-gates-park-answer.test.mjs` → case `(g) the user-review fork forbids opening a Phase G answer` requires the sentence "Never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone." under the fork's `### `<escalate>` / `<ask>` — the clarification reroute`. That sentence stands in the paragraph Task 22 removes. Task 20 loosens only `untrusted-input-corpus.test.mjs`. The suite is no `treeGuards` entry, so the unit does not run it and the break shows first at the Run gates.
   **Raised against:** "`<escalate>` and `<ask>` lose the dev server and the reading of answered pairs: no step reads a pair, and every one stays where it is."
   **Must hold:** After Task 22, every existing test that reads the fixes fork passes, either because the fork keeps the text the test requires or because an earlier task of the `cli` layer changes the test.
   **Class:** Wrong build
   **Failure:** If the implementer removes the paragraph on answered pairs as Task 22 says, then case (g) of `cli/test/run-gates-park-answer.test.mjs` fails with "the Phase G no-read passage not found".
   **Fix:** In `task_20_plan.md`, add `cli/test/run-gates-park-answer.test.mjs` to `### Targets` and, within its last Work bullet, have the fork checks pass for a fork that reads no answered pair, header and sample cases included. Name that change in the `**Depends on:**` of `task_22_plan.md`. The alternative is that `task_22_plan.md` states that this one sentence stays, byte for byte, under its heading.

3. **`task_14_plan.md` — the closing grep can never come back empty**
   `devscene-flow-host/tests/test_test_round_functions.py` holds `test_a_round_of_blocked_tests_passes_and_leaves_them_open`, whose name contains `tests_pass`. The file is no target of Task 14, and Task 5 keeps its existing cases.
   **Raised against:** "`grep -rln "tests_pass" devscene-flow-host/tests` has no hit."
   **Must hold:** The check matches every use of the removed `RoundPlanningRun.tests_pass` and nothing else in the suite.
   **Class:** Wrong build
   **Failure:** If the implementer runs Task 14's grep after finishing its Work, then it prints `devscene-flow-host/tests/test_test_round_functions.py`, a file outside the task's targets, and the verification cannot be met.
   **Fix:** In `task_14_plan.md`, use a pattern bound to the method, such as `grep -rnE "\.tests_pass\b|def tests_pass\b" devscene-flow-host/tests --include=*.py`, with the same "no hit" invariant.

4. **`task_2_plan.md` — the new record reader's `RecordError` has no case**
   `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A record reader*, requires "a `RecordError` case per unreadable shape asserting the exact message". Task 2 introduces such a failure in `read_review_test_round`, ahead of "The rules:". Its case list covers "one per rule" and, in `test_ledger.py`, only `round_start_commit`'s own answers.
   **Raised against:** "For the first, no start commit is a `RecordError` naming the ledger."
   **Must hold:** Task 2's Work names a case that asserts the exact message of that `RecordError`, and the `0` that `failed_review_test_rounds` answers for the same branch.
   **Class:** Broken contract
   **Failure:** If the implementer builds the case list Task 2 gives, then `read_review_test_round` lands with a `RecordError` whose message no test asserts, which the layer's conventions document requires.
   **Fix:** In `task_2_plan.md`, extend the last Work bullet: a branch whose ledger is not the round's, for which `read_review_test_round` raises with its exact message and `failed_review_test_rounds` is `0`.

## Should Fix
- **Story index, `## Scope register`** — the predicate is given as quoted verbatim but reads "the fixes of a failed round included", where the task prompt has "the fixes of a failed test round included".
- **Story index, `## Scope register`** — no derivation entry reaches `cli/README.md` or `schemas/README.md`, which both list the shipped user-review graphs one by one and will leave out the new one. Neither text makes a step fail, and neither lists the two graphs of a task run's interactive tests today. A further entry that reaches them: `git grep -l "user_review_ui_test_plan\.graph\.json" -- cli/README.md schemas docs plugin cli/templates README.md ARCHITECTURE.md`. Give each file a row, as `change` or as `no-change` with its reason.
- **`task_17_plan.md` and `task_12_plan.md`** — Task 17 depends on a stand-in "that commits a fix with every changed file, as the real commit wrapper does for `--unit review_item`". Task 12 says only that the fix and its layer review are committed with the finding's tick. State the stage set in Task 12 too.
