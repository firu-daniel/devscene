### Task 4 — Name the Run gates row's ledger entry, `RUN_GATES_ENTRY`

**Goal:** Give the flow host one named constant for the task ledger's `G` entry, so the Run gates row (Task 14), its flip (Task 10) and the watcher's mirror test (Task 5) all read one spelling.

**Where this layer stops.** This task adds the constant and its test only. It owns no row: `host/phases.py` gains the Run gates `Phase` in Task 14. Task 5 (`cli`) reads this constant's value through `cli/test/watcher-planning-driver.test.mjs`, which holds the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` to the flow host's entries. That is why Task 5 ships after this task.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/tests/test_ledger.py`

**Work:**

- [ ] `records/ledger.py`: add `RUN_GATES_ENTRY: Final = "G"` after `SKEPTIC_REVIEW_ENTRIES`, with a one-line comment naming the template line it reads: `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, *"`- [ ] G.      Run gates passed …`"*. Follow the existing constants' comment form.
- [ ] `tests/test_ledger.py`: one case that `read_ledger_entries` over a planted task ledger carrying the template's `G.` line yields an entry whose `id` equals `RUN_GATES_ENTRY`, with the expected id written as the literal `"G"`, never taken from the reader's output.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger.py` passes.
- The constant sits beside its siblings and is imported, never retyped, by every later task (`.claude/context/devscene-flow-host.md` → `## Shared code and constants`).
