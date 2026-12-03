### Task 9 — Document the setup row and the per-flow store in the flow-host README

**Goal:** Bring `devscene-flow-host/README.md` in line with what Tasks 4–8 built: the per-flow walk store, the setup table and its row, the drive order with the branch check and the setup rows ahead of the ledger, the two function tables check 11 reads, and check 15's setup clause.

**Depends on:**
- **Task 4.** The walk is at `<stateDir>/.flow_walker_state/<flow>/<percent-encoded branch>.json`. An old-layout walk is never read, and a `continue` answer discards every flow's walk and the old-layout file. The record stores stay per branch.
- **Task 5.** `SETUP_TABLES` holds `TASK_SETUP_PHASE = Phase("task_setup", (), "[setup-drive] ")`. `SetupFunctions` binds `check_task_prompt` (`present` / `missing`).
- **Task 6.** `CORE_FOR_FLOW["task_setup"]` is `plugin/commands/branch-start-plan-autonomous.md`. Check 11 reads `_FUNCTION_TABLES`. Check 14 owes `check_task_prompt`'s `missing` park. Checks 6 and 7 run only where the graph has what they compare. Check 15 covers `SETUP_TABLES` at `setup.<engine>[<i>]`.
- **Task 7.** `host/setup_run.py` → `run_setup`: its entry rule, its parks (checked before they are written, raised by `task_setup check_task_prompt`), and its pause and stop.
- **Task 8.** The drive order (kill switch and STOP; the branch check, `BRANCH_MISMATCH`, a fault; the setup rows; `require_ledger`; the gate over the setup and table graphs; the rows), and the command loading both tables' graphs.

**Where this task stops.** This task edits only this package's README. The scope register in the story index (rows 8–14) owns the list of sections to change. `docs/` is **Task 10's**. `.claude/context/devscene-flow-host.md` is never edited by a task: its stale walk-path sentence is recorded for a supervised `/devscene:analyze` re-run.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] The walk and the layers:
  - **`**The walk.**`.** State the per-flow path, that an old-layout walk is not read and is rebuilt, and that the record stores stay per branch, written only by the planning flow's rounds.
  - **The `host` row of `## The layers`.** Add `run_setup` (`host/setup_run.py`) and `SetupFunctions` (`host/setup_functions.py`).
- [ ] **`**The run driver.**` and `**The phase table.**`**:
  - give the new drive order, the branch check as a fault, and the setup rows running before the ledger and the gate;
  - add `SETUP_TABLES` beside `PHASE_TABLES`, a setup row owning no ledger entry and running on every launch;
  - add that the gate's digest covers the setup graphs.
- [ ] Checks 11 and 15:
  - **`**Check 11.**`.** Name both shipped graphs and the per-flow function tables.
  - **`**Check 15.**`.** Add its setup clause.

  If the README describes checks 6, 7 or 14 elsewhere, add Task 6's gating and the owed `missing` park where they are described.
- [ ] `## The command line` → **`devscene-run-driver`**: add that the command loads every setup and table row's graph from `--flows`, that a worktree on another branch is a status-`2` fault with the `BRANCH_MISMATCH` cause, and that setup narration goes under `[setup-drive] `.

**Verification:**

- Re-run the story index's derivation entries 1–3 (its `## Scope register`). Every `devscene-flow-host/README.md` line they reach either states the new behaviour or is a register row with a `no-change` reason.
- Every symbol the README names (`run_setup`, `SetupFunctions`, `SETUP_TABLES`, `BRANCH_MISMATCH`, `_FUNCTION_TABLES`) exists: `git grep -n '<symbol>' -- devscene-flow-host/src devscene-flow-host/tests` finds a definition for each.

**Deviations from plan:**
- Derivation entry 1, re-run over `devscene-flow-host/README.md`, also reaches `## Differences from flow-walker.sh` → **Chosen** → **The walk's state.**, which no register row lists. It stated the per-branch path and that a mismatched flow is refused; with one file per flow neither holds, so it was updated to the per-flow path in the same task. The same entry reaches **Recording a gate.**, **Kept findings files.** and **Printed reads.** (`round_refusals/`, `revision_findings/`, `printed_reads/` paths), also unlisted in the register; left unchanged because those record stores stay per branch (Task 4), which **The walk.** now states.
- The `host` and `records` rows of `## The layers` also gained `SetupRequest`, `SetupOutcome`, `SETUP_FUNCTIONS`, `task_prompt_path`, `TASK_SETUP_PHASE`, `BRANCH_MISMATCH` and `read_current_branch`, which the README's other paragraphs now name; each has a definition under `devscene-flow-host/src`.
- Checks 6 and 7 are not described anywhere in the README, so Task 6's gating of them was not added; check 14's owed `missing` park was added to **Check 14.**
