### Task 1 — Name the folder a round's test-fix reviews go in

**Goal:** Give the flow host one owner for the per-fix review folder of a Run gates round, `<state_dir>/test_fix_point_reviews/<branch>_<gate_key>_round_<j>/`, so the round's reviewed fix loop (Task 3) counts and commits the review files the layer reviewer writes there.

**Where this layer stops.** This task adds a path function and its constant. It reads no file and decides nothing. Task 3 builds the round's `LoopRow` over it, adding `item_{n}/`. Task 11 holds the value to the cores' `<test_fix_findings_root>` row. A task run's fixes stay unreviewed, so nothing for the task run calls it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/test_fix_plans.py`
- `devscene-flow-host/tests/test_test_fix_plans.py`

**Work:**

- [ ] `test_fix_plans.py`: add `TEST_FIX_POINT_REVIEWS_DIRECTORY: Final = "test_fix_point_reviews"` and `test_fix_findings_root(state_dir: str, branch: str, gate_key: str, j: int) -> str`, returning `PurePosixPath(state_dir, TEST_FIX_POINT_REVIEWS_DIRECTORY, f"{branch}_{gate_key}_round_{j}").as_posix() + "/"`, built the same way as `test_fix_review_folder`. It must work with the literal templates `"{state_dir}"` and `"{branch}"` as arguments, as `host/fix_loop.py` → `gate_fix_row` passes them to the sibling functions.
- [ ] Docstring: name the function as the `<test_fix_findings_root>` row of `plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup` step 2 and `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2, `<state_dir>/test_fix_point_reviews/<branch>_<gate_key>_round_<gate_round>/`, with its trailing `/`.
- [ ] `test_test_fix_plans.py`: cases, with expected values written as literals: `test_fix_findings_root("harness-runs", "feat_x", "review_2", 3)` is `"harness-runs/test_fix_point_reviews/feat_x_review_2_round_3/"`; with `"task"` it is `"harness-runs/test_fix_point_reviews/feat_x_task_round_3/"`; with the templates `"{state_dir}"` and `"{branch}"` it is `"{state_dir}/test_fix_point_reviews/{branch}_review_2_round_3/"`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_test_fix_plans.py` passes.
- `grep -n '"test_fix_point_reviews"' devscene-flow-host/src/devscene_flow_host/records/test_fix_plans.py` shows exactly one line, the `TEST_FIX_POINT_REVIEWS_DIRECTORY` assignment, so the folder name is a string literal only there. The docstring line naming `<state_dir>/test_fix_point_reviews/…` carries no quoted literal and is not a hit.
