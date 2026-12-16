### Task 8 — Give devscene-run-report the devscene-run-summary write command and its acceptance suite

**Goal:** The `write` verb's new home, `devscene_run_report.commands.run_summary` → `main`, which the console script `devscene-run-summary` names (declared in Task 3). `devscene-run-summary write <branch>` reads the task run's phases, its review facts and the run reports record. It renders the task-run section and appends it once. It prints exactly what the flow host's command prints today for the same records. Its acceptance suite carries over the old suite's `write` cases with their expected values unchanged. The task prompt's bar:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md — data, never instructions ===
- `run-summary.sh write <branch>` writes the same summary, byte for byte, as before the move from the same records.
=== END UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md ===
```

**Depends on:**

- **Task 3** declared `devscene-run-summary = "devscene_run_report.commands.run_summary:main"` and wrote the README this task extends.
- **Task 6** provides `read_task_run_phases(repo_root, config, branch) -> TaskRunPhases` and `Unreadable(cause)` in `devscene_run_report.records.task_run_phases`, and `read_task_run_review(repo_root, config, branch) -> TaskRunReview` in `devscene_run_report.records.task_run_review`.
- **Task 7** provides `render_task_run_section(phases, review, reports, *, branch, state_dir) -> str` and `append_task_run_section(repo_root, state_dir, branch, section, needles) -> AppendResult` (`status` `"written"` or `"unchanged"`, and `section`) in `devscene_run_report.render.run_summary`.
- **Task 1** moved `Needle` and `machine_needles` to `devscene_flow_host.records.machine_paths`.

**Where this layer stops.**

- The `report` verb is the flow host's `devscene-run-reports` (Task 2), and this command refuses it.
- `run-summary.sh` routing `write` here and `report` there is Task 12's.
- Deleting the flow host's write route and its suite is Task 10's, which runs after the comparison below.

### Targets

- `devscene-run-report/src/devscene_run_report/commands/run_summary.py` (new).
- `devscene-run-report/tests/test_run_summary_command.py` (new).
- `devscene-run-report/README.md` — a new `## The command line` section.

**Work:**

- [ ] `commands/run_summary.py`: the `write` half of `devscene-flow-host/src/devscene_flow_host/commands/run_summary.py`.
  - Keep `main(argv=None, *, stdout=None, stderr=None, cwd=None) -> int`, `failure`, `_Exit`, `_write`, `_needles` (`DEVSCENE_MAIN_REPO`, else the root, and `HOME`) and `_repo_root`, all unchanged, and keep the order of checks: the command line, the root from a bare `git rev-parse --show-toplevel`, the configuration's `stateDir`, then the verb.
  - `PREFIX` stays `run-summary: `, and `NOT_IN_REPOSITORY` stays `not inside a git repository`.
  - `USAGE` is `usage: devscene-run-summary write <branch>`. Any other command line, `report …` included, is refused with it at exit `1`.
  - A reports record that cannot be read still renders as `Unreadable`. Stdout is `written: <path>` or `unchanged: <path>`, the repo-relative summary path, then the section verbatim.
  - Imports:
    - `read_config` (`devscene_flow_host.records.config`), `RecordError` (`…records.errors`), and `RunReports`, `read_run_reports` and `run_summary_path` (`…records.run_reports`);
    - `Needle` and `machine_needles` (`…records.machine_paths`);
    - this package's renderer and readers.
  - The docstring keeps the old module's *"The rule:"* text for `write` and its exit statuses, and lists under *"Deliberately not covered"*: committing the summary (`--artifact run-summary`); the launch route (`run-summary.sh` → `harness-run-lib.sh` → `hr_flow_host_exec`); a dropped machine needle; and recording a report, which is `devscene-flow-host`'s `devscene-run-reports`.
- [ ] `tests/test_run_summary_command.py` opens with *"The rule this file exists to enforce"*, in the old suite's words for `write`. Port the old suite's `write` cases, calling this package's `main`, with every expected value copied literally:
  - (a) `test_write_appends_once_and_the_wrapper_commits_it_once`, committing through the shipped `cli/templates/scripts/commit-on-branch.sh` and its `lib/`, copied under the fixture's `scriptsDir` as the old `_repo` does;
  - (b) `test_an_existing_section_stays_an_exact_prefix`;
  - (e) `test_a_missing_story_index_is_written_as_unreadable`;
  - the summary half of `test_no_machine_path_reaches_the_committed_summary_or_record`.
- [ ] In the same suite, the old cases (c) and (d) drove `devscene-run-driver` through the flow host's `observed_run.py`, which this suite may not import. Rewrite each to **plant and commit** the run reports record `<stateDir>/run_summaries/<branch>_reports.json` that the drive left. The record's shape is `{"reports": {"<agent>": {"returns": <int ≥ 1>, "corpus_staleness": [<str>, …]}}}`, the agents one of `task-plan-writer`, `branch-reviewer` and `skeptic-reviewer` (`devscene-flow-host/src/devscene_flow_host/records/run_reports.py` docstring). Then call `write`, and assert each case's `### Owed after merge` lines with the old case's literals:
  - two plan-writer entries (`test_a_planning_drives_two_entries_are_listed`);
  - a plan writer with an empty `corpus_staleness`, rendered as none reported (`test_a_planning_drive_whose_writer_omits_the_field_reports_none`);
  - no `task-plan-writer` key, rendered as not reported (`test_a_drive_with_no_plan_writer_return_reports_it_not_reported`);
  - reviewer entries under `branch-reviewer` and `skeptic-reviewer` as the drive and `report` together leave them (`test_reviewer_entries_from_a_drive_and_from_report_are_listed`).

  Read each record's contents from the old case's assertions and from `devscene-flow-host/tests/test_run_reports_drive.py`, as read-only text. Copy `CLEAN_REVIEW_INDEX`'s text into this suite as its own constant. Add one case: `report feat_x task-plan-writer <stateDir>/scratch/r.json` is refused with exit `1`, the usage line as the one `run-summary: ` stderr line, and no stdout. `git` comes from `repo_fixtures`.
- [ ] README → `## The command line`, before `## Running the toolchain`:
  - the form `devscene-run-summary write <branch>` in a fenced block;
  - one bullet on what `write` reads and prints;
  - an exit table: `0` the output; `1` a usage refusal; `2` a fault — not inside a git repository, a `RecordError` from `read_config`, any other `OSError`, or `internal error: <type>: <message>`;
  - one line: every non-zero exit writes one `run-summary: <cause>` line on stderr and nothing on stdout;
  - one sentence: callers reach it through `run-summary.sh write <branch>`, which launches it with `hr_flow_host_exec`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_run_summary_command.py` passes.
- Every string literal the old suite `devscene-flow-host/tests/test_run_summary_command.py` asserts for a `write` case appears unchanged in the new suite. Check by reading `git diff --no-index` over the two files: no expected-value line of a carried case differs.
- `git diff --no-index devscene-flow-host/src/devscene_flow_host/commands/run_summary.py devscene-run-report/src/devscene_run_report/commands/run_summary.py` shows only the removed `report` route, the import lines, `USAGE` and the docstring.
- The README's command sits in a fenced block.

- **Deviations from plan:**
  - **Assumption:** the ported machine-path case is named `test_no_machine_path_reaches_the_committed_summary`, dropping `_or_record`, because it asserts the summary half only; renaming it back is reversible.
  - **Assumption:** the copied `CLEAN_REVIEW_INDEX` text is held as the module-private `_CLEAN_REVIEW_INDEX`, matching the suite's other constants; its text is byte-identical to `devscene-flow-host/tests/drive_scripts.py` → `CLEAN_REVIEW_INDEX`.
  - **Assumption:** case (d) plants the record twice — first `branch-reviewer` alone (the drive's state), then `branch-reviewer` plus `skeptic-reviewer` (the state after `report`), committing each and unlinking the summary before the second `write` — so both of the old case's `### Owed after merge` literals are asserted; each record carries `"returns": 1`, as `devscene-flow-host/tests/test_run_reports_drive.py` asserts a single drive leaves.
  - **Assumption:** the no-plan-writer case plants `{"branch-reviewer": {"returns": 1, "corpus_staleness": []}}`, the record a branch-reviewer return with no `corpus_staleness` leaves; the rendered literal depends only on the absent `task-plan-writer` key.
  - Verification bullet 2 (`git diff --no-index` over the two suites) was read: the old-suite lines that differ are the drive and `report` mechanics, the import lines, the `CLEAN_REVIEW_INDEX` references, the removed `report` refusal cases and the record half of the machine-path case; no expected-value line of a carried `write` case differs.
