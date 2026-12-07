# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's fix names two tree guards it neither creates nor edits** — refers to review finding #1. File: `harness-runs/code_reviews/feat_phase_a_implementation_code_review/finding_1.md`.
   The closing `Verification:` paragraph says *"The change reaches `devscene-flow-host/src/devscene_flow_host/**`, so also run the tree guards `bash scripts/python-service.sh --package devscene-flow-host test tests/test_boundary.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_layers.py`."* The fix does not create or edit either file. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 says: *"No plan names a tree guard the task neither creates nor edits … the guard run is the loop's, never the plan's."* Point 7 already makes the unit select and run those guards from `treeGuards`, so the plan must not name them. Naming `tests/test_loop_prompts.py` is allowed, because the fix edits that file.
   **Class:** Wrong build
   **Failure:** If the `layer-implementer` follows `finding_1.md`'s `Verification:` paragraph as written, then the plan it is following names a test run that point 4 forbids — `tests/test_boundary.py` and `tests/test_layers.py`, neither of them a file the fix touches.
   **Fix:** In `finding_1.md`, delete the sentence *"The change reaches `devscene-flow-host/src/devscene_flow_host/**`, so also run the tree guards … `tests/test_layers.py`."* Keep the `tests/test_loop_prompts.py` run and the closing *"The full suite runs in the Run gates phase."*

2. **Finding 2's fix names two tree guards it neither creates nor edits** — refers to review finding #2. File: `harness-runs/code_reviews/feat_phase_a_implementation_code_review/finding_2.md`.
   The last paragraph says *"The change reaches `devscene-flow-host/src/devscene_flow_host/**`, so run the tree guards `bash scripts/python-service.sh --package devscene-flow-host test tests/test_boundary.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_layers.py`."* The fix only edits a docstring in `engine_run.py`, so it neither creates nor edits either guard file. This breaks the same rule as entry 1 (`unit_loop_core.md` → `## The test-run rule` point 4). The finding is graded Nice to Have, but its fix loop still runs it, so the forbidden run still happens.
   **Class:** Wrong build
   **Failure:** If the `layer-implementer` follows `finding_2.md`'s last paragraph as written, then the plan it is following names a test run that point 4 forbids — `tests/test_boundary.py` and `tests/test_layers.py`, neither of them a file the fix touches.
   **Fix:** In `finding_2.md`, cut the last paragraph down to *"No test asserts this docstring, so no test file runs for this fix."* by deleting the sentence that names the tree guards.

## Should Fix

## Nice to Have
