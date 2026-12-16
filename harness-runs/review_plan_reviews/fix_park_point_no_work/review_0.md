# Review plan meta-review — iteration 0

## Must Fix
1. **`finding_1.md` tells the fixer to run tree guards it neither creates nor edits** — refers to review finding #1. File: `harness-runs/code_reviews/fix_park_point_no_work_code_review/finding_1.md`.
   The closing `Verification:` paragraph says: *"The change reaches `devscene-flow-host/src/devscene_flow_host/**`, so also run the tree guards `tests/test_boundary.py` and `tests/test_layers.py` the same way."* The fix edits neither file. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 says *"No plan names a tree guard the task neither creates nor edits … the guard run is the loop's, never the plan's"*, and it applies this to code-review findings by name. Point 7 already selects these guards from the unit's changed paths, so the sentence adds nothing the loop needs and breaks a rule the loop enforces. Naming `tests/test_loop_prompts.py` is allowed, because the fix edits it.
   **Class:** Wrong build
   **Failure:** If the implementer follows `finding_1.md`'s `Verification:` paragraph, then it runs a test the plan names, `tests/test_boundary.py` and `tests/test_layers.py`, which `## The test-run rule` point 4 forbids a finding to name.
   **Fix:** In `finding_1.md`, delete the sentence *"The change reaches `devscene-flow-host/src/devscene_flow_host/**`, so also run the tree guards `tests/test_boundary.py` and `tests/test_layers.py` the same way."* Keep the `tests/test_loop_prompts.py` run and the closing *"The full suite runs in the Run gates phase."*

2. **`finding_2.md` names ten tree-guard test files and asks for them to be run, though the fix edits no test file** — refers to review finding #2. File: `harness-runs/code_reviews/fix_park_point_no_work_code_review/finding_2.md`.
   The `Verification:` paragraph lists ten commands, from `npm test --workspace cli -- test/workflow-park-point-corpus.test.mjs` to `npm test --workspace cli -- test/no-container-home-paths.test.mjs`. Each is a `treeGuards` entry, and the fix (one sentence removed from `plugin/agents/layer-implementer.md`) creates and edits none of them. Point 4 of the same rule forbids this. The loop's own point 7 runs whichever guards the changed path selects.
   **Class:** Wrong build
   **Failure:** If the implementer follows `finding_2.md`'s `Verification:` paragraph, then it runs ten test files the unit neither created nor edited, as a plan instruction that `## The test-run rule` point 4 forbids.
   **Fix:** In `finding_2.md`, replace the whole `Verification:` paragraph with *"Verification: no test file is created or edited; the full suite runs in the Run gates phase."*, or drop it. Name no tree guard.

3. **`finding_3.md` asks for the same tree-guard runs, by reference and by example** — refers to review finding #3. File: `harness-runs/code_reviews/fix_park_point_no_work_code_review/finding_3.md`.
   The `Verification:` paragraph says *"run the same tree-guard single files that `finding_2.md` lists for this file … (for example `npm test --workspace cli -- test/agent-return-schemas.test.mjs`)"*. The fix creates and edits no test file. This is the same breach of point 4 as item 2, and severity does not matter: the fix loop acts on a Should Fix entry just as it does on a Must Fix.
   **Class:** Wrong build
   **Failure:** If the implementer follows `finding_3.md`'s `Verification:` paragraph, then it runs `test/agent-return-schemas.test.mjs` and the other guards `finding_2.md` lists, test files the unit neither created nor edited, which `## The test-run rule` point 4 forbids a finding to name.
   **Fix:** In `finding_3.md`, replace the `Verification:` paragraph with *"Verification: no test file is created or edited; the full suite runs in the Run gates phase."*, or drop it. The paragraph must not point at `finding_2.md`'s list, which item 2 removes.
