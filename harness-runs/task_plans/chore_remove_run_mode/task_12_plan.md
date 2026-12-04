### Task 12 — Retire core-agreement check 4 and drop `skipped=` from the test callers of `open_walker`

**Goal:**
- `devscene-flow-host/tests/core_agreement.py` stops reading the deleted run-mode contract and stops importing `RUN_MODE_PREDICATE`. Check 4 `run-mode-id-known` is retired, and its number is not reused: the other checks keep theirs, since checks 11 and 12 are cited by number in `.claude/context/devscene-flow-host.md`.
- Every test that opens a walker stops passing `skipped=`.

Together these leave Task 13 free to remove `RUN_MODE_PREDICATE` and `open_walker`'s `skipped` keyword.

**Depends on:**
- Task 1, whose graph carries no `run_mode_skips_*` predicate, so check 4 had nothing left to check.
- Task 9, which deleted `plugin/instructions/run_mode_instructions.md`, the document the check read.

**Where this task stops.**
- `host/predicates.py` and `host/walking.py` are Task 13's. `open_walker` still accepts `skipped` after this task; nothing passes it.
- `docs/development.md`'s sentence listing "checks 4 `run-mode-id-known`, 5 …" is Task 18's.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_agent_prompts.py`
- `devscene-flow-host/tests/test_re_entry.py`
- `devscene-flow-host/tests/test_round_gates.py`

**Work:**

- [ ] **`core_agreement.py`.**
  - Delete `RUN_MODE_DOC`, `_CLOSED_SET_HEADING`, `_RUN_MODE_ROW`, `_run_mode_violations`, and the `from devscene_flow_host.host.predicates import RUN_MODE_PREDICATE` import.
  - `core_agreement_violations` starts from `_ledger_violations(graph, repo_root)` alone.
  - In the module docstring, replace the check-4 bullet with one line: "4 — retired; its number is not reused." The opening "eight checks" becomes "seven checks". Leave every other check's number and text unchanged.
  - Delete any `import re` or other import the removal leaves unused, since `ruff`'s `F` rules run over `tests`.
- [ ] **`test_core_agreement.py`.**
  - Delete `test_an_unknown_run_mode_id_is_found` and `test_a_renamed_closed_set_heading_refuses_to_pass`.
  - Remove `RUN_MODE_DOC` from the imports and from `_plant`'s tuple. `_plant` now copies "the two owner documents".
  - In the two prompt-source cases that use `"instructions/run_mode_instructions.md → …"` as an unlisted document, use `"instructions/mode_contract.md → …"` instead, with the expected violation's path changed to match. That document exists and is in neither list, so each case still tests what it tested.
  - The module docstring's "checks 4 `run-mode-id-known`, 5 …" list drops check 4.
- [ ] **The `open_walker` test callers.** Drop `skipped="none"` from every `open_walker(…)` call in `test_agent_prompts.py` (three calls), `test_re_entry.py` (one) and `test_round_gates.py` (three). Leave the "run-mode drive" docstrings in `test_re_entry.py` alone: that is GraphScene's execution mode.
- [ ] **Sweep.** Afterwards, `git grep -n -e run_mode -e RUN_MODE -e 'skipped=' -- devscene-flow-host/tests/core_agreement.py devscene-flow-host/tests/test_core_agreement.py devscene-flow-host/tests/test_agent_prompts.py devscene-flow-host/tests/test_re_entry.py devscene-flow-host/tests/test_round_gates.py` prints nothing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, including its cases over the real planning and setup graphs against the real documents, which now run with `run_mode_instructions.md` absent. This task edits that file.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_agent_prompts.py` passes. This task edits that file.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_re_entry.py` passes. This task edits that file.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_round_gates.py` passes. This task edits that file.
