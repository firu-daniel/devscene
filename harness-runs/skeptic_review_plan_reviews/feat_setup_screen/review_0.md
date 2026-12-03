# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's fix names the tree guards it will run** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_setup_screen_skeptic_review/finding_1.md`.
   The last paragraph of the finding reads: "This fix edits one test file, `tests/test_setup_run.py`, so that is the test file it runs, together with the tree guards `tests/test_boundary.py` and `tests/test_layers.py` that a change under `devscene-flow-host/src/devscene_flow_host/**` selects." The fix neither creates nor edits those two guard files. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 says: "No plan names a tree guard the task neither creates nor edits … the guard run is the loop's, never the plan's". It also says every reviewer raises a breach as a Must Fix. Running the fix's own edited test file is allowed. Naming the guards is the breach.
   **Class:** Wrong build
   **Failure:** If the implementer follows finding_1.md's closing paragraph, then it runs `tests/test_boundary.py` and `tests/test_layers.py` because the finding told it to. Those are test files the fix neither creates nor edits, which `## The test-run rule` point 4 forbids a plan to name. Their selection should come only from point 7's changed-path match.
   **Fix:** In `finding_1.md`, replace that paragraph with one that names only the fix's own edited test file, for example: "This fix edits one test file, `devscene-flow-host/tests/test_setup_run.py`, and that is the test file it runs." Do not mention tree guards.

2. **Finding 2's fix names the tree guards it will run** — refers to review finding #2. File: `harness-runs/skeptic_reviews/feat_setup_screen_skeptic_review/finding_2.md`.
   The last paragraph of the finding reads: "It creates and edits no test file, so the fix runs no test file of its own. It runs only the tree guards `tests/test_boundary.py` and `tests/test_layers.py`, which a change under `devscene-flow-host/src/devscene_flow_host/**` selects." This breaks the same rule as entry 1: `unit_loop_core.md` → `## The test-run rule` point 4 forbids a plan to name a tree guard the task neither creates nor edits. The word "only" also limits the unit's runs in the plan's own words, which point 4 says no plan sentence may do to point 7.
   **Class:** Wrong build
   **Failure:** If the implementer follows finding_2.md's closing paragraph, then it runs `tests/test_boundary.py` and `tests/test_layers.py` because the finding told it to. Those are test files the fix neither creates nor edits, which `## The test-run rule` point 4 forbids a plan to name.
   **Fix:** In `finding_2.md`, replace the last two sentences of that paragraph with "It creates and edits no test file, so the fix runs no test file of its own." Do not mention tree guards.

## Should Fix
None.

## Nice to Have
None.
