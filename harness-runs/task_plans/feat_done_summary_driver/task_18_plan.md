### Task 18 — Read the run summary's outcome over every ledger entry but `D`

**Goal:** Make the run summary's **Outcome** line read *"ready for review"* when every ledger entry except the run-complete entry `D` is resolved. The run driver writes the summary before the one commit that ticks `D` with it, so today's reading, over every entry, would render *"not complete — unresolved ledger entries: D (Run complete …)"* in every summary the driver writes.

**Depends on:** Task 1, which adds `RUN_COMPLETE_ENTRY: Final = "D"` to `devscene_flow_host.records.ledger`, the module this package already imports its ledger ids from.

**Story-wide facts this task acts on.**
- Task prompt *Decided*: *"the summary file is written by a script, never an agent, and is the same file the engine session writes when the driver is not in use."* Both writers write the summary only as part of ticking `D`, once `### 1.8`'s check has passed:
  - the engine session writes it right after its `D` flip (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override L — the run summary file (autonomous fork only)`);
  - the driver writes it right before its `D` commit.
  
  Leaving `D` out of the outcome therefore changes no summary the engine session writes, and makes the driver's read the same.
- Ledger ids come from `devscene_flow_host.records.ledger` and are never restated here (`.claude/context/devscene-run-report.md` → `## Records, and how one is read`).

### Targets

- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py`: `outcome` and the module docstring.
- `devscene-run-report/src/devscene_run_report/commands/run_summary.py`: the module docstring only.
- `devscene-run-report/tests/test_task_run_phases.py`: new cases.

**Work:**

- [ ] `task_run_phases.py` → `outcome`: build `unresolved` over every entry but `RUN_COMPLETE_ENTRY`, imported from `devscene_flow_host.records.ledger`, keeping ledger order and the `(id, text)` pairs. In the module docstring, add the sentence that the outcome reads every entry but `D`, the terminal entry, since the summary is written as part of ticking it.
- [ ] `run_summary.py` docstring: change *"Committing the summary: the engine session commits it through `--artifact run-summary`."* to *"Committing the summary: the engine session, or the run driver's run-complete step together with the `D` tick, commits it through `--artifact run-summary`."* No code change.
- [ ] `tests/test_task_run_phases.py`:
  - `D` alone open (`_repo(tmp_path, {"D": " "})`): `LedgerOutcome(ready=True, unresolved=())`.
  - `G` and `D` open: `unresolved` names `G` alone, with its template text as the existing *"the outcome names each open entry"* case writes it.
  - Extend the header's rule.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_task_run_phases.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- `grep -n '"D"' devscene-run-report/src/devscene_run_report/records/task_run_phases.py` prints nothing: the id comes from the flow host's records.
