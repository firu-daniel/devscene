### Task 15 — Add the two review rows to the task engine's `PHASE_TABLES`

**Goal:** The run driver walks Phase A1.5 and Phase A2: `PHASE_TABLES["task"]` becomes `(PLANNING_PHASE, IMPLEMENTATION_PHASE, PARITY_REVIEW_PHASE, ARCHITECTURE_REVIEW_PHASE)`, so after Phase A the driver resolves or runs each review row and hands the engine session off at `Bg`. The driver's own command suites move with it.

**Depends on:**
- Task 4: `records/ledger.py` → `PARITY_REVIEW_ENTRIES == ("A1.5g", "A1.5f")`, `ARCHITECTURE_REVIEW_ENTRIES == ("A2g", "A2f")`.
- Task 12: `host/loop_rows.py` → `PARITY_REVIEW_FLOW == "task_parity_review"`, `ARCHITECTURE_REVIEW_FLOW == "task_architecture_review"`, both in `LOOP_ROWS`.
- Task 13: check 15 finds both graphs in `test_core_agreement.py`'s `graphs` mapping.
- Task 14: `run_engine` already drives both rows from a table built in a test.
- Task 1: the two graph files every `--flows` directory must now carry.

**Story-wide constraints this task acts on.** The row order is the ledger template's (`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`), so A2 runs only after A1.5 passed or was skipped. A new engine row changes the graph hash: a drive over a ledger recorded with the old hash parks once on the graph-change question — the suites' fresh drives record the new digest.

**Where this task stops.** The README is Task 16's; the documents of record are Tasks 17 and 18's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/drive_scripts.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`
- `devscene-flow-host/tests/test_run_driver_control.py`

**Work:**

- [ ] `phases.py`: `PARITY_REVIEW_PHASE: Final = Phase(PARITY_REVIEW_FLOW, PARITY_REVIEW_ENTRIES, "[parity-drive] ")` and `ARCHITECTURE_REVIEW_PHASE: Final = Phase(ARCHITECTURE_REVIEW_FLOW, ARCHITECTURE_REVIEW_ENTRIES, "[arch-drive] ")`, appended to `PHASE_TABLES["task"]` in that order; the docstring's *"Deliberately not covered"* still names the entries with no row yet (from `Bg` on).
- [ ] `tests/test_phases.py`: the task table's expected value, its flows and its entries become the four rows, written as literals.
- [ ] The run-driver suites and `drive_scripts.py`: every `_RUN_FLOWS` / `run_digest` flow list gains `task_parity_review` and `task_architecture_review`, so each planted `--flows` directory and graph digest carries them. A case whose drive now reaches the review rows: where its ledger is planted, mark `A1.5g` / `A1.5f` `[-]` and `A2g` / `A2f` `[x]` so it keeps testing what it tested, and expect `next: Bg`; where the setup row writes a fresh ledger (parity off, so `A1.5g` / `A1.5f` are `[-]` and `A2g` `[ ]`), its fake scenario gains one `architecture-reviewer` session returning `PASS`, and its expected narration gains `[run-drive] phase task_parity_review: resolved`, the `[arch-drive] ` lines and `hand-off: next Bg`.
- [ ] Update each suite's header sentence that names the hand-off entry (*"the hand-off is the entry after it, `A1.5g`"* and its siblings) to the new hand-off, in its existing words otherwise.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_phases.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_command.py` passes; the same for `tests/test_run_driver_walk.py` and `tests/test_run_driver_control.py`.
- Each new row's `flow` is a key of `tests/core_agreement.py` → `CORE_FOR_FLOW` and its entries are ids of the task block of `### 1.3 Templates`, so check 15 holds the four-row table (read, not run, here).

**Deviations from plan:**
- The Work bullet's fresh-ledger branch (a fake `architecture-reviewer` session returning `PASS`, the `[arch-drive] ` lines) had no case to act on: every drive in `test_run_driver_command.py`, `test_run_driver_walk.py` and `test_run_driver_control.py` plants its ledger, so each took the planted-ledger branch (`A1.5g` / `A1.5f` `[-]`, `A2g` / `A2f` `[x]`, `Bg` `[ ]`, `next: Bg`). `grep -rln "next: A1.5g\|hand-off: next A1.5g"` over `devscene-flow-host/tests` found no other suite still expecting the old hand-off.
- `tests/test_phases.py`'s planning-row literal is `("P1", "P2", "P3")`, taken from `records/ledger.py` → `PLANNING_ENTRIES` as the rule, and a new case pins `Bg` as owned by no row.
- Verification bullet 3 was met by reading: `CORE_FOR_FLOW` keys `PARITY_REVIEW_FLOW` and `ARCHITECTURE_REVIEW_FLOW`, and `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` lists `A1.5g`, `A1.5f`, `A2g`, `A2f` in that order before `Bg`.
