### 1. Four docstrings in `devscene-run-report` cite modules by paths that do not exist in that package

**File:** `devscene-run-report/src/devscene_run_report/commands/run_summary.py` (module docstring) — "`devscene-flow-walker`'s scheme (`commands/flow_walker.py`)"; `devscene-run-report/src/devscene_run_report/render/run_summary.py` (module docstring) — "`records/atomic_file.py` → `replace_file`"; `devscene-run-report/tests/test_run_summary.py` (module docstring) — "`host/run_summary.py` → `render_task_run_section`" and "which `tests/test_machine_paths.py` covers"

The moved modules and suite kept citations written for their old home in `devscene-flow-host`. Inside `devscene-run-report`, a package-relative path like `records/…`, `commands/…`, `host/…` or `tests/…` names a file of this package. None of these four does:

- `commands/run_summary.py` cites `commands/flow_walker.py`. The flow walker command lives in the flow host (`devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`). This package has no such file.
- `render/run_summary.py` says the summary is written through `records/atomic_file.py` → `replace_file`. That module is `devscene_flow_host.records.atomic_file`. This package's own `records/` layer holds only `task_run_phases.py` and `task_run_review.py`.
- `tests/test_run_summary.py` opens with *"`host/run_summary.py` → `render_task_run_section` renders …"*. Its header rule names the module under test at its old path. The module is now `render/run_summary.py`, and this package has no `host` layer.
- The same header defers path rewriting to `tests/test_machine_paths.py`. That suite is the flow host's (`devscene-flow-host/tests/test_machine_paths.py`), not this package's.

`.claude/context/conventions.md` → `## The testing bar` makes a test file's header the statement of the rule it enforces. A header naming the wrong module, plus three docstring pointers that lead nowhere, sends the next reader of this package to files that do not exist. The other moved docstrings already use the dotted form for flow host modules (`devscene_flow_host.records.unit_commits`, `devscene_flow_host.records.branch_artifacts` in `records/task_run_phases.py` and `records/task_run_review.py`), or name the package (*"`devscene-flow-host`'s `host/clarification_digest_step.py`"* in `render/run_summary.py`). The fix follows those two forms. These are docstrings only, so no behaviour changes and the grade is Should Fix.

**Fix:** edit only the docstring text below. Change no code and no other line, and keep every line within the 100-character `ruff` limit.

1. `devscene-run-report/src/devscene_run_report/commands/run_summary.py`, the module docstring's third line. Replace

   ```
   The rule: the command answers by `devscene-flow-walker`'s scheme (`commands/flow_walker.py`):
   ```

   with

   ```
   The rule: the command answers by `devscene-flow-walker`'s scheme
   (`devscene_flow_host.commands.flow_walker`):
   ```

2. `devscene-run-report/src/devscene_run_report/render/run_summary.py`, the module docstring. Replace

   ```
     a final one, one blank line and the section. The file is written whole through
     `records/atomic_file.py` → `replace_file`.
   ```

   with

   ```
     a final one, one blank line and the section. The file is written whole through
     `devscene_flow_host.records.atomic_file` → `replace_file`.
   ```

3. `devscene-run-report/tests/test_run_summary.py`, the module docstring's opening sentence. Replace

   ```
   """The rule this file exists to enforce: `host/run_summary.py` → `render_task_run_section` renders
   every fact form as the task plan's section contract words it, a missing fact as
   ```

   with

   ```
   """The rule this file exists to enforce: `render/run_summary.py` → `render_task_run_section`
   renders every fact form as the task plan's section contract words it, a missing fact as
   ```

4. The same docstring, in its `Deliberately not covered:` list. Replace

   ```
   - The path rewriting itself, which `tests/test_machine_paths.py` covers: one planted root and one
     home path show it is applied.
   ```

   with

   ```
   - The path rewriting itself, which `devscene-flow-host`'s `tests/test_machine_paths.py` covers:
     one planted root and one home path show it is applied.
   ```

This fix edits `devscene-run-report/tests/test_run_summary.py`, so that file is the only test it runs, through the single-file test command. Selected tree guards run as `unit_loop_core.md` → `## The test-run rule` point 7 states. The full suite runs later, in the Run gates phase.
