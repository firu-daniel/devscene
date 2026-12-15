# Story: A per-branch run summary file, written by a script and committed by the task engine's Done summary

## Context

This branch adds `<state_dir>/run_summaries/<branch>.md`. A script in the flow host writes it from the run's artifacts, the ledger, `git` and a committed record of agent returns. The autonomous task engine's Done summary becomes the task-run section the script writes, plus the two things only the session witnessed: gate runs it saw go uncollected, and the dev-server teardown. Each run appends its own section once and never rewrites it. This branch writes the task run's section only.

Agents never write the file. The plan writer, `branch-reviewer` and `skeptic-reviewer` report corpus staleness as a `corpus_staleness` return field. The two reviewers gain that field on this branch. A report reaches the committed record `<state_dir>/run_summaries/<branch>_reports.json` by one of two routes. On the drivers, the flow host observes the return and commits the record at the end of the drive. In an engine session, the session writes the return object to a scratch file and runs the script's `report` verb, then commits the record. Both routes reach one record, so the summary can tell three states apart for the plan writer's staleness: entries, "none reported" and "not reported".

Two new artifact kinds go through the existing commit wrapper. `run-reports` commits the record and `run-summary` commits the file. The semi-autonomous fork keeps the core's prose Done summary. It has no ledger to read, so the summary is the autonomous task fork's alone.

**Ship order is not the configured layer order.** Every task is contract-before-consumer, and the steps are as follows. The commit wrapper's artifact kinds come first (cli), because the flow host's drive tests commit through the real wrapper. The reviewers' return field and schemas come next (plugin), because the driver checks returns against those schemas. The cli check that holds the reviewers' wording to the writer's follows them. The flow host's record, driver wiring, readers, renderer and command come after that. Then the cli wrapper that runs the command. Then the plugin prose that calls the wrapper. The catch-all tasks come last: the self-adopted script copies and the developer documentation.

**Top risks:** A record write that never reaches a commit would turn "none reported" into "not reported", and a resumed job would then misreport the staleness state. Task 5 commits the record at drive end, Task 11 commits it after each in-session report, and Task 9 checks the three states through a real driver drive. Second, phase lines that drift from the ledger's real forms: a seeded skip read as not enabled, or the headless QA skip read as a pass. Tasks 6 and 8 each test one case per form, with fixtures copied from the ledger template. Third, a machine path leaking into a committed file. Task 4 scrubs the record and Task 8 scrubs the section, each with a test that plants the checkout's own root.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. Only the committing role flips a marker to `[x]`. In every flow that runs the unit loop, that role is the commit step, `commit-on-branch.sh --unit`. In the supervised flow, which runs no unit loop, it is the orchestrator itself. So no implementer ever changes a marker here, or edits any other line of this section, while a run is iterating this index. `[ ]` markers elsewhere, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_run_summary_file/task_<K>_plan.md`.

1. [x] **Task 1** — Add the `run-reports` and `run-summary` artifact kinds, keep the reports record out of unit commits, and add the `run_summaries` state directory _(layer: cli)_ _(points: 20)_
2. [x] **Task 2** — Give `branch-reviewer` and `skeptic-reviewer` a `corpus_staleness` return field _(layer: plugin)_ _(points: 15)_
3. [x] **Task 3** — Hold the three agents' `corpus_staleness` type wording identical with a static check _(layer: cli)_ _(points: 10)_
4. [ ] **Task 4** — Read and write the run reports record _(layer: devscene-flow-host)_ _(points: 20)_
5. [ ] **Task 5** — Record the three agents' staleness on every driver drive and commit it at drive end _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Read a task run's outcome and phase facts from the ledger and artifacts _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Read a task run's review and hand-off facts _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Render the task-run section from a packaged template and append it once _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Add the `devscene-run-summary` command with its `write` and `report` verbs _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Ship `run-summary.sh`, the wrapper that runs the command _(layer: cli)_ _(points: 15)_
11. [ ] **Task 11** — Add the run reports instruction module and record reports in the planning fork and the core _(layer: plugin)_ _(points: 20)_
12. [ ] **Task 12** — Make the autonomous task fork's Done summary the run summary file _(layer: plugin)_ _(points: 20)_
13. [ ] **Task 13** — Describe the run summary in the plugin's flow documents _(layer: plugin)_ _(points: 10)_
14. [ ] **Task 14** — Copy the changed outer-loop scripts into this repository's self-adopted `scripts/` _(layer: general)_ _(points: 5)_
15. [ ] **Task 15** — Record the run summary in the developer documentation _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Add a per-branch run summary file with a fixed structure, built by a script from the run's artifacts, and make the task engine's Done summary write it and commit it on the branch."* The register also takes in this decision from the same prompt: *"`branch-reviewer` and `skeptic-reviewer` report a conventions document that the branch has made stale as a `corpus_staleness` return entry."*

**Derivation entry D1 — Done-summary sites (command).** Re-run verbatim: `git grep -lE 'Done summary' -- plugin docs README.md ARCHITECTURE.md cli/templates ':!docs/*-research/**'`. The research directories are excluded deliberately. They are dated records of what was measured, and they are superseded rather than edited (`.claude/context/conventions.md` → `## Documents of record`).

**Derivation entry D2 — corpus-staleness sites (command).** Re-run verbatim: `git grep -lE 'corpus_staleness|Corpus staleness|corpus staleness' -- plugin docs README.md ARCHITECTURE.md cli/templates ':!docs/*-research/**'`

**Derivation entry D3 — Phase-D artifact-kind sites (command).** Re-run verbatim: `git grep -lE 'clarification-digest' -- plugin docs README.md ARCHITECTURE.md cli/templates/scripts/README.md cli/templates/state-dir ':!docs/*-research/**'`

**Derivation entry D4 — sites listing the outer-loop scripts a session runs (command).** Re-run verbatim: `git grep -lE 'prompt-injection-screen\.sh' -- docs plugin/docs README.md ARCHITECTURE.md cli/templates/claude cli/templates/scripts/README.md ':!docs/*-research/**'`

**Derivation entry D5 — lessons-ledger rows (procedure).** **First step, runnable:** `grep -nE '^## |^- \*\*' harness-runs/lessons.md`. **Artifact:** the standing lessons ledger. **Traversal:** its topic headings in file order, then the one-line rules under each, reading each rule's bold text and never its attribution. **Decision rule:** a rule is reached when its bold text constrains an agent's return, a field one component writes and another reads, a text template a program renders, a shared instruction module, or one rule stated in two agent definitions.

**Derivation entry D6 — citation-roster sites (command).** Re-run verbatim: `git grep -lE '^## Who may cite this$' -- plugin`. It reaches every shared module that keeps a closed citer roster, so each module `plugin/instructions/run_reports.md` cites, and that module itself once Task 11 has created it.

**Closure invariant:** every site any of D1–D6 reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/templates/state-dir/qa_reviews/README.md` ("blocked" vs failed in the Done summary) | — | D1 | `no-change` | It describes the QA phase's Done-summary clause. The run summary's QA line keeps that distinction (Task 6). |
| 2 | `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md` | — | D1 | `no-change` | The user-review fix flow, which is not this branch's work. |
| 3 | `docs/analyze.md` (staleness "written to the branch's improvement-observations intake and the run's closing Done summary") | — | D1, D2 | `change` | Task 15 |
| 4 | `docs/cli.md` → *"Two families land in `scriptsDir`"* and the `remote` check | — | D1, D4 | `change` | Task 15: the scripts a session runs gain `run-summary.sh`. The `remote` check's Done-summary sentence is unchanged. |
| 5 | `docs/development.md` (gate legs 3g/3h; the headless-run check's "Done summary carrying the `QA (Phase E): skipped` line") | — | D1, D3 | `change` | Task 15: the Done summary becomes the run summary's task-run section, whose QA line Task 8 renders as `- **QA:** skipped — …` plus an owed-before-merge `/devscene:branch-qa-test <branch>` line, so the check's clause is reworded to name those lines. The gate-leg mention is unrelated. |
| 6 | `docs/flow-graph-walker.md` (Phase D's five entries; the prompt-injection screen's scratch verdict file) | — | D1, D4 | `no-change` | The ledger entries are unchanged, and `D` still carries the Done summary. The screen text is unrelated. |
| 7 | `docs/remote-execution.md` ("Each autonomous fork's `## Override K` … owns that wording") | — | D1 | `change` | Task 15: the task run's wording moves to the run summary template. |
| 8 | `plugin/commands/branch-start-plan-autonomous.md` ("Per-run statistics and the Done summary stay per-run-copy") | — | D1 | `change` | Task 13 |
| 9 | `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | D1 | `no-change` | The user-review engine's section is not this branch's work. |
| 10 | `plugin/docs/AUTONOMOUS_FLOW.md` → §6 *The closing phase* and `## The wiring table` | — | D1, D2, D4 | `change` | Task 13 |
| 11 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | D1 | `no-change` | A whiteboard sketch of phase order. Phase order is unchanged. |
| 12 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.8` and the ledger template | — | D1, D3 | `no-change` | The completion check and `D` still precede the Done summary. Task 12 orders the summary write after the `D` flip. |
| 13 | `plugin/instructions/clarification_digest_instructions.md` → `## Surfacing it in the Done summary` | — | D1, D3 | `no-change` | It still binds the user-review fork. Task 12 stops the task fork from emitting it. |
| 14 | `plugin/instructions/dispatch_discipline_instructions.md` → `## The disclosure line` | — | D1 | `no-change` | The run summary carries that line's own form, `none` included (Task 7/8). |
| 15 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | D1 | `no-change` | The docs engine's section is not this branch's work. |
| 16 | `plugin/instructions/docs_phase_instructions.md` | — | D1 | `no-change` | "Proceeds to its Done summary" is still true. |
| 17 | `plugin/instructions/improvement_observations_instructions.md` → `## Surfacing it in the Done summary` | — | D1 | `no-change` | It still binds the user-review fork. Task 12 repoints the task fork's Override I. |
| 18 | `plugin/instructions/mode_contract.md` (`<next_step_note>` row) | — | D1 | `no-change` | `<next_step_note>` still closes the Done summary (Task 12). |
| 19 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` (Overrides I, J, K, the commit-point list) | — | D1, D2, D3 | `change` | Task 12 |
| 20 | `plugin/instructions/plan_orchestration_instructions_core.md` → B.1, C2.1 and the D.2 Corpus staleness bullet | — | D1, D2 | `change` | Task 11 |
| 21 | `plugin/instructions/qa_test_instructions.md` | — | D1 | `no-change` | The standalone QA command's own report. |
| 22 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` (writer returns; "rolled up in the Done summary") | — | D1 | `change` | Task 11: the plan writer's return is recorded in-session. |
| 23 | `plugin/instructions/unit_loop_core.md` step 6 | — | D1 | `no-change` | The progress line is unchanged. Dispositions are now read from commit bodies (Task 7). |
| 24 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | D1 | `no-change` | Not this branch's engine. |
| 25 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | D1 | `no-change` | Not this branch's engine. |
| 26 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | D1 | `no-change` | Not this branch's engine. |
| 27 | `docs/structured-agent-returns.md` (the fields decision; *the third path, a script caller*) | — | D2, D4 | `change` | Task 15: records the second script caller, which takes the return object rather than the whole `Agent` result. |
| 28 | `plugin/agents/task-plan-reviewer.md` (no task targets a conventions document) | — | D2 | `no-change` | The plan reviewer's rule is unchanged. |
| 29 | `plugin/agents/task-plan-writer.md` → `### Return fields` → `corpus_staleness` | — | D2 | `no-change` | It is the wording source that Task 3 holds the reviewers to. |
| 30 | `plugin/schemas/task-plan-writer.return.json` | — | D2 | `no-change` | Its shape is unchanged. |
| 31 | `docs/watcher.md` → the scripts table and the driver-then-session sequence | — | D3, D4 | `change` | Task 15: the table gains `run-summary.sh`. The sequence is unchanged. |
| 32 | `plugin/instructions/README.md` (the enumeration of what the directory holds) | — | D3 | `change` | Task 11: it names the run reports module. |
| 33 | `cli/templates/claude/settings.autonomous.json` (the comment counting the scripts the session runs) | — | D4 | `change` | Task 10 |
| 34 | `cli/templates/scripts/README.md` (the non-generated family) | — | D4 | `change` | Task 10 |
| 35 | `harness-runs/lessons.md` → *"Keep a machine-read contract the model never acts on … in a plugin file outside the agent definition"* | — | D5 | `no-change` | A constraint, honoured by Task 2: the schemas stay in `plugin/schemas/`. |
| 36 | `harness-runs/lessons.md` → *"A value a script or graph may route on … is one token with no space"* | — | D5 | `no-change` | A constraint, honoured by Task 1 and Task 9 (`run-reports`, `run-summary`, `written:`, `unchanged:`). |
| 37 | `harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places … ships the static check"* | — | D5 | `no-change` | A constraint, honoured by Task 3. |
| 38 | `harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"* | — | D5 | `no-change` | A constraint, honoured by Task 8. |
| 39 | `harness-runs/lessons.md` → *"Before a strict parser accepts text a host tool adds to a result …"* | — | D5 | `no-change` | A constraint, honoured by Task 9: `report` takes the return object only, never the `Agent` frame. |
| 40 | `harness-runs/lessons.md` → *"When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer … write the field too"* | — | D5 | `no-change` | A constraint, honoured by Task 5: the drive tests' fake agents emit `corpus_staleness` the way the real agents do, and so do the planted records. |
| 41 | `harness-runs/lessons.md` → *"Before code consumes a field of another component's type, read how that type's existing consumers use it …"* | — | D5 | `no-change` | A constraint, honoured by Task 5: it reads `corpus_staleness` the way `host/node_sessions.py` → `_observe` already does. |
| 42 | `harness-runs/lessons.md` → *"A shared instruction module carries only what its runtime reader acts on …"* | — | D5 | `no-change` | A constraint, honoured by Task 11: the new module holds only the recording steps, and the design reasoning goes to Task 15's developer documentation. |
| 43 | `plugin/instructions/agent_return_contract.md` → `## Who may cite this` | — | D6 | `change` | Task 11: `run_reports.md` cites `## Reading a return`, so it joins the roster `cli/test/agent-return-schemas.test.mjs` holds equal to the citers. |
| 44 | `plugin/instructions/finding_grades.md` → `## Who may cite this` | — | D6 | `no-change` | `run_reports.md` does not cite it: a report is never a finding. |
| 45 | `plugin/instructions/main_repo_resolution.md` → `## Who may cite this` | — | D6 | `change` | Task 11: `run_reports.md` carries the `<MAIN_REPO>` row, so it joins the roster and the roster sentence's count rises by one (`cli/test/main-repo-resolution-corpus.test.mjs`). |
| 46 | `plugin/instructions/plan_review_rounds.md` → `## Who may cite this` | — | D6 | `no-change` | `run_reports.md` does not cite it. |
| 47 | `plugin/instructions/probe_route.md` → `## Who may cite this` | — | D6 | `no-change` | `run_reports.md` does not cite it. |
| 48 | `plugin/instructions/prompt_injection_screen.md` → `## Who may cite this` | — | D6 | `no-change` | `run_reports.md` does not cite it; the `report` verb's contrast with the screen's `verdict` verb is recorded in `docs/` by Task 15. |
| 49 | `plugin/instructions/review_files.md` → `## Who may cite this` | — | D6 | `no-change` | `run_reports.md` does not cite it. |
| 50 | `plugin/instructions/untrusted_input.md` → `## Who may cite this` | — | D6 | `no-change` | `run_reports.md` does not cite it: the record step copies an agent's return object and reads no task data. |
| 51 | `plugin/instructions/run_reports.md` (new) → `## Who may cite this` | — | D6, after Task 11 | `change` | Task 11 creates it with the two autonomous forks on its roster; Task 13 adds `plugin/docs/AUTONOMOUS_FLOW.md` in the same edit as its wiring-table row. |
