### Task 23 — Narrate a clean review from its index

**Goal:** A review row that ends with nothing to fix says so from its index's readiness list, not from the index being absent.

**Depends on:** Task 22 — `entry_loop.open_unit` reads the index for every row, and an absent index is a `RecordError`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`
- `devscene-flow-host/tests/test_loop_exits.py`

**Work:**

- [ ] `LOOP_PASSED_LINE` becomes `"{row}: {label} passed with no findings; nothing to fix"`.
- [ ] Replace `_unwritten_generator` with a read of the rendered index through `records/readiness.py` → `read_readiness`: a row with a `generator` whose index has no entry, open or ticked, narrates `LOOP_PASSED_LINE`; any other row, and a review whose entries are all ticked, narrates `LOOP_DONE_LINE`. A `RecordError` propagates, as the module's docstring says of every other read. The same line therefore serves the branch-review row when its index lists nothing.
- [ ] Update the docstring's first bullet. The other exits, and the rule that an escalation at `generate`, `answer`, `revise` or `meta` names `ReviewGenerator.label` whether or not the index is a file, do not change.
- [ ] `test_loop_exits.py`: `test_an_end_with_no_index_narrates_the_clean_pass` plants a clean index and asserts the new line; add one whose entries are all ticked, asserting the no-open-entry line. `_reviewer_error_with_index_on_disk` quotes a failure Task 20 removed; give it one the executor still returns, `Failed("agent", "architecture-reviewer FAIL names state/elsewhere.md, not <index>")`, and keep what the two cases assert.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py` passes.
- `git grep -n "no index to walk" -- devscene-flow-host/src devscene-flow-host/tests/test_loop_exits.py` returns no hit.
