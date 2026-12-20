# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 3 deletes constants a committed test requires, on a premise that is false** — refers to review finding #3. Offending file: `harness-runs/code_reviews/feat_user_review_fix_plan_driver_code_review/finding_3.md`.
   The finding says the twelve constants are used by "no module and no test", that "no check compares" them with the graph, and that "a renamed node would leave a wrong constant behind unnoticed". `devscene-flow-host/tests/test_fix_plan_graph.py` → `test_every_owned_name_is_the_shipped_graphs` does compare them. It reads the module's names through `vars(fix_plan_graph)`, so a search for each constant's name does not find it. It asserts that the `_NODE` constants equal `set(graph.nodes)` and that the `_BINDING` constants equal `<ask>`, `<questions_ask>`, `<escalate>` and `<fix_plan_done>`. A renamed node therefore fails that test today.

   A probe, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_review_probe.py`, removed the twelve names in memory and ran that file's unparametrized cases. All passed before the removal. After it, `test_every_owned_name_is_the_shipped_graphs` failed with an `AssertionError`.

   The fix tells the implementer to delete the twelve lines and names no change to the test. Its **Verify** line runs `tests/test_fix_plan_graph.py`, which the fix neither creates nor edits, so it also asks for a test run `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 forbids.
   **Class:** Wrong build
   **Failure:** If the implementer does "delete those twelve lines from `fix_plan_graph.py`", then `test_every_owned_name_is_the_shipped_graphs` fails.
   **Fix:** Drop the finding. Remove `finding_3.md`, its `### 3.` pointer under `## Should Fix` in `harness-runs/code_reviews/feat_user_review_fix_plan_driver_code_review.md`, and its `**Finding 3**` readiness entry. In that index's `## Context`, replace the sentence "The new-export caller check found twelve constants nothing imports, which are Finding 3." with one saying that the twelve constants no module imports are held to the shipped graph by `test_every_owned_name_is_the_shipped_graphs`, so none became a finding. Findings 1, 2 and 4 keep their numbers.
