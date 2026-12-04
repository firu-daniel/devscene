### Task 4 — Put the ledger nodes ahead of the screen and the `P0` mark after it in `task_setup.graph.json`

**Goal:** Route the shipped setup graph through ledger creation before the screen, and through the `P0` mark after it. The task prompt decided this: *"The ledger node runs before the screen."* `record_screened` then finds its ledger, and nothing taken from the task prompt is written before the screen.

**Depends on:**
- **Task 3**: `host/setup_functions.py` → `SETUP_FUNCTIONS` binds `write_ledger` (outcomes `written`, `present`) and `commit_ledger` (outcomes `committed`, `landed_wrong`).
- **Task 2**: `host/screen_functions.py` → `SCREEN_FUNCTIONS` binds `mark_screened` (outcome `marked`) beside the existing `commit_screened` (outcomes `committed`, `landed_wrong`).

Every function's failure outcome is `error`. `tests/core_agreement.py` holds the graph to these names:
- check 11 `function-bound`;
- check 12 `function-failure-resumes`: every `error` goes to an interrupt resuming at the node itself;
- check 14 `function-park-resumes`: `commit_ledger` owes a `landed_wrong` park resuming at itself, which Task 3 added.

**Where this layer stops.** This task edits the template graph only. The drive that hands the functions their `graph_files` and `remote_skipped`, and the flow host's suites that walk this real graph (`tests/test_setup_run.py`, `tests/test_engine_run.py`), are **Task 5**'s. Those suites go red between this task and Task 5 and are not this task's to run or fix. The self-adopted copy at `scripts/flows/task_setup.graph.json` is **Task 9**'s.

### Targets

- `cli/templates/scripts/flows/task_setup.graph.json`

**Work:**

- [ ] `vocabulary`: add the outcomes `written` and `marked` (`present`, `committed` and `landed_wrong` are already declared), and the functions `write_ledger`, `commit_ledger` and `mark_screened`. The graph stays `formatVersion` 6 and declares no ledger route edge: a setup row owns no ledger id (`devscene-flow-host/tests/core_agreement.py` → check 15).
- [ ] `nodes`, ledger first:
  - `check_task_prompt`'s `present` now goes `to` `write_ledger`.
  - New function node `write_ledger`, heartbeat `[setup · ledger] → write_ledger`: `written` and `present` → `commit_ledger`; `error` → binding `<ask>`, resume `write_ledger`.
  - New function node `commit_ledger`, heartbeat `[setup · ledger] → commit_ledger`: `committed` → `screen_plan`; `landed_wrong` and `error` → binding `<ask>`, resume `commit_ledger`.
- [ ] `nodes`, the mark last:
  - `commit_rescreened`'s `committed` and `clean` now go `to` `mark_screened`.
  - New function node `mark_screened`, heartbeat `[setup · screen] → mark_screened`: `marked` → `commit_marked`; `error` → `<ask>`, resume `mark_screened`.
  - New function node `commit_marked`, whose `function` is the existing `commit_screened`, heartbeat `[setup · screen] → commit_marked`: `committed` → `setup_done`; `landed_wrong` and `error` → `<ask>`, resume `commit_marked`.
  - Every other node and edge is unchanged.
- [ ] `description`: restate the walk in the file's own style.
  - The preflight, then the ledger written from the §1.3 template and config only and committed, then the screen cycle as today.
  - When `screen_plan` finds nothing left to screen, `commit_rescreened` commits the passed edits, then the screen entry is marked `[x]` and committed before `setup_done`.
  - Keep the existing sentences on `<ask>` and `<screen_park>` parks, on the absence of ledger edges, and on the run driver as the graph's only reader.

**Verification:**

- `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_setup.graph.json`, run from the repository root, exits `0` and prints a check document whose `stage` is `null` and whose `violations` is empty (`graphscene/README.md` → `## The command line`; `.claude/context/graphscene.md` → the check document). If that command is refused, record it as not run.
  - **Deviations from plan:** The `graphscene check` command was refused by the tool layer (*"Permission to use Bash has been denied because Claude Code is running in don't ask mode"*), so it was **not run**. The claim rests instead on (a) a `node -e` parse of the file confirming every node's `function` is declared in `vocabulary.functions`, every outcome key is declared in `vocabulary.outcomes`, and every `to` names an existing node; (b) the hand walk below; (c) `grep` confirming `write_ledger`, `commit_ledger` (`host/setup_functions.py`) and `mark_screened`, `commit_screened` (`host/screen_functions.py`) are the bound names. The check's `core_agreement` rules (11, 12, 14, 15) were not machine-verified here; the Run gates phase verifies them.
- Walk the file by hand from `start`: a fresh path reads `check_task_prompt → write_ledger → commit_ledger → screen_plan → … → commit_rescreened → mark_screened → commit_marked → setup_done`. Every new function node has an `error` edge to `<ask>` resuming at itself, and `commit_ledger` and `commit_marked` have a `landed_wrong` edge to the same.
