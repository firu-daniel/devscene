### Task 4 — Open the task run readers' shared parts to a second reader

**Goal:** Let the round's readers reuse the ledger gate, the Run gates count, the source guard, the assumption lines and the delivery read that the task run's readers hold as private code, without changing any value the task run's readers return.

**Where this task stops.** It adds no round behaviour. Tasks 5, 6 and 7 use these names. The renderer is Task 8's.

### Targets

- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py`
- `devscene-run-report/src/devscene_run_report/records/task_run_review.py`
- `devscene-run-report/src/devscene_run_report/records/phase_ledger.py` (new)
- `devscene-run-report/tests/test_phase_ledger.py` (new)

**Work:**

- [ ] `phase_ledger.py`: move here `Unreadable`, `Unresolved`, `NotEnabled`, `SeededSkipped`, `HeadlessSkipped`, the `Skip` alias, `LedgerOutcome`, `GatesPassed`, the source guard as `guarded`, the UTF-8 file read as `read_text`, and the statistics headline reader as `success_rate`. `task_run_phases.py` imports each and re-exports it in the `import X as X` form, so every existing import of them keeps working.
- [ ] `phase_ledger.py`: a class `PhaseLedger(repo_root, config, branch)` with `gate(ids, phase) -> Unresolved | Skip | None` (today's `_Run._gate`), `outcome(terminal: str) -> LedgerOutcome` (today's `_Run.outcome`, with the terminal entry a parameter). It reads each record once.
- [ ] `phase_ledger.py`: `gates_passed(repo_root, config, branch, gate_key) -> GatesPassed`, today's `_Run.run_gates` after its gate, with the gate key a parameter.
- [ ] `task_run_phases.py` → `_Run` uses all of these, passing `RUN_COMPLETE_ENTRY` and `TASK_GATE_KEY`. In `task_run_review.py`, use `guarded`, keep its own file read, whose missing-file message is `<path>: does not exist`, and make two names public for Task 7: `_delivery` becomes `read_delivery(repo_root, default_branch, branch) -> Delivery`, and the assumption pattern becomes `assumption_lines(text: str) -> tuple[str, ...]`, which `_assumptions` calls.
- [ ] `test_phase_ledger.py`: the gate's answers over a user-review ledger, namely an open entry, `[-]` with `phases.qa` false, `[-]` with `remote-skipped: qa`, `[-]` with neither, and a missing entry id as a `RecordError`; `outcome("R5")` with `R5` open and all else resolved, and with one more entry open; `gates_passed` under `review_2` ignoring the indices of `task` and `review_1`.

**Verification:**

- `tests/test_task_run_phases.py`, `tests/test_task_run_review.py`, `tests/test_run_summary.py` and `tests/test_run_summary_command.py` have no diff, and the typecheck shows every name they import still resolves.
- `phase_ledger.py` imports only the standard library and `devscene_flow_host.records`.
- The new test file passes.
