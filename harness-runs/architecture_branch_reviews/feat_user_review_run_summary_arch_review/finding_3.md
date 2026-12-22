### 3. The run report's shared fact forms are imported through `task_run_phases.py` instead of `phase_ledger.py`

**Site:**
- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → the import lines from `from devscene_run_report.records.phase_ledger import GatesPassed as GatesPassed` to `import success_rate as success_rate`
- `devscene-run-report/src/devscene_run_report/render/run_summary.py` → `from devscene_run_report.records.task_run_phases import (`
- `devscene-run-report/src/devscene_run_report/render/review_round.py` → `from devscene_run_report.records.task_run_phases import (`
- `devscene-run-report/src/devscene_run_report/commands/run_summary.py` → `from devscene_run_report.records.task_run_phases import Unreadable, read_task_run_phases`
- the same import in `devscene-run-report/tests/test_review_round_section.py`, `test_run_summary.py`, `test_task_run_phases.py` and `test_task_run_review.py`

**Grade:** Should Fix

**Problem.** This branch moved the forms both engines share into `devscene-run-report/src/devscene_run_report/records/phase_ledger.py`: `Unreadable`, `Unresolved`, `NotEnabled`, `SeededSkipped`, `HeadlessSkipped`, `Skip`, `LedgerOutcome` and `GatesPassed`, with `guarded`, `read_text` and `success_rate`. `task_run_phases.py` re-exports all of them, and importers are now split. `review_round_phases.py`, `review_round_review.py` and `task_run_review.py` use the defining module, while the `render` and `commands` modules use the re-export. The new `render/review_round.py` is one of these: it takes `Unreadable` for a user-review round from the task run's reader. Nothing fails today, because each alias is the same object.

**Rule.** `.claude/context/devscene-run-report.md` → `## The internal layers`: "every module, test modules included, imports the defining module of what it needs, never the package root". The package's own `__init__.py` states the same rule.

**The conflicting line.** The same document → `## Records, and how one is read` still says `Unreadable` is defined in `task_run_phases.py` and imported from there. The branch already records that line as a `stale-rule` naming `phase_ledger.py` as the new owner (`harness-runs/run_summaries/feat_user_review_run_summary_reports.json`). Do not edit the conventions document.

**Fix.**

- In `render/run_summary.py`, import `GatesPassed`, `HeadlessSkipped`, `NotEnabled`, `SeededSkipped`, `Unreadable` and `Unresolved` from `devscene_run_report.records.phase_ledger`. Keep the other names from `task_run_phases`, which defines them.
- In `render/review_round.py` and `commands/run_summary.py`, import `Unreadable` from `devscene_run_report.records.phase_ledger`.
- In the four test files, import every name in the list under **Problem** from `phase_ledger`. Change import lines only, no test case.
- In `records/task_run_phases.py`, replace the `X as X` lines with one plain import from `phase_ledger` of the names the module itself uses.

`mypy` `strict` refuses an implicit re-export, so the type check reports any importer that is missed.
