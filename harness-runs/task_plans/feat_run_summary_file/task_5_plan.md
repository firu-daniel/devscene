### Task 5 — Record the three agents' staleness on every driver drive and commit it at drive end

**Goal:** When the run driver, `devscene-run-driver`, dispatches the plan writer, `branch-reviewer` or `skeptic-reviewer`, record what that return reported as `corpus_staleness` in the run reports record. The record holds entries, or an empty list when the field was absent. At the end of every drive, commit the record. The run summary can then tell "none reported" from "not reported" when the driver ran planning, and a reviewer's staleness on the driver's review rows reaches the summary without parking the run.

**Depends on:**

- **Task 2.** `branch-reviewer`'s `returned` variant and `skeptic-reviewer`'s `PASS` / `FAIL` variants accept an optional `corpus_staleness`, an array of non-empty strings, in `plugin/schemas/<agent>.return.json`. The driver checks returns against those schemas, so a stub return carrying the field is valid only after Task 2.
- **Task 1.** `commit-on-branch.sh --unit` leaves `<state_dir>/run_summaries/<branch>_reports.json` out of every unit commit: never staged, never a work file. So the record may stay dirty across the drive's later rows until the drive-end commit below, and only `--artifact run-reports` commits it.
- **Task 4.** It defines, in these exact forms:
  - `devscene_flow_host.records.run_reports.REPORTERS` = `("task-plan-writer", "branch-reviewer", "skeptic-reviewer")`;
  - `devscene_flow_host.host.run_reports.record_report(repo_root, state_dir, branch, agent, entries, needles) -> bool`, which adds one return, merges the entries and writes the record at `<state_dir>/run_summaries/<branch>_reports.json`. It raises `RecordError` on an unreadable record and `ValueError` on an unknown agent;
  - `async commit_run_reports(wrapper, worktree, state_dir, branch) -> str | None`, which commits through `--artifact run-reports` with `--push` when the record changed. It returns `None`, or one `run-reports: not committed — <cause>` line after putting back the `HEAD` bytes.

**Which returns are recorded.** A `Completed` launch whose paired return document is not `None`, and only for:

- `task-plan-writer` with `outcome` `returned`;
- `branch-reviewer` with `outcome` `returned`;
- `skeptic-reviewer` with `outcome` `PASS` or `FAIL`.

The entries are the strings of the document's `corpus_staleness` list, or `[]` when the field is absent. Read the field the way `host/node_sessions.py` → `_observe` already reads it for `Observations.report_stale`, through `STALENESS_FIELD`. Keep that existing `report_stale` call exactly as it is. The record is an addition, not a replacement.

A `questions` or `blocker` return records nothing. Recording never changes routing: a return carrying `corpus_staleness` is routed on its `outcome` alone, so it never parks a run.

**Where this layer stops.** This task wires recording into the driver only. An engine session records through Task 9's `report` verb, wired in plugin prose by Task 11. What the summary shows for each state is Task 8's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py` → `NodeSessions.__init__`, `_observe`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` → `EngineRequest`, and every row runner that builds a `NodeSessions`. Find them with `git grep -n "NodeSessions(" -- devscene-flow-host/src`, which today finds `loop_run.py`, `planning_run.py`, `run_gates_run.py`, `setup_run.py` and `single_row.py`. Thread the target through whichever request type each runner takes.
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` → the drive's setup and its `finally`
- `devscene-flow-host/tests/test_node_sessions.py`, and one drive test file: `tests/test_run_reports_drive.py` (new)

**Work:**

- [ ] In `host/node_sessions.py`, add a frozen `RunReportsTarget(repo_root: Path, state_dir: str, branch: str, needles: tuple[Needle, ...])`. Put it here and never in `host/run_reports.py`, which is Task 4's file and is only imported. Give `NodeSessions` an optional keyword `run_reports: RunReportsTarget | None = None`.
  - In `_observe`, after the existing staleness read, call `record_report` for a recorded return as defined above.
  - A `RecordError`, `OSError` or `ValueError` from it is narrated once as `run-reports: not recorded — <cause>` through `narrate`, and never raised.
  - Extend the module docstring's rule by the one bullet this adds.
- [ ] `commands/run_driver.py`:
  - Build one `RunReportsTarget` per drive beside the `observations.bind(...)` call. Use the invocation's worktree, `state_dir` and branch. Take its needles from `host/machine_paths.py` → `machine_needles(worktree=…, main_repo=…, home=…, log=…)`, with the same three roots `ObservationsTarget` uses.
  - Carry the target on `EngineRequest` to every row runner's `NodeSessions`.
  - In the `finally`, after `await observations.finish()`, call `await commit_run_reports(wrapper, invocation.worktree, state_dir, invocation.branch)` with the main checkout's wrapper the observations target uses. Narrate a returned line through the drive's narrator.
  - The commit runs on every drive end, a park and a hand-off included, so the record survives into a resumed job.
- [ ] `tests/test_node_sessions.py`: cases for:
  - each recorded agent and outcome writing the record;
  - an absent field recording `returns` with `[]`;
  - a `questions` return recording nothing;
  - an unrecorded agent, such as `layer-implementer`, recording nothing;
  - an unreadable planted record narrated rather than raised;
  - the existing `report_stale` behaviour unchanged.

  Every expected value is a literal written from the rules above.
- [ ] `tests/test_run_reports_drive.py`: drive the real driver over planted fixtures with the suite's fake agents. Reuse `tests/fake_planning_agent.py`, `tests/observed_run.py` and `tests/drive_scripts.py`, the way `test_branch_review_drive.py` and `test_observations_drive.py` do. Make each fake agent emit `corpus_staleness` exactly as the real agent's schema allows, per `harness-runs/lessons.md` → *"every path that stands in for that producer … write the field too"*.
  - (a) A planning drive whose writer returns two entries: after the drive the record is committed at `HEAD`, holding them under `task-plan-writer`.
  - (b) A planning drive whose writer omits the field: the committed record holds `task-plan-writer` with an empty list.
  - (c) A branch-review drive whose `branch-reviewer` returns one entry: the committed record holds it under `branch-reviewer`, the ledger's `Bg` is `[x]`, and no `question_<n>.md` was written.
  - (d) The same for a `skeptic-reviewer` drive: `C2g` is `[x]`, with no question file.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_node_sessions.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_reports_drive.py` passes.
- Read `tests/test_driver_return_fields.py`. If it lists the return fields the host reads per agent, add the reviewers' `corpus_staleness` read there. That file then joins `### Targets` as a test this task edits, and you run it the same way.
- Every other drive-test file you edited runs the same way and passes.
- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them.

**Deviations from plan:**

- `tests/test_driver_return_fields.py` was read, not edited: it checks only `host/run_exits.py` → `RETURN_FIELD_READS` against the planning graph's nodes, and the reviewers' nodes are in `task_branch_review` / `task_skeptic_review`, so there is no per-agent list to add the reviewers' read to.
- `tests/observed_run.py` was edited, though `### Targets` does not name it. The drive test needs its wrapper to commit `--unit review_plan_file` and the `run-reports` artifact, and it needs `ObservedRun.reopen` to reopen `Bg`/`Bm`/`C` or `C2g`/`C2m`/`C2f`. `run-reports` is accepted only under the opt-in `commits_run_reports` marker. Without it, the wrapper refuses the artifact as unknown, so `tests/test_observations_drive.py`, `tests/test_observations_kill.py` and `tests/test_clarification_digest_drive.py` keep their HEAD-order assertions. In drives where a recorded agent returned, those suites now log one `[run-drive] run-reports: not committed — …` line and leave the record untracked. None of these three files was edited, so none was run here; the Run gates phase's suite run verifies them.
- `tests/test_run_driver_walk.py` was edited: its three exact wrapper-call lists gain the drive-end `run-reports --push` call, made after `observations --push` because the plan writer returned. It was run and passed. `tests/test_run_driver_control.py` was read, not edited: its one exact list (`[_OBSERVATIONS_CALL]`) is a STOP-file drive with no agent return, and its other wrapper checks test membership. It was not run; the Run gates phase verifies it.
- **Assumption:** the outcome tested against the recorded set is the `Launch`'s `Completed` outcome, the one the walk routes on. A result `EntryLoopExecutor` rewrote (`returned` with questions read as `questions`, `PASS` over an entry read as `FAIL`) records nothing: a rewritten result does not pair with its usage today. Reversible by reading the document's own `outcome` instead.
- **Assumption:** `run_driver` builds the target's needles with a silent log, because `Observations.start` already logs a dropped needle of the same three roots. Reversible by passing the drive narrator.
- **Assumption:** a `corpus_staleness` that is present but not a list records `[]`, as an absent one does; the schemas never allow it. Reversible in `NodeSessions._record_report`.
