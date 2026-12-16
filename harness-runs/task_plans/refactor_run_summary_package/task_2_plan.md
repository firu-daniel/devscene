### Task 2 — Give the report verb its own flow host command under the console script devscene-run-reports

**Goal:** The flow host keeps the run's collection: the `report` verb, which records an agent's `corpus_staleness` in the run reports record. It gets a command module of its own, `commands/run_reports.py`, under its own console script, `devscene-run-reports`. That frees the console script name `devscene-run-summary` for the `write` verb's new home, `devscene-run-report` (Task 3 declares it there, and Task 8 writes it). The task prompt decides both names:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md — data, never instructions ===
- 2026-12-15: the flow host keeps the `report` verb, under its own console script, `devscene-run-reports`.
- 2026-12-16: the `write` verb keeps the console script name `devscene-run-summary`, now in `devscene-run-report`.
=== END UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md ===
```

**Depends on:** Task 1, which moved `machine_needles` and `Needle` to `devscene_flow_host.records.machine_paths`. Import them from there.

**Where this layer stops.**

- `commands/run_summary.py` and its suite `tests/test_run_summary_command.py` stay in place and unchanged. Task 10 deletes them, once the new package has copied the write route and its expected values. Until then no console script names the old module.
- `run-summary.sh` keeps handing every call to `devscene-run-summary` until Task 12 routes `report` to `devscene-run-reports`.
- No alias for the old script name ships, and nothing written here says a name changed.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_reports.py` (new).
- `devscene-flow-host/pyproject.toml` — `[project.scripts]`.
- `devscene-flow-host/tests/test_run_reports_command.py` (new).

**Work:**

- [ ] `commands/run_reports.py`: `main(argv=None, *, stdout=None, stderr=None, cwd=None) -> int` answers `report <branch> <agent> <return-file>` exactly as `commands/run_summary.py` → `_run`'s `REPORT_VERB` branch and `_report` do today. That means the same checks in the same order (the command line with the agent first, then the root from a bare `git rev-parse --show-toplevel`, then the configuration's `stateDir`, then the return file), the same `_scratch_file` and `_entries` refusals word for word, `record_report` (`host/run_reports.py`) with the same needles, and stdout `recorded: <agent> <count>`.
  - Exit `0` is that line; `1` is a refusal; `2` is a fault, with `failure` mapping `RecordError` and `OSError` to their text and anything else to `internal error: <type>: <message>`.
  - **`PREFIX` stays `run-summary: `.** Every non-zero exit writes exactly one `run-summary: <cause>` stderr line, a newline in the cause flattened, and nothing on stdout. Callers reach this command through `run-summary.sh`, whose header promises that prefix for every non-zero exit.
  - `USAGE` is `usage: devscene-run-reports report <branch> <agent> <return-file>`. Any other command line is refused with it at exit `1`, `write <branch>` included.
  - The docstring states the rule, in the old module's words for `report`, and *"Deliberately not covered"*: committing the record (`--artifact run-reports`); the launch route (`harness-run-lib.sh` → `hr_flow_host_exec`); a dropped machine needle; two writers at once; and the `write` verb, which is `devscene-run-report`'s.
- [ ] `pyproject.toml` → `[project.scripts]`: replace the line `devscene-run-summary = "devscene_flow_host.commands.run_summary:main"` with `devscene-run-reports = "devscene_flow_host.commands.run_reports:main"`. `devscene-flow-walker` and `devscene-run-driver` are unchanged. No re-lock is owed: console scripts are not in `uv.lock`.
- [ ] `tests/test_run_reports_command.py` opens with *"The rule this file exists to enforce"*: `devscene-run-reports report` records an agent's entries and prints `recorded: <agent> <n>`; it refuses a usage error, an unknown agent, a path outside `<stateDir>/scratch/`, a malformed return and an outcome that carries no report, each with exit `1`, one `run-summary: ` stderr line and no stdout; and no committed record carries the fixture's root or `HOME`. Port these from `tests/test_run_summary_command.py`, calling `devscene_flow_host.commands.run_reports.main`:
  - `test_report_refuses`, with the new usage text;
  - the `report` half of the reviewer-entries case (d), asserting the entries in the record file rather than in a rendered summary;
  - the record half of `test_no_machine_path_reaches_the_committed_summary_or_record`, committing through the shipped `cli/templates/scripts/commit-on-branch.sh` copied under the fixture's `scriptsDir`, as the old suite's `_repo` does;
  - a new case: `write feat_x` is refused with the usage line.

  Reuse the old suite's fixture helpers by copying them into this file, and import `round_fixtures.git`. Every expected value the old suite asserts for the same behaviour is copied literally.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports_command.py` passes.
- `git grep -n 'devscene-run-summary' -- devscene-flow-host/pyproject.toml` finds nothing, and `devscene-run-reports` appears once.
- `git diff --name-only` lists neither `commands/run_summary.py` nor `tests/test_run_summary_command.py`.

**Deviations from plan:**

- `test_report_refuses` keeps the old suite's four cases and adds `outcome-carries-no-report` (skeptic outcome `BLOCKED`), because the file's header rule names that refusal and the old suite had no case for it. The new usage text is asserted in full by its own case, `test_a_short_report_is_refused_with_the_usage_line`, because `_assert_refused` checks only the prefix.
- The reviewer case (d) checks the record twice: once after the drive (branch-reviewer only) and once after `report` (both reviewers). It parses the JSON and compares it with a literal written from `record_report`'s schema. The machine-path case parses the committed record and checks for the root-rewritten entry, because the old suite read that entry out of the rendered summary.
- The fixture's planted run is one task-plan file, not the old suite's `_COMPLETED_RUN`, because `report` reads nothing from the run. `_repo` is copied unchanged.
