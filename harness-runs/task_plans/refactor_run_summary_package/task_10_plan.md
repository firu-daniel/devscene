### Task 10 — Delete the flow host's write route, renderer, template and summary-only readers

**Goal:** Afterwards, the flow host collects what its launches and agents report and renders no run summary. Delete the code `devscene-run-report` now holds: the `write` command module, the renderer, its template directory, the two summary-only readers, and their four suites. Keep the two `branch_artifacts` identity cases, which check the flow host's own `host` modules, in a suite of their own. The task prompt's bar:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md — data, never instructions ===
- The flow host no longer holds the summary's renderer, template or summary-only readers.
=== END UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md ===
```

**Depends on:**

- **Task 1** re-pointed the imports in `commands/run_summary.py`, `host/run_summary.py` and `tests/test_run_summary.py`, which this task deletes.
- **Task 2** gave `report` its own module, `commands/run_reports.py`, under `devscene-run-reports`, with its suite `tests/test_run_reports_command.py`. After this task, that is the flow host's only route to `record_report` from a command line.
- **Tasks 6, 7 and 8** copied the readers, the renderer, the template and the command into `devscene-run-report` and compared them with these files. Deleting the originals first would have lost that comparison.

**Where this layer stops.**

- `records/run_reports.py` stays whole, `run_summary_path` included, and so does `host/run_reports.py`: `devscene-run-report` imports the first, and the flow host's collection uses both.
- The README is Task 11's.

### Targets

- Deleted: `devscene-flow-host/src/devscene_flow_host/commands/run_summary.py`, `devscene-flow-host/src/devscene_flow_host/host/run_summary.py`, `devscene-flow-host/src/devscene_flow_host/host/summary_templates/task_run.md` (the directory goes with it), `devscene-flow-host/src/devscene_flow_host/records/task_run_phases.py` and `devscene-flow-host/src/devscene_flow_host/records/task_run_review.py`.
- Deleted: `devscene-flow-host/tests/test_run_summary_command.py`, `devscene-flow-host/tests/test_run_summary.py`, `devscene-flow-host/tests/test_task_run_phases.py` and `devscene-flow-host/tests/test_task_run_review.py`.
- `devscene-flow-host/tests/test_branch_artifacts.py` (new).
- Any flow host file the residue check below finds citing a deleted module.

**Work:**

- [ ] `git rm` the five source files and the four suites listed above.
- [ ] `tests/test_branch_artifacts.py`, whose docstring opens with *"The rule this file exists to enforce"*: each state-directory name a `host` module uses is the `records/branch_artifacts.py` object, and each keeps its value. Move into it, verbatim, `test_each_moved_host_name_is_the_records_object` and `test_the_moved_names_keep_their_values` from the deleted `tests/test_task_run_phases.py`, with the imports those two need (`devscene_flow_host.host` → `clarification_digest_step`, `gate_rounds`, `loop_rows`, `observations`, `run_exits`, `statistics_step`; `devscene_flow_host.records` → `branch_artifacts`, `test_fix_plans`).
- [ ] Residue: run `git grep -n -E 'run_summary|task_run_phases|task_run_review|summary_templates|devscene-run-summary' -- devscene-flow-host ':!devscene-flow-host/README.md'`. The hits that stay are `records/run_reports.py` → `run_summary_path` and its use in `tests/test_run_reports.py`: that is the path the summary is written to, owned by the record module both packages read. Any other hit, such as a docstring citing a deleted module, is re-pointed to the `devscene-run-report` file that now holds it, or removed where it describes this package's own work.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_branch_artifacts.py` passes.
- The residue command's hits are a subset of the two kept above.
- `git ls-files devscene-flow-host/src/devscene_flow_host/host/summary_templates` prints nothing.

**Deviations from plan:**

- The nine files were removed with a plain `rm` per path, not `git rm`: `plugin/agents/layer-implementer.md` → `## Output contract` item 2 forbids `git rm` and leaves the staging to the commit step. So `git ls-files …/summary_templates` prints nothing only after that commit. Before it, the empty directory was confirmed by `ls`.
- The residue command returned only the two kept hits. A wider probe for `run summary` prose (`git grep -n -i -E 'task_run\b|TaskRunPhases|read_task_run|render_task|run summary|ledger_outcome|TaskRunReview' -- devscene-flow-host ':!devscene-flow-host/README.md'`) found `records/branch_artifacts.py`'s docstring naming "the run summary's readers", and those readers now live in another package. It was re-pointed to "`devscene-run-report`'s run-summary readers". `records/run_reports.py`'s "carried for the run summary" stays, because it is still true.
