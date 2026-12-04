### Task 15 — Remove the run-mode readers from `records/ledger.py`

**Goal:** `devscene-flow-host/src/devscene_flow_host/records/ledger.py` stops reading the `## Run mode` block's `- skipped:` and `- ignored:` lines. It keeps its readers of the planning marks, the ledger entries and the graph hash, and it keeps `RUN_MODE_HEADING`, the heading literal the graph-change gate writes under. A ledger written before this branch, still carrying `Source:`, `- skipped:` and `- ignored:` lines, reads exactly as before for every reader that remains.

**Depends on:**
- Task 13, which removed the last caller of `read_run_mode`, `RunMode`, `RunModeUnresolved` and `parse_skipped`.
- Task 14, which removed the last caller of `read_run_mode_entries`, `RunModeEntries`, `IgnoredEntry` and `IGNORED_PREFIX`.
- Task 3, which fixed the block. Its heading stays exactly `## Run mode`. Its data lines are `- phases: …` and `- remote-skipped: …`, plus the run driver's `- graph-hash: sha256:<64 hex>`.

**Where this task stops.**
- `host/graph_change.py` keeps importing `GRAPH_HASH_PREFIX`, `RUN_MODE_HEADING`, `ledger_path`, `read_recorded_graph_hash` and `require_ledger` unchanged. Its docstring is Task 16's.
- The README's **Records.** paragraph is Task 16's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/tests/test_ledger.py`

**Work:**

- [ ] **Delete the run-mode readers.**
  - Delete `RunMode`, `RunModeUnresolved`, `IgnoredEntry`, `RunModeEntries`, `parse_skipped`, `read_run_mode`, `_ledger_skipped` and `read_run_mode_entries`.
  - Delete the constants only they use: `_SKIPPED_PREFIX`, `IGNORED_PREFIX`, `_SKIPPED_COMMENT`, `_IGNORED_REASON`, `_TRAILING`.
  - Delete the `_RUN_MODE_HEADING` alias, and have `_run_mode_lines` compare against `RUN_MODE_HEADING`.
  - Remove any import (`Literal`) the deletions leave unused.
- [ ] **The module docstring.** Rewrite it for what the module now reads:
  - `read_planning_marks` and `read_ledger_entries`, as now;
  - `read_recorded_graph_hash`, reading the last `GRAPH_HASH_PREFIX` line inside the section opened by a line equal to `RUN_MODE_HEADING` and closed by the next `## ` line, as now;
  - `require_ledger`, as now.
  
  Add one sentence: the section may also carry lines this module reads for nobody (`- phases:`, `- remote-skipped:`, and on a ledger written before the run mode was removed `Source:`, `- skipped:`, `- ignored:`), and every reader skips them.

  Under **Deliberately not covered**, drop the two run-mode bullets (the `📌 Run mode:` formatting and the closed directive set). Keep "The ledger's other blocks."
- [ ] **`tests/test_ledger.py`: delete.**
  - Delete every case of `read_run_mode`, `parse_skipped` and `read_run_mode_entries`.
  - Delete their imports and `_NO_SKIPPED_LINE` / `_NO_RECORD`.
  - Restate the module docstring's rule for the readers that remain.
  - Keep every planning-marks, entries, graph-hash and `require_ledger` case unchanged.
- [ ] **`tests/test_ledger.py`: add.** One case over a planted pre-branch ledger whose `## Run mode` section reads, in order:
  ```
  Source: state/task_prompts/feat_x_task_prompt.md → `### Run mode`
  - skipped: architecture
  - ignored: skip the docs (not a planning entry)
  - phases: parity=false, qa=false, docs=false
  - remote-skipped: none
  - graph-hash: sha256:<64 lowercase hex of your choosing>
  ```
  followed by entries including `- [-] A2g.` and `- [-] A2f.`. Assert, from literals written here:
  - `read_recorded_graph_hash` returns that digest;
  - `read_ledger_entries` reports `A2g` and `A2f` with mark `-`;
  - `read_planning_marks` is unaffected by the block's lines.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger.py` passes. This task edits that file.
- `git grep -n -e read_run_mode -e RunMode -e parse_skipped -e IgnoredEntry -e IGNORED_PREFIX -e _SKIPPED_PREFIX -- devscene-flow-host/src devscene-flow-host/tests` prints nothing.
- `git grep -n -F 'RUN_MODE_HEADING: Final = "## Run mode"' -- devscene-flow-host/src/devscene_flow_host/records/ledger.py` still prints its line.
