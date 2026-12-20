### Task 13 — Hold the fix graph to the documents it duplicates

**Goal:** Run the harness's agreement checks over `user_review_fixes`, so a change to the loop's document or to the graph alone fails a test.

**Depends on:** Task 4 (the graph), Task 5 (`entry_loop.FUNCTIONS` holds `check_review_limit`) and Task 9 (`host/fix_item_row.py` → `FIX_ITEMS_FLOW` and `fix_item_row(number)`).

The graph restates `plugin/instructions/unit_loop_core.md`. Its `### Per-unit review step` gives the limit as `iteration >= 5`, and row `UR-A` of its `## Substitution table` gives the row's paths and first line. The paths themselves are rows of the `## Setup` table in `plugin/instructions/user_review_fixes_instructions_core.md`.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] Add the flow to `CORE_FOR_FLOW` with `unit_loop_core.md`, to `LOOP_FLOWS`, and to `_FUNCTION_TABLES` with `entry_loop.FUNCTIONS`. The existing cap, dispatch, function and park checks then apply as they are.
- [ ] Add a check `limit-guards-implement` for this flow: the `limit` node runs `check_review_limit`, every edge into `implement` leaves `limit`, and `spent` binds a stop with the reason `cap`. A missing node or outcome is a finding too, so a misrouted limit never passes.
- [ ] Add a check `fix-row-in-core`: `fix_item_row(1)`'s findings folder equals `<per_item_findings_root>` of that `## Setup` table followed by `item_<K>/`, and its `review_first_line` occurs in row `UR-A`. A table or row that yields nothing is a finding.
- [ ] `test_core_agreement.py`: add the graph to `_real_graphs()` under `user_review_fixes`, which changes no result while no phase-table row names it; Task 14 adds the row and updates the cases it changes. Load the shipped graph and expect no finding, plus one planted violation for each clause of the two new checks, with its exact text.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes.
- The module docstring numbers and describes the two new checks like the others.
