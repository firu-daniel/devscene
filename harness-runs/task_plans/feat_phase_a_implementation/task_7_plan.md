### Task 7 — A loop row owns a ledger entry: `flip_row_entry` and a ledger-aware `LoopDone`

**Goal:** A unit-loop row can own a flow-progress ledger entry (row `A` owns `A`). Once no readiness entry is open, the loop's new function `flip_row_entry` ticks that entry in a `ledger-flip` commit; and a drive's entry decision treats the row as done only when the index is all `[x]` **and** that ledger entry is resolved — so a resume that finds the index all `[x]` with `A` still `[ ]` walks to the flip instead of handing off with `A` open.

**The contract this task fixes for later tasks.**
- `host/entry_loop.py` → `LoopRow` gains a last field `ledger_entry: str | None = None`. Task 10 builds row `A`'s `LoopRow` with `ledger_entry="A"`, taken from a new `records/ledger.py` constant `IMPLEMENTATION_ENTRY: Final = "A"` this task adds beside `PLANNING_ENTRIES`.
- `host/entry_loop.py` → `FLIP_ROW_ENTRY: Final = "flip_row_entry"`, and `FUNCTIONS[FLIP_ROW_ENTRY] == COMMITTED_OUTCOME`. Task 1's graph binds this name on its `close` node; Task 8's generator imports it; Task 11 binds `FUNCTIONS` as the flow's function table.
- `host/loop_entry.py` → `decide_loop_entry` / `loop_resolved` keep their signatures. Task 10's resolved check is `loop_resolved(walker, worktree, state_dir, branch, row)`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py` — `IMPLEMENTATION_ENTRY`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py` — `flip_ledger_entry`'s admitted entry set and refusal message, the `records.ledger` import, module docstring
- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` — `LoopRow.ledger_entry`, `FLIP_ROW_ENTRY`, `FUNCTIONS`, `EntryLoopFunctions`, module docstring
- `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py` — `decide_loop_entry`, module docstring
- `devscene-flow-host/tests/test_commit_points.py` — `test_an_unknown_entry_is_refused`, and one new case
- `devscene-flow-host/tests/test_entry_loop.py`
- `devscene-flow-host/tests/test_loop_entry.py`

**Work:**

- [ ] `host/commit_points.py` → `flip_ledger_entry` stays the one ledger writer and grows to a loop row's entry. Today it opens with `if entry not in PLANNING_ENTRIES: raise ValueError(f"flip_ledger_entry takes P1, P2 or P3, not '{entry}'")`, which would refuse `A`. Import `IMPLEMENTATION_ENTRY` beside `PLANNING_ENTRIES` from `records/ledger.py` (its owner; this task adds it, per the contract above — never a second `"A"` literal), add a module constant `_FLIPPABLE_ENTRIES: Final = (*PLANNING_ENTRIES, IMPLEMENTATION_ENTRY)`, guard on it, and change the refusal to exactly `flip_ledger_entry takes P1, P2, P3 or A, not '<entry>'`. Restate the module docstring's `flip_ledger_entry` bullet to say it flips a planning entry or a loop row's ledger entry (`IMPLEMENTATION_ENTRY`), and its **Deliberately not covered** "which artifact a step owes" bullet to name `host/entry_loop.py` → `flip_row_entry` beside `host/planning_functions.py` as a caller. `tests/test_commit_points.py`: `test_an_unknown_entry_is_refused` asserts the new message for `P4`; add a case planting `- [ ] A. x` that `flip_ledger_entry(…, "A")` returns `True` and the line reads `- [x] A. x`.
- [ ] `EntryLoopFunctions.run` for `flip_row_entry`, handled **before** the readiness read that the other functions share: `row.ledger_entry` `None` is `Failed("agent", "flip_row_entry at '<node>': row <row> owns no ledger entry")`; an index whose `first_open_unit` is not `None` is `Failed("agent", "flip_row_entry at '<node>': <index> keeps a [ ] entry")`; otherwise run `commit_points.flip_ledger_entry(repo_root, state_dir, branch, entry)` (widened above) through `asyncio.to_thread`, then **always** `commit_points.commit_artifact(wrapper, repo_root, "ledger-flip", entry=entry, push=False)` — even when the flip changed nothing, so a tick a crashed call left uncommitted still lands, as `host/planning_functions.py` → `PlanningFunctions._flip_ledger` does — mapped by `commit_outcome(landed_wrong_reason(result, flip=None))`. `CommitPointError` / `RecordError` keep the existing `commit_failure` mapping. On `committed`, narrate one line `<row>: ledger entry <entry> ticked: <sha> <subject>`, `<sha>` `not reported` when the call printed none. Update `host/entry_loop.py`'s module docstring *"The rule:"* and *"Deliberately not covered"* to say this, in the existing style (`.claude/context/devscene-flow-host.md` → `## Shared code and constants`).
- [ ] `decide_loop_entry`: keep the order — open question, answered function park, then the index (`harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger as all done"*). With no `[ ]` entry: `LoopDone` when `row.ledger_entry` is `None` or its mark in `records/ledger.py` → `read_ledger_entries` is resolved (`RESOLVED_VALUES`); otherwise `StartLoop(PICK_NODE)` — `pick` then answers `done` and the graph routes to the flip. A ledger with no line for the entry counts as open (the flip's commit then parks it). `loop_resolved` still holds exactly when this returns `LoopDone`. Update `host/loop_entry.py`'s module docstring *"The rule:"* and *"Deliberately not covered"* to match, in the same style.
- [ ] `tests/test_entry_loop.py`: `flip_row_entry` on a row with no entry and on an index with a `[ ]` entry each fail with the exact message and run no wrapper; with the entry `[ ]` it ticks the planted ledger line and calls the wrapper once with `--artifact ledger-flip --entry A` and no `--push`; with the entry already `[x]` it still calls the wrapper, and an exit-3 return is `committed`; a landed-wrong result is `landed_wrong`. Plant the wrapper the way the suite already plants one (`tests/loop_plants.py` or the suite's own helpers — read them first).
- [ ] `tests/test_loop_entry.py`: index all `[x]`, row entry `A` `[ ]` → `StartLoop("pick")` and `loop_resolved` false; entry `[x]` → `LoopDone` and true; a row with `ledger_entry=None` → `LoopDone` as today; an open question raised by a graph node still wins over all of these.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` passes, the `A` case and the new refusal message included.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_entry.py` passes.
- `planning_functions.py` is not edited: the flip reuses `flip_ledger_entry` and `commit_artifact` from `host/commit_points.py` and adds no second ledger writer.
- `grep -n "takes P1, P2 or P3" devscene-flow-host/src devscene-flow-host/tests -r` prints nothing.
