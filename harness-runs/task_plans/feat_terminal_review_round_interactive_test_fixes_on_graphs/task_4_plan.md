### Task 4 — Hold the new graph to its documents

**Goal:** Have the agreement checks run on `user_review_interactive_test_fixes`, so that its review limit, its review folder and its prompts cannot drift from the plugin's documents, and free the two observations graphs from an instruction file that Task 22 deletes.

**Depends on:** Task 1, which ships the graph; Task 2, which gives `REVIEW_TEST_ROUND_FIXES_FLOW` and `review_test_round_fix_row(review_round, number)` in `host/test_round_fixes.py`.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_run_gates_agreement.py`

**Work:**

- [ ] Add the flow to `CORE_FOR_FLOW` with `plugin/instructions/unit_loop_core.md`, to `LOOP_FLOWS`, and to `_FUNCTION_TABLES` with `entry_loop.FUNCTIONS`. Check 7 then holds its `iteration` cap to the core's `### Per-unit review step`. Two cases of `test_run_gates_agreement.py` compare a literal map with every flow of `LOOP_FLOWS`: add `"user_review_interactive_test_fixes": escalates` to the one in `test_already_passing_closes_a_finding_here_and_escalates_in_every_loop_flow` and `"user_review_interactive_test_fixes": advances` to the one in `test_a_landed_park_point_advances_in_every_loop_flow_and_here`.
- [ ] Check 19 `limit-guards-implement` runs on this flow too.
- [ ] Check 20 `fix-row-in-core` runs on this flow over row `E.3`: the row's `findings_folder`, written back, equals the `<qa_fix_findings_root>` path of `FIX_ITEMS_CORE` → `## Setup` step 2 table followed by `item_<N>/`, and its `review_first_line` is backticked in row `E.3` of the core's `## Substitution table`. That table spells the round's suffix `_<round>`, so compare the folder of a test round above 1. The findings are reported as those of `UR-A` are, under this flow's name.
- [ ] `OBSERVATIONS_FLOW` and `REVIEW_OBSERVATIONS_FLOW` take `LEDGER_DOC` as their core, as the clarification-digest flows do. Neither graph starts an agent, so nothing is compared with the document they name now.
- [ ] `test_core_agreement.py`: load the shipped graph and find no violation in it; one planted violation for each check extended here, asserting its exact text. Bring both docstrings in line, the list of graphs and checks 19 and 20 included. The phase table does not hold the flow yet: Task 5 adds the row and its place in the table's cases.

**Verification:**

- `test_core_agreement.py` and `test_run_gates_agreement.py` pass.
- `git grep -n "improvement_observations_instructions" -- devscene-flow-host/tests devscene-flow-host/src` prints nothing. `devscene-flow-host/README.md` still names the file; Task 16 corrects it.
