### Task 7 — Copy the task-run renderer and its template into devscene-run-report's render layer

**Goal:** Give `devscene-run-report` the run summary's task-run section: `render_task_run_section`, which fills the template, and `append_task_run_section`, which adds the section once to `<stateDir>/run_summaries/<branch>.md`. Copy the template byte for byte, and copy the renderer with only the changes its new home forces. The section a run writes from the same records then stays the same, byte for byte. The flow host's copies stay until Task 10, so the comparison below runs while both exist.

The template stays a package-data file read through `importlib.resources`, never string literals in code (`harness-runs/lessons.md` → `## Code structure`).

**Depends on:**

- **Task 1** moved `replace_file` to `devscene_flow_host.records.atomic_file`, and `Needle`, `machine_needles`, `rewrite_machine_paths` and `scrub_absolute_paths` to `devscene_flow_host.records.machine_paths`.
- **Task 6** put every fact type the renderer reads under its current name in `devscene_run_report.records.task_run_phases` (`TaskRunPhases`, `Unreadable`, `Unresolved`, `NotEnabled`, `SeededSkipped`, `HeadlessSkipped`, and the phase forms). It put `TaskRunReview`, `Delivery`, `DispatchAdditions`, `Disposition` and `TaskAssumptions` in `devscene_run_report.records.task_run_review`.

**Where this layer stops.** The command that reads the records and calls these two functions is Task 8's. It calls `render_task_run_section(phases, review, reports, *, branch, state_dir) -> str` and `append_task_run_section(repo_root, state_dir, branch, section, needles) -> AppendResult`, where `AppendResult` has `status`, `"written"` or `"unchanged"`, and `section`. Nothing under `devscene-flow-host/` is edited here.

`one_line` is **copied**, not imported. Its home, `devscene-flow-host/src/devscene_flow_host/host/observations.py`, sits in the flow host's `host` layer, which this package may not import, and it imports `commit_points`, which reaches GraphScene (`docs/tracescene-research/04-packages-and-bridge.md` → `### 3.2 The import contracts`). The copy is the function's two replacements and nothing more.

### Targets

- `devscene-run-report/src/devscene_run_report/render/summary_templates/task_run.md` (new).
- `devscene-run-report/src/devscene_run_report/render/text.py` (new).
- `devscene-run-report/src/devscene_run_report/render/run_summary.py` (new).
- `devscene-run-report/tests/test_run_summary.py` (new).

**Work:**

- [ ] `render/summary_templates/task_run.md`: a byte-for-byte copy of `devscene-flow-host/src/devscene_flow_host/host/summary_templates/task_run.md`.
- [ ] `render/text.py`: `one_line(text: str) -> str`, whose body is `return text.replace("\r", " ").replace("\n", " ")`, as the flow host's is. Its docstring states *"The rule:"* (a value is flattened to one line, a carriage return and a newline each becoming one space) and why it is a copy rather than an import, in one sentence naming the flow host's `host` layer.
- [ ] `render/run_summary.py`: a copy of `devscene-flow-host/src/devscene_flow_host/host/run_summary.py` with these changes and no others:
  - `replace_file` comes from `devscene_flow_host.records.atomic_file`, and the machine-path names from `devscene_flow_host.records.machine_paths`;
  - `one_line` comes from `devscene_run_report.render.text`;
  - the fact and review types come from `devscene_run_report.records.task_run_phases` and `devscene_run_report.records.task_run_review`;
  - `summary_template` reads `files("devscene_run_report.render") / SUMMARY_TEMPLATE_DIRECTORY / name`;
  - the docstring's citation *"as `host/clarification_digest_step.py` applies them"* names that file as `devscene-flow-host`'s.

  `LEDGER_DIRECTORY`, `REVIEWERS`, `NoneReported`, `NotReported`, `RunReports` and `run_summary_path` stay imported from `devscene_flow_host.records`. Every constant, every message and every function body is unchanged.
- [ ] `tests/test_run_summary.py`: a copy of `devscene-flow-host/tests/test_run_summary.py`, with only its imports re-pointed:
  - the renderer from `devscene_run_report.render.run_summary`;
  - `machine_needles` from `devscene_flow_host.records.machine_paths`;
  - the fact and review types from `devscene_run_report.records.*`;
  - the reports types from `devscene_flow_host.records.run_reports`.

  Every expected value stays the literal it is. If the suite reads the template by path, it reads this package's copy.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_run_summary.py` passes.
- `cmp devscene-flow-host/src/devscene_flow_host/host/summary_templates/task_run.md devscene-run-report/src/devscene_run_report/render/summary_templates/task_run.md` prints nothing.
- `git diff --no-index devscene-flow-host/src/devscene_flow_host/host/run_summary.py devscene-run-report/src/devscene_run_report/render/run_summary.py` shows only import lines, the `files(…)` line and the one docstring citation.
- `git diff --no-index` over the two `test_run_summary.py` files shows only import lines, and no `assert` line differs.
