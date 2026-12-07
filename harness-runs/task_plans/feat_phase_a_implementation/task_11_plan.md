### Task 11 — Core agreement holds a loop flow and the new graph

**Goal:** `tests/core_agreement.py` can hold a unit-loop graph to the documents it duplicates, and the shipped `task_implementation` graph passes every check — so check 15 can accept its phase-table row when Task 12 adds it.

**Depends on:**
- Task 1's graph `cli/templates/scripts/flows/task_implementation.graph.json`, flow `task_implementation`: dispatch node `implement` (agent `layer-implementer`, no `promptSource`), function nodes `pick` (`pick_entry`), `advance` (`advance_layer`), `commit` (`commit_entry`, routing `landed_wrong` to `<ask>` at itself), `push` and `close_push` (`push_branch`, routing `push_held` to `<ask>` at themselves) and `close` (`flip_row_entry`, routing `landed_wrong` to `<ask>` at itself), every function node routing `error` to `<ask>` at itself; counters `layer` 20, `iteration` 5, `redo` 2; no `findingsFolder`, no round node, no `RouteEdge.ledger`.
- Task 7: `host/entry_loop.py` → `FUNCTIONS` holds `pick_entry`, `advance_layer`, `commit_entry`, `push_branch` and `flip_row_entry`, and exports `COMMIT_ENTRY` and `FLIP_ROW_ENTRY`.

**Why the checks need a loop-flow branch.** A loop graph's prompts are `host/loop_templates/`'s, built by `LoopPromptBuilder`, not cut from a core's fenced blocks, so check 10 `prompt-source-in-core` cannot hold it; and its `iteration` cap is the unit loop's per-unit review cap, stated in `plugin/instructions/unit_loop_core.md` → `### Per-unit review step` (*"If `iteration >= 5`, `<escalate>`"*), not in a `## Setup (once per session)` step 4, so check 7 must read it there.

**Where this task stops.** `host/phases.py` is Task 12's; the generator and the shipped-file equality are Task 8's.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `CORE_FOR_FLOW` gains `"task_implementation": "plugin/instructions/unit_loop_core.md"`; `_FUNCTION_TABLES` gains `"task_implementation": entry_loop.FUNCTIONS`; a new `LOOP_FLOWS: Final = frozenset({"task_implementation"})`; `_OWED_PARK` gains `COMMIT_ENTRY: LANDED_WRONG_OUTCOME` and `FLIP_ROW_ENTRY: LANDED_WRONG_OUTCOME` (check 14), imported from their owners.
- [ ] For a flow in `LOOP_FLOWS`: check 7 compares `counters.iteration.cap` with every `` `iteration >= <N>` `` in the core's `### Per-unit review step` section (that heading up to the next `### `), refusing with a finding when the section yields none, in the wording `_cap_violations` uses; and check 10 is replaced by a new check 16 `loop-dispatch`: every dispatch node's `agent` is `loop_prompts.IMPLEMENTER_AGENT` or `loop_prompts.REVIEWER_AGENT` and declares no `promptSource`, reported at `nodes.<id>.agent` / `nodes.<id>.promptSource`. Every other check runs as for any flow. Update the module docstring's check list (check 16, the loop-flow branch of check 7) in its existing style.
- [ ] `test_core_agreement.py`: load the shipped graph read-only (beside `_GRAPH` and `_SETUP_GRAPH`); assert `core_agreement_violations(graph, _REPO_ROOT) == []`; add it to the `graphs` mapping every `phase_table_violations` call passes, so Task 12's row finds its graph. Negative cases on a copy of its JSON, one per clause, each asserting the exact `Violation`: a loop-flow `iteration` cap of 4; a dispatch node with agent `task-plan-writer`; a dispatch node declaring a `promptSource`; `commit` with its `landed_wrong` outcome removed.
- [ ] Update the test file's header to name the third graph and the loop-flow checks.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, the planning and setup graphs' existing cases unchanged.
