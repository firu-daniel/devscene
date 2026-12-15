### Task 9 — Add the `devscene-run-summary` command with its `write` and `report` verbs

**Goal:** Give the flow host the command an engine session runs, through Task 10's wrapper, to write the run summary and to record an agent's report. The command takes two verbs:

- `write <branch>` reads every source, renders the task-run section and appends it once, then prints it.
- `report <branch> <agent> <return-file>` adds one agent return's `corpus_staleness` to the run reports record.

This task also proves the branch's acceptance end to end with stubbed agents, through the real commit wrapper.

**Depends on** Tasks 1, 4, 5, 6, 7 and 8, whose contracts it calls exactly as stated here.

- **Task 1.** The commit wrapper's `--artifact run-summary` commits only `<state_dir>/run_summaries/<branch>.md`, with subject `chore: Add run summary for <branch>`, and exits 3 when it is unchanged. `--artifact run-reports` does the same for `<state_dir>/run_summaries/<branch>_reports.json`.
- **Task 4** (`records/run_reports.py`, `host/run_reports.py`):
  - `REPORTERS` = `("task-plan-writer", "branch-reviewer", "skeptic-reviewer")`.
  - `read_run_reports(repo_root, state_dir, branch) -> RunReports`, raising `RecordError` on an unreadable record.
  - `record_report(repo_root, state_dir, branch, agent, entries, needles) -> bool`.
- **Task 5.** A driver drive records the three agents' returns and commits the record at drive end. Its tests' drive helpers are in `tests/test_run_reports_drive.py` and the support modules it uses.
- **Task 6.** `records/task_run_phases.py` → `read_task_run_phases(repo_root, config, branch) -> TaskRunPhases`, which never raises for an unreadable source. `records/config.py` → `read_config(repo_root) -> HarnessConfig`, with `state_dir`, `default_branch`, `phases` and `typecheck_command`.
- **Task 7.** `records/task_run_review.py` → `read_task_run_review(repo_root, config, branch) -> TaskRunReview`, which never raises for an unreadable source.
- **Task 8** (`host/run_summary.py`):
  - `render_task_run_section(phases, review, reports, *, branch, state_dir) -> str`.
  - `append_task_run_section(repo_root, state_dir, branch, section, needles) -> AppendResult(status, section)`. `status` is `written` or `unchanged`. A file already holding `## Task run` is left byte-identical.

**The command line — this task fixes it, and Task 10's wrapper and Task 12's prose use it verbatim:**

- `devscene-run-summary write <branch>`
  - The root comes from a bare `git rev-parse --show-toplevel`, as `commands/flow_walker.py` takes it. `read_config` gives `state_dir`.
  - Read the phases, the review facts and the reports. An unreadable record becomes `Unreadable` for the staleness lines, never a failure of the command.
  - Render, then append with needles from `host/machine_paths.py` → `machine_needles`. Its roots are `worktree` = the root, `main_repo` = the environment's `DEVSCENE_MAIN_REPO` else the root, and `home` = `HOME`, with a `log` that discards. That discard is acceptable because `scrub_absolute_paths` still runs after.
  - Print `written: <repo-relative summary path>` or `unchanged: <repo-relative summary path>` on the first stdout line, then the section text verbatim. Exit `0`.
  - A source the readers could not read still gives exit `0`: the file is written, and the line says so.
- `devscene-run-summary report <branch> <agent> <return-file>`
  - `<agent>` must be in `REPORTERS`.
  - `<return-file>` must be a repo-relative path under `<state_dir>/scratch/` that resolves inside that directory. Any other path is refused.
  - The file holds one JSON object: the agent's return object as the session read it, never the whole `Agent` result with its frame. Its `outcome` must be `returned` for `task-plan-writer` and `branch-reviewer`, and `PASS` or `FAIL` for `skeptic-reviewer`.
  - Its `corpus_staleness` is absent, meaning record `[]`, or an array of non-empty strings.
  - Record it with `record_report`, print one line `recorded: <agent> <number of entries>`, and exit `0`.
- **Exit codes** follow `devscene-flow-walker`'s scheme. `1` is a refusal: a usage error, an unknown agent, a path outside the scratch directory, a malformed return object, or an outcome that carries no report. `2` is a fault: not in a git repository, a `RecordError` from `read_config` or `record_report`, any other `OSError`, and every unanticipated exception as `internal error: <type>: <message>`.
- Every non-zero exit writes exactly one `run-summary: <cause>` line on stderr and nothing on stdout. Only `KeyboardInterrupt` and `SystemExit` escape `main`.

**Where this layer stops.** The command writes the summary and the record. It commits neither: the engine session commits through `--artifact run-summary` and `--artifact run-reports`, and the drivers through Task 4's helper. The shell wrapper that finds the flow host's environment and runs this console script is Task 10's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_summary.py` (new)
- `devscene-flow-host/pyproject.toml` → `[project.scripts]`, adding `devscene-run-summary = "devscene_flow_host.commands.run_summary:main"`
- `devscene-flow-host/README.md` → `## The command line`
- `devscene-flow-host/tests/test_run_summary_command.py` (new)

**Work:**

- [ ] `commands/run_summary.py`: `main(argv=None, *, stdout=None, stderr=None) -> int`, with the verbs, outputs and exit codes above. Follow `commands/flow_walker.py`'s structure: an `_Exit` carrying the status and its cause, one `failure` mapping, and `PREFIX: Final = "run-summary: "`. Write the docstring under *"The rule:"* and *"Deliberately not covered"*.
- [ ] `pyproject.toml`: add the console script. Then run `bash scripts/python-service.sh --package devscene-flow-host lock`. If it changes `devscene-flow-host/uv.lock`, the lock joins this task's commit, because a lock moves only through a re-lock. If it does not, say so in your report.
- [ ] `README.md` → `## The command line`: a subsection for `devscene-run-summary`, stating its two verbs, their outputs and exit codes, and that callers launch it through `harness-run-lib.sh` → `hr_flow_host_exec`, as with the other console scripts.
- [ ] `tests/test_run_summary_command.py`, in fixture repositories under `tmp_path`, calling `main` in process. These cases are the branch's acceptance:
  - (a) **Write and commit.** Plant a completed task run's ledger and artifacts. `write` prints `written:` and the section. Committing through `cli/templates/scripts/commit-on-branch.sh --repo <fixture> --artifact run-summary` lands one commit, and the committed file holds exactly one `## Task run`. A second `write` prints `unchanged:` with the same section. The second commit call exits 3, and the file is byte-identical. Reach the real wrapper the way `tests/drive_scripts.py` does.
  - (b) **Existing sections kept.** A summary file already holding another section keeps those bytes as an exact prefix after `write`.
  - (c) **Staleness after a driver drive.** Run a planning drive with Task 5's helpers, then `write`: once with the writer returning two entries (both listed), once omitting the field (`none reported (the plan writer returned none)`), and once with no plan writer return reaching the record (`not reported (no plan writer return reached the record)`). This is "planning ran on the driver and the summary is written by an engine session".
  - (d) **Reviewer staleness.** A branch-review drive whose `branch-reviewer` reports one entry, then `write`: the entry appears under `### Owed after branch merge`. Then `report <branch> skeptic-reviewer <state_dir>/scratch/<file>.json` with a `FAIL` object carrying one entry, then `write` on a fresh file: that entry appears too. This is the engine-session route.
  - (e) **Refusals and sources.** A missing story index: `write` exits `0` and the Tasks line says `could not be read — …`. `report` with a path outside `<state_dir>/scratch/`, an unknown agent, or `corpus_staleness` holding a number: each exits `1` with one `run-summary: ` stderr line and empty stdout. Neither the committed summary nor the committed record contains the fixture's absolute root or `HOME`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_summary_command.py` passes.
- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them. The `pyproject.toml` change is one of those paths.
- `grep -n "devscene-run-summary" devscene-flow-host/pyproject.toml devscene-flow-host/README.md` shows the entry point and its documentation.

**Deviations from plan:**

- The re-lock `bash scripts/python-service.sh --package devscene-flow-host lock` was **not run**: the sandbox refused it (`error: Failed to initialize cache at /Users/daniel/.cache/uv` — `failed to open file /Users/daniel/.cache/uv/sdists-v9/.git: Operation not permitted (os error 1)`). Whether `devscene-flow-host/uv.lock` moves for the new `[project.scripts]` entry is therefore unmeasured, and the lock is not part of this task's change. The operator, or a run whose sandbox can write the uv cache, owes that one command; if it changes `uv.lock`, the lock joins this task's commit.
- Case (a) reaches the real wrapper by copying `cli/templates/scripts/commit-on-branch.sh` and its `lib/` under the fixture's `scriptsDir`, as `cli/test/commit-on-branch-unit.test.mjs` plants them, not the way `tests/drive_scripts.py` does: that module plants only fakes, and the shipped wrapper refuses any target that is not the main checkout it sits in.
- Case (c)'s third variant ("no plan writer return reached the record") is a branch-review drive over a planned run, where no plan writer runs, sharing case (d)'s drive helper.
- `devscene-flow-host/README.md` → `## What it is` said the package "has two command lines"; changed to three, naming `devscene-run-summary`, so that it does not contradict the new `## The command line` subsection.
- **Assumption:** `main` also takes a keyword-only `cwd: Path | None = None`, as `commands/flow_walker.py` → `main` does, so the suite calls it in process against each fixture's root; reversible by dropping the parameter and using `monkeypatch.chdir`.
- **Assumption:** an absent or unreadable `<return-file>` inside the scratch directory is exit `2`, under "any other `OSError`", not a refusal; reversible by catching `FileNotFoundError` in `_report`.
