### Task 7 — Create the five Phase D entries in the flow host's ledger, and name the one it owns

**Goal:** Make a ledger the run driver creates carry the five entries with the docs entry seeded by its flag, and give the statistics entry a constant the driver can flip.

**Depends on:** Task 3, whose template block this task copies. Its Phase D lines, in order, are `Dd.`, `Ds.`, `Do.`, `Dc.` and `D.`, in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → **Task engine**.

**Where this task stops.** No row owns `Ds` yet; Task 13 adds it. Task 8 reads the constant's literal from this module with a regular expression, so it stays on one line in the form below.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py`
- `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md`
- `devscene-flow-host/tests/test_ledger.py`
- `devscene-flow-host/tests/test_commit_points.py`
- `devscene-flow-host/tests/test_ledger_creation.py`

**Work:**

- [ ] **The constant.** `STATISTICS_ENTRY: Final = "Ds"` in `records/ledger.py` after `RUN_GATES_ENTRY`, with the comment form its neighbours use.
- [ ] **The flip.** `STATISTICS_ENTRY` joins `_FLIPPABLE_ENTRIES` in `host/commit_points.py`. The refusal text ends `C2f, C, G or Ds, not '<entry>'`, and the module docstring names the entry.
- [ ] **The template and its seeding.** `ledger_templates/task.md` becomes the §1.3 block, byte for byte. `SEEDED_BY_PHASE["task"]` gains `"docs": ("Dd",)`. The docstring's `SEEDED_BY_PHASE` rule covers §1.3's items 1–4 and says `phases.docs` reaches `Dd`.
- [ ] **The tests.**
  - `test_ledger_creation.py`: `_ALL_OFF_LEDGER` carries the five lines with `Dd` `[-]`. One new case renders `docs` `true` and finds `Dd`, `Ds`, `Do`, `Dc` and `D` in that order, each `[ ]`. The remote-skipped case, which has `docs` on, still seeds `E` alone.
  - `test_ledger.py`: the planted task-engine ledger and its expected entries carry the five ids, and the constant is asserted.
  - `test_commit_points.py`: the two refusal texts, and one case that flips `Ds` and leaves `D` open.

**Verification:**

- The three test files pass, `test_the_task_template_file_is_the_section_1_3_task_engine_block` among them.
- Every expected ledger line is a literal in the test, never read from the template.
