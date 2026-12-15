### Task 15 — Record the run summary in the developer documentation

**Goal:** Bring the developer documents under `docs/` in line with what this branch shipped, and record the one decision it took against an existing decision of record. The documents to cover:

- the run summary file and its reports record;
- `run-summary.sh` among the scripts a session runs;
- the task run's headless-QA wording moving from Override K to the run summary template;
- reviewers reporting corpus staleness as a return field;
- the second script caller of an agent's return, which takes the return object rather than the whole `Agent` result.

**What shipped, which these documents describe and must not restate beyond a pointer:**

- **`<state_dir>/run_summaries/<branch>.md`.** One file per branch. Each run appends one section, and a written section is never rewritten. The task run's section is written by `devscene-run-summary write` (`devscene-flow-host/src/devscene_flow_host/commands/run_summary.py`), run through `<scripts_dir>/run-summary.sh`. Its template is `devscene-flow-host/src/devscene_flow_host/host/summary_templates/task_run.md`. The task engine commits it with `--artifact run-summary` (`plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override L — the run summary file (autonomous fork only)`).
- **`<state_dir>/run_summaries/<branch>_reports.json`.** The committed record of what `task-plan-writer`, `branch-reviewer` and `skeptic-reviewer` returned as `corpus_staleness`.
  - The drivers record it in `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py` and commit it at drive end.
  - An engine session records it through `run-summary.sh report` (`plugin/instructions/run_reports.md` → `## Recording a report`) and commits it with `--artifact run-reports`.
  - The summary reads the plan writer's staleness as entries, "none reported" or "not reported".
- **`branch-reviewer` and `skeptic-reviewer`** return `corpus_staleness` in the plan writer's two types. It is never a question and never a finding.
- **The session writes the return object only.** In the engine session, `report` takes the agent's return object written by the session, not the whole `Agent` result. This is unlike `prompt-injection-screen.sh`'s `verdict` verb, which takes the whole result and unwraps it in code.

**Where this layer stops.** Only `docs/` files. Plugin and template prose were Tasks 10–13. The conventions documents under `.claude/context/` are not edited by any task. `.claude/context/conventions.md` → `## Commit-message policy` lacks the two new fixed subjects, and that is reported as corpus staleness, for a supervised edit.

### Targets

- `docs/structured-agent-returns.md` → the decision paragraph *"Decision — the third path, a script caller."*
- `docs/remote-execution.md`, the bullet ending *"Each autonomous fork's `## Override K — headless QA skip (autonomous fork only)` owns that wording"*
- `docs/watcher.md`, the table of scripts that holds the `prompt-injection-screen.sh` row
- `docs/cli.md` → **Two families land in `scriptsDir`**, wherever it names the scripts the orchestrating session runs
- `docs/development.md`, the headless-run check's pass condition, the sentence carrying *"the Done summary carrying the `QA (Phase E): skipped` line"*
- `docs/analyze.md`, the sentence saying corpus staleness is *"written to the branch's improvement-observations intake and the run's closing Done summary"*

**Work:**

- [ ] `docs/structured-agent-returns.md`: under the script-caller decision, add a dated paragraph in the form the document's other dated paragraphs take: **Added `<date>` (`feat_run_summary_file`).** It covers:
  - the second script caller, `run-summary.sh report`, and that it takes the return object, not the `Agent` result;
  - its **Reason**: the record gates nothing, so a mis-copied entry changes one hand-off line and parks no run, and a Python port of the frame unwrap would be a second copy of `pis_unwrap_vlines`;
  - its **Cost**: `## Reading a return` step 1 is applied by the model, not in code.

  It also states that `branch-reviewer` and `skeptic-reviewer` gained `corpus_staleness`, whose type wording `cli/test/agent-return-schemas.test.mjs` holds identical to the plan writer's.
- [ ] `docs/remote-execution.md`: the task run's QA wording is now owned by the run summary template (`devscene-flow-host/src/devscene_flow_host/host/summary_templates/task_run.md`). The headless skip appears there twice: as the **QA** phase line, and as the owed-before-merge `/devscene:branch-qa-test <branch>` line. A user-review round's wording stays its fork's Override K's. Keep the quoted wording, which is unchanged.
- [ ] `docs/watcher.md`: add a `run-summary.sh` row to the scripts table, in the table's cell form. It is run by the task engine session to write the run summary and to record an agent's report. It hands off to `devscene-run-summary` through `hr_flow_host_exec`, and exits `2` naming `flow-host-provision.sh` when the flow host is unprovisioned.
- [ ] `docs/cli.md` and `docs/analyze.md`.
  - `docs/cli.md`: name `run-summary.sh` among the outer-loop scripts the orchestrating session runs, with the count corrected, wherever the section counts or lists them.
  - `docs/analyze.md`: staleness is also reported by `branch-reviewer` and `skeptic-reviewer`, and reaches the run summary file's **Owed after branch merge** section, beside the improvement-observations intake.

- [ ] `docs/development.md`: the headless-run check's pass condition names a Done-summary line the task run no longer prints. After this branch the Done summary is the run summary's task-run section (Task 12), which Task 8's template renders as `` - **QA:** skipped — this run was launched headless by the watcher, … `` under `### Phases`, plus `- **QA:** run /devscene:branch-qa-test <branch> from a terminal session before merging.` under `### Owed before branch merge`. Reword only the clause *"the Done summary carrying the `QA (Phase E): skipped` line"* so it names those two lines, and say they are also in the committed `<state_dir>/run_summaries/<branch>.md`. Keep every other condition of the check, and its recording sentence, unchanged.

**Verification:**

- Every repo-relative path and `→` heading you added resolves. List the paths with `grep -on '`[a-z][A-Za-z0-9_./-]*\.\(md\|py\|sh\|mjs\)`' docs/structured-agent-returns.md docs/remote-execution.md docs/watcher.md docs/cli.md docs/analyze.md docs/development.md`, and `ls` each one this task introduced.
- Every tree guard registered over this task's paths passes, as `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7 runs them.
- `grep -n 'QA (Phase E): skipped' docs/development.md` prints nothing, and `grep -n 'branch-qa-test' docs/development.md` shows the reworded check.
- No sentence you wrote names a path on this machine.
