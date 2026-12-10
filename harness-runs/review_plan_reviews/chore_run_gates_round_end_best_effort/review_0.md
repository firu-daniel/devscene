# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's fix tells the fixer to run a test file and two tree guards that the fix does not create or edit** — refers to review finding #1. Offending file: `harness-runs/code_reviews/chore_run_gates_round_end_best_effort_code_review/finding_1.md`.
   The fix edits only the module docstring of `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` ("edit only the module docstring … Change no code and no narration literal"). It creates or edits no test file. But its closing paragraphs then say:
   - *"Verify the edit with the layer's own single-file command, run from the repository root: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_round.py`"*
   - *"Because the change reaches `devscene-flow-host/src/devscene_flow_host/**`, also run the tree guards `tests/test_boundary.py` and `tests/test_layers.py` in the same form, as `devscene.config.json` → `treeGuards` requires."*

   Two rules in `/Users/daniel/Work/devscene/plugin/instructions/unit_loop_core.md` → `## The test-run rule` forbid this:
   - **Point 4:** no finding fix names a test file the unit neither creates nor edits. `tests/test_gate_round.py` is such a file.
   - **Point 4 also:** no plan names a tree guard the task neither creates nor edits, because *"the guard run is the loop's, never the plan's"*.

   Point 7 already makes the loop select and run `tests/test_boundary.py` and `tests/test_layers.py` when the changed path matches their `covers` globs, so the fix gains nothing by naming them. Finding 2's verification step is fine: it runs only the two test files that fix edits.
   **Class:** Wrong build
   **Failure:** If the code-review fix loop's implementer follows `finding_1.md`'s step "Verify the edit with … `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_round.py`", then it runs a test file its unit neither created nor edited, which `## The test-run rule` point 1 forbids.
   **Fix:** In `finding_1.md`, delete both paragraphs after the second replacement bullet: the one opening "Verify the edit with the layer's own single-file command" (with its fenced command) and the one opening "Because the change reaches". If the finding should still say something about verification, replace them with one sentence: the fix edits no test file, so it runs no test file of its own, and the tree guards are the loop's to select. Change nothing in the index.
