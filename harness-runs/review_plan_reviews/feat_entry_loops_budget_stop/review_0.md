# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's fix runs two test files the fix neither creates nor edits** — refers to review finding #1. Offending file: `harness-runs/code_reviews/feat_entry_loops_budget_stop_code_review/finding_1.md`.
   Finding 1's fix edits `host/loop_prompts.py` and `host/loop_exits.py` and adds two files under `host/loop_templates/`. It creates and edits no test file. Its closing paragraph still says *"Run that file and `tests/test_loop_prompts.py`, the two files this fix's modules are tested by, each on its own from the repository root"*, then gives two commands: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py` and `… test tests/test_loop_prompts.py`. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 1 says no unit runs a test file it did not create or edit, and point 4 says no finding fix names one. The fixture does the opposite: `plugin/samples/sample_code_review/finding_1.md` names a test run only because that fix edits the test file (*"That test file is one this fix edits, so it is the only test the fix runs"*). The tree guards this change selects (`tests/test_boundary.py`, `tests/test_layers.py`) are the loop's to run under point 7, never the finding's to name.
   **Class:** Wrong build
   **Failure:** If the implementer of the Finding 1 unit follows the fix as written, then it runs `tests/test_loop_exits.py` and `tests/test_loop_prompts.py` through `python-service.sh … test`, two test files its unit neither created nor edited, which `## The test-run rule` points 1 and 4 forbid.
   **Fix:** In `finding_1.md`, delete the sentence *"Run that file and `tests/test_loop_prompts.py`, the two files this fix's modules are tested by, each on its own from the repository root:"* and the two fenced command blocks after it. Keep the sentence saying the existing exact-body cases in `devscene-flow-host/tests/test_loop_exits.py` assert the rendered park text, but reword it to state no run, for example: *"The existing exact-body cases in `devscene-flow-host/tests/test_loop_exits.py` assert the rendered park text, which this fix leaves byte-identical; the fix edits no test file, so it runs none, and the full suite runs in the Run gates phase."* There is one alternative. If the author wants the fix to carry its own evidence, the fix can add a case to `tests/test_loop_exits.py`, naming the case and its expected literal. That file then becomes one the fix edits and may be named for its run.

2. **Finding 2's fix runs a test file the fix neither creates nor edits** — refers to review finding #2. Offending file: `harness-runs/code_reviews/feat_entry_loops_budget_stop_code_review/finding_2.md`.
   Finding 2's fix edits only the module docstring of `host/loop_exits.py` (*"This is a docstring edit and changes no behaviour"*). It then says *"The fix owes no test run beyond the module's own file:"* and gives `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py`. The fix does not create or edit that test file, so naming it breaks `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4, as in item 1.
   **Class:** Wrong build
   **Failure:** If the implementer of the Finding 2 unit follows the fix as written, then it runs `tests/test_loop_exits.py` through `python-service.sh … test`, a test file its unit neither created nor edited, which `## The test-run rule` points 1 and 4 forbid.
   **Fix:** In `finding_2.md`, replace *"The fix owes no test run beyond the module's own file:"* and the fenced command after it with *"The fix edits no test file, so it runs none; the full suite runs in the Run gates phase."*, as `finding_3.md` already says for its README edit.

## Should Fix

_None._

## Nice to Have

_None._
