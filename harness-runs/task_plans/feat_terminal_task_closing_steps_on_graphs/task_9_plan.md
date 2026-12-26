### Task 9 — Carry the planted task run on to its end

**Goal:** The planted run that the end-to-end suites share can take a task run through its closing steps and its end-of-run checks on both routes.

**Depends on:** Task 8: a typed run goes on after `Dd` to the statistics writer, then through the observations, the digest and the run-complete step to the end-of-run checks, and ends in `action: done`, with `summary:` when `HEAD` holds the run's section. Its observations record is under the main checkout's `<stateDir>/autonomous_logs/<branch>.planning/`.

**Where this task stops.** It gives the support code. Task 10 moves the older suites, and Tasks 11 to 14 write the new cases.

### Targets

- `devscene-flow-host/tests/task_planning_run.py`
- `devscene-flow-host/tests/terminal_docs_run.py` (only where the stand-in session needs it)
- `devscene-flow-host/tests/test_task_planning_run.py`

**Work:**

- [ ] `TaskPlanningRun` takes `closes`, false by default. Without it, every ledger the run plants has `Ds` to `D` ticked, so a run that starts from a planted ledger ends after `Dd` as before. With it they are open, and `commit_docs` plants a branch with every entry up to `Dd` resolved.
- [ ] The commit wrapper takes `statistics`, `clarification-digest`, `run-summary`, `end-of-run-fixes` with its `--path` arguments, and the ticks of `Ds` to `D`, with subjects and paths from the real `unit-commit-lib.sh`. `kill_at_commit`, `refuse_next_commits` and `hold_pushes` cover them. A test switch makes a push of one of them fail.
- [ ] A fake `run-summary.sh` in the main checkout, as `docs_catalog_drive_run.py` has one: its `## Task run` section names the number of the branch's commits and the mark of `E`, so what may differ between the routes is in it. It can fail.
- [ ] Agent answers of the statistics writer: written, `not_written`, written without a file. `checks` plants `endOfRunChecks` and their scripts in the main checkout, as `observed_run.py` does.
- [ ] `drive(until="D")` lets a headless run go to its end, and `outcome_of` includes the statistics, the digest and the summary. Git ignores the log directory and the session's notes in the run copy and in the main checkout.

**Verification:**

- `test_task_planning_run.py`: each new wrapper form against the real library's subject and paths; a kill before and after each new commit; a refusal that lets the next call through; two runs planted at different places, driven headless with the same answers, with equal outcomes; one changed byte in the statistics making them differ.
- The module docstring states each new form, as it does for the older ones.
