### Task 6 — Copy the two summary-only readers and their suites into devscene-run-report's records

**Goal:** Give `devscene-run-report` the two readers only the run summary uses: `read_task_run_phases` with every fact type (`records/task_run_phases.py`), and `read_task_run_review` with its types (`records/task_run_review.py`). Copy them from the flow host with their suites, changed only where the new home forces a change, so they read every record exactly as they do today. The flow host's copies stay until Task 10 deletes them. While both exist, this task compares them line by line.

**Depends on:**

- **Task 3** created `devscene-run-report/src/devscene_run_report/records/` (its `__init__.py` rule: *"may import `records`, `devscene_flow_host.records` and the standard library"*) and the package's `dev` group.
- **Task 5** synced the package's gate environment, `devscene-run-report/.venv`, which the test runs below need.

**Where this layer stops.**

- The renderer, which consumes these types, is Task 7's: it imports every fact type below from `devscene_run_report.records.task_run_phases` and `devscene_run_report.records.task_run_review`, under the names they have today.
- The flow host's two `branch_artifacts` identity cases do not come here. `test_each_moved_host_name_is_the_records_object` and `test_the_moved_names_keep_their_values` check the flow host's own `host` modules, which this package may not import. Task 10 keeps them in the flow host as `tests/test_branch_artifacts.py`.
- Nothing under `devscene-flow-host/` is edited by this task.

### Targets

- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py` (new).
- `devscene-run-report/src/devscene_run_report/records/task_run_review.py` (new).
- `devscene-run-report/tests/repo_fixtures.py` (new) — the suite's support module.
- `devscene-run-report/tests/test_task_run_phases.py` (new).
- `devscene-run-report/tests/test_task_run_review.py` (new).

**Work:**

- [ ] `records/task_run_phases.py`: a copy of `devscene-flow-host/src/devscene_flow_host/records/task_run_phases.py`. Every import already names `devscene_flow_host.records.<module>`, which this package may import, so the import lines are kept. A docstring citation of a flow host module by a package-relative path (`host/…`, `records/…`) is re-pointed to name it as `devscene-flow-host`'s, so it does not read as this package's. Nothing else changes.
- [ ] `records/task_run_review.py`: a copy of the flow host's, with one import changed, `from devscene_flow_host.records.task_run_phases import Unreadable` → `from devscene_run_report.records.task_run_phases import Unreadable`, and the same docstring-citation rule. Nothing else changes.
- [ ] `tests/repo_fixtures.py`: a support module whose docstring opens with *"The rule this module exists to enforce"*: every repository a test plants runs `git` with the machine's configuration shut out. It defines `git(root, *args) -> str` as `devscene-flow-host/tests/round_fixtures.py` → `git` does, line for line. It is a copy because a suite never imports another package's tests.
- [ ] `tests/test_task_run_phases.py`: a copy of the flow host's, with these changes and no others:
  - the readers and fact types are imported from `devscene_run_report.records.task_run_phases`;
  - `git` comes from `repo_fixtures`;
  - drop the `devscene_flow_host.host` import, and drop the two identity cases named above;
  - drop the header's sentence *"Each moved state-directory name in a `host` module is the `records/branch_artifacts.py` object."*;
  - keep any `devscene_flow_host.records` import that a remaining case uses.

  Every expected value stays the literal it is.
- [ ] `tests/test_task_run_review.py`: a copy of the flow host's, with its `task_run_phases` and `task_run_review` imports pointed at `devscene_run_report.records` and `git` from `repo_fixtures`. Every expected value stays the literal it is.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_task_run_phases.py` and `… test tests/test_task_run_review.py` pass.
- `git diff --no-index devscene-flow-host/src/devscene_flow_host/records/task_run_phases.py devscene-run-report/src/devscene_run_report/records/task_run_phases.py` shows only docstring-citation lines, and the same command over `task_run_review.py` shows only those and the one import line.
- `git diff --no-index` over each pair of test files shows only import lines, the one header sentence and the two removed cases. No `assert` line differs.
- `git grep -n -E 'devscene_flow_host\.(host|commands)|graphscene' -- devscene-run-report/src devscene-run-report/tests` finds nothing.
  - **Deviations from plan:**
    - Source docstrings: each re-pointed citation names the module as `devscene_flow_host.records.<module>`. The lines around it are rewrapped to stay within ruff's 100-column limit, so the diff shows more lines than the citations alone, all of them docstring lines.
    - `task_run_review.py`: ruff's isort puts the changed `Unreadable` import in its own first-party block below the `devscene_flow_host` imports. The diff therefore shows that import line moving, plus one blank line.
    - Test headers: both suites' `round_fixtures` became `repo_fixtures`, because the old name does not exist in this package. In `test_task_run_phases.py`, the header and the `_TEMPLATE` comment now cite `host/ledger_templates/task.md` as `devscene-flow-host`'s, under the same rule as the sources. In both suites `devscene_flow_host` is now a third-party import, so the import-block blank line moved. No `assert` line differs.
    - Fourth verification bullet: `git grep` without `--untracked` does not search the new, untracked files. I ran it again with `--untracked`. The one match is in Task 3's `devscene-run-report/src/devscene_run_report/__init__.py`, whose docstring names `graphscene`; it is prose, not an import. No file this task wrote matches.
