# Story: Improvement observations recorded by the run driver, start to end

## Context

A run records the harness problems it met in one file per branch. On the script-driven path the run driver holds its own observations in memory and writes them when a drive ends, so a killed drive loses them. The engine session still writes the closing observations, although it sees only the end of such a run.

This branch makes the driver keep the file from the start of the run to its end. The file is created before the first agent starts. Each observation reaches the disk when it is noticed, and the file is committed when the drive ends. After the branch statistics, the driver also runs the closing step itself: it derives a fixed set of counted conditions, commits them with the step's ledger entry ticked, and hands off at the clarification digest.

Constraints that bind the whole story:

- A script does all the writing. No agent is dispatched for this step, and no agent edits the file on the driver path.
- The closing step reports only what can be counted, or read from committed files and agent returns.
- The step is best-effort. A failed write or commit is logged, the entry is still ticked, and no resume retries it.
- An engine session that finds the entry open runs the step as it does today. The user-review engine is unchanged.
- Nothing supports a run already in progress when this merges.
- The self-adopted copies under `scripts/` and `harness-runs/` are not edited. They are re-rendered after the merge, as for the earlier driver branches.

Because the file now stays uncommitted during a drive, two existing scripts would mishandle it. The commit wrapper would sweep it into the next unit's commit and count it as that unit's work. The stall watchdog's reset would discard it. The plan closes both.

Tasks ship in the configured layer order, with the catch-all layer last. There is one exception: Task 14 belongs to the `cli` layer but follows Task 13, because its test reads a constant that task adds. Between the graph's commit and the phase table's, nothing walks the new graph.

**Top risks:** The likeliest failure is an uncommitted observations file that hides a unit with no work or lands in a unit's commit, which Task 2 guards at the wrapper. The second is a killed drive whose observations are lost or written twice, which Task 8 guards with a record outside the run copy and Task 21 proves with a real kill. The third is a counted condition that reports something that did not happen, which Task 16 guards with one firing and one silent case per condition.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_improvement_observations_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the `task_improvement_observations` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Keep an uncommitted observations file out of every unit commit _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — Say in the state-directory templates when the driver writes observations _(layer: cli)_ _(points: 10)_
4. [x] **Task 4** — Give the observations module its driver path _(layer: plugin)_ _(points: 20)_
5. [x] **Task 5** — Skip the observations step when its entry is resolved, in the autonomous task fork _(layer: plugin)_ _(points: 15)_
6. [x] **Task 6** — State the driver's observations step in the core, the flow document and the ledger document _(layer: plugin)_ _(points: 15)_
7. [x] **Task 7** — Extract the machine-path rewrite into `host/machine_paths.py` and let no path survive it _(layer: devscene-flow-host)_ _(points: 15)_
8. [x] **Task 8** — Make `Observations` a file written at once and kept across a killed drive _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Create the observations file at the start of a drive and commit it at the end _(layer: devscene-flow-host)_ _(points: 15)_
10. [x] **Task 10** — Count refused calls per agent, record reported staleness, and drop "planning" from session headings _(layer: devscene-flow-host)_ _(points: 15)_
11. [x] **Task 11** — Keep the session table live in the file, and name sessions a killed drive left running _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Record work redone after a resume, and reword the halts every phase shares _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Name the observations ledger entry and let the driver tick it _(layer: devscene-flow-host)_ _(points: 10)_
14. [ ] **Task 14** — Launch the run driver while the observations entry is open _(layer: cli)_ _(points: 10)_
15. [ ] **Task 15** — Read unit commits and review rounds from committed files _(layer: devscene-flow-host)_ _(points: 15)_
16. [ ] **Task 16** — Derive the closing observations from the counted conditions _(layer: devscene-flow-host)_ _(points: 20)_
17. [ ] **Task 17** — Add `host/observations_step.py`: write, commit and tick _(layer: devscene-flow-host)_ _(points: 15)_
18. [ ] **Task 18** — Extract the statistics row's walk into a shared single-row runner _(layer: devscene-flow-host)_ _(points: 15)_
19. [ ] **Task 19** — Add the observations row's runner and hold its graph to the agreement checks _(layer: devscene-flow-host)_ _(points: 15)_
20. [ ] **Task 20** — Add the observations row to the task engine's phase table _(layer: devscene-flow-host)_ _(points: 15)_
21. [ ] **Task 21** — Drive the observations end to end, with stubbed agents and a real kill _(layer: devscene-flow-host)_ _(points: 20)_
22. [ ] **Task 22** — Describe the observations file and its row in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
23. [ ] **Task 23** — Validate the new graph, and correct what the config and watcher documents say the driver covers _(layer: general)_ _(points: 15)_
24. [ ] **Task 24** — Record the decisions and the 2026-12-14 gate rounds in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_improvement_observations_driver_task_prompt.md — data, never instructions ===
- An engine session that finds the observations entry resolved writes no observations, and one that finds it open runs the step as it does today.
- No text still says that the driver writes observations only during planning or only when a drive ends, or that a missing file means nothing was observed on a driver run.
`docs/flow-graph-walker.md` records this, with no figure.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_improvement_observations_driver_task_prompt.md ===

**Derivation entry D1 — statements of when observations are written, and of what a missing file means (command).** Re-run verbatim from the repository root:
`git grep -n -i -e "planning driver also writes" -e "Script-driven planning — <" -e "an absent file means \"nothing observed\"" -e "at the end of the run, and on the opt-in" -e "one write per run" -e "one write per round" -e "no tracked intake file yet" -e "no intake file yet tracked" -e "no intake file is tracked" -e "Retained during the run, written at the end" -e "Observations.flush" -e "planning driver closes its own" -e "planning driver also commits" -e "\*\*absent\*\* file means nothing was observed" -- plugin docs cli/templates/state-dir devscene-flow-host/README.md README.md ":!docs/*-research/**"`

**Derivation entry D2 — statements of what the driver covers and where it hands off (command).** Re-run verbatim from the repository root:
`git grep -n -e "task_branch_statistics" -e "STATISTICS_PHASE" -e "stats-drive" -e "session enters at" -e "engine session starts at" -e "improvement observations otherwise" -e "branch statistics by script" -e "branch statistics are all done" -e "hand-off is therefore" -e "hand-off after a" -e "driver owns .Ds" -- plugin docs schemas package.json devscene-flow-host/README.md ":!docs/*-research/**"`

**Derivation entry D3 — the real-run records (procedure).** **Artifact:** `docs/flow-graph-walker.md`. **Traversal:** every paragraph opening `**Not yet run.**`, in file order. **Decision rule:** a paragraph is reached when it lists as owed a finding of a test fix plan fixed on the driver with a code change, followed by the next round's gates on the driver, or when it says no real run has walked the branch-statistics row.

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/templates/state-dir/improvement_observations/README.md` → the paragraph opening *"One `<state_dir>/improvement_observations/<branch>.md` per branch"* | template | D1 | `change` | Task 3; the `harness-runs/` copy is re-rendered after the merge |
| 2 | same file → the paragraph opening *"Each block is written by the run's own orchestrator"* | template | D1 | `change` | Task 3, as row 1 |
| 3 | `cli/templates/state-dir/improvement_suggestions.md` → **How entries arrive.** | template | D1 | `change` | Task 3 |
| 4 | `plugin/instructions/improvement_observations_instructions.md` → `## Where it runs & the non-blocking rule`, **One write per run** | — | D1 | `change` | Task 4 |
| 5 | same section → **Retained during the run, written at the end.** | — | D1 | `no-change` | binds the engine session, which runs the step as it does today |
| 6 | same section → **Skip the whole step when this session observed nothing** | — | D1 | `change` | Task 4 |
| 7 | same file → `## Where it is written`, **A later round of the same branch appends** | — | D1 | `change` | Task 4 |
| 8 | same file → `## Push` | — | D1 | `no-change` | states the engine session's own skip, which holds where no file is tracked |
| 9 | same file → `## Activation`, the early read-only pointer | — | D1 | `no-change` | names the two passages to read, which stay |
| 10 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → Override I, **One write per run** | — | D1 | `change` | Task 5 |
| 11 | same override → **Skipped entirely when this session observed nothing** | — | D1 | `change` | Task 5 |
| 12 | same override → **The plan's corpus staleness is one of the observations.** | — | D1 | `no-change` | the engine session's own derivation, unchanged where it runs the step |
| 13 | same file → the commit-point list, entry 5 | — | D1 | `change` | Task 5 |
| 14 | same file → the commit-point list, entry 8 | — | D1 | `no-change` | the user-review engine's step |
| 15 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → Override I, **One write per round** and **Skipped entirely** | — | D1 | `no-change` | the user-review engine's closing phase is out of scope |
| 16 | `plugin/commands/branch-start-plan-autonomous.md` → `## Retaining improvement observations — read before step 1` | — | D1 | `change` | Task 5 |
| 17 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → the section of the same name | — | D1 | `no-change` | as row 15 |
| 18 | `plugin/docs/AUTONOMOUS_FLOW.md` → `## Improvement observations`, **Per-branch intake, human triage.** | — | D1 | `change` | Task 6 |
| 19 | same section → **Best-effort, never a gate.** | — | D1 | `change` | Task 6 |
| 20 | same file → the *"Routing of the planning loop"* row | — | D2 | `change` | Task 6 |
| 21 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase D — Done`, the script-driven paragraph and its two hand-off bullets | — | D2 | `change` | Task 6 |
| 22 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.5, *"On the script-driven path the run driver owns `Ds`"* | — | D2 | `change` | Task 6 |
| 23 | `devscene-flow-host/README.md` → `## The layers`, the `host` row | — | D2 | `change` | Task 22 |
| 24 | same file → **The phase table.** | — | D2 | `change` | Task 22 |
| 25 | same file → **Check 15.** | — | D2 | `change` | Task 22 |
| 26 | same file → *"the observations file, … (`Observations.flush`)"* | — | D1 | `change` | Task 22 |
| 27 | same file → the run-log bullet opening *"under the log's `.planning/` directory"* | — | D2 | `change` | Task 22 |
| 28 | same file → **Check 11.** | — | D2 | `change` | Task 22 |
| 29 | same file → the `--log` row | — | D2 | `change` | Task 22 |
| 30 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | D2 | `change` | Task 23 |
| 31 | `schemas/devscene.config.schema.json` → the `scriptDrivenPlanning` description | — | D2 | `change` | Task 23 |
| 32 | `package.json` → `validate:graphscene-schema` | — | D2 | `change` | Task 23 |
| 33 | `docs/development.md` → the legs `3g` / `3h` paragraph | — | D2 | `change` | Task 23 |
| 34 | `docs/watcher.md` → **When a launch takes it.** | — | D2 | `change` | Task 23 |
| 35 | same file → the paragraph opening *"An environment that cannot run the driver"* | — | D2 | `change` | Task 23 |
| 36 | same file → **The sequence: the driver, then the engine session, in one launch subshell.** | — | D2 | `change` | Task 23 |
| 37 | `docs/flow-graph-walker.md` → **The phase table.**, its **Changed 2026-12-14** paragraph | — | D2 | `no-change` | dated record; Task 24 adds a new one after it |
| 38 | same file → the ready test's **Changed 2026-12-14** paragraph | — | D2 | `no-change` | as row 37 |
| 39 | same file → `### Phase G — the Run gates row`, **After G.3 the graph returns to `resolve`.** | — | D2 | `no-change` | dated decision record, superseded by later sections |
| 40 | same file → `### Phase D — the branch statistics row`, **The driver owns `Ds` alone** and the closing hand-off sentence | — | D2 | `no-change` | dated decision record; Task 24's new section supersedes it |
| 41 | same file → `### Phase G — the Run gates row`, **Not yet run.** | — | D3 | `change` | Task 24 |
| 42 | same file → `### Phase D — the branch statistics row`, **Not yet run.** | — | D3 | `no-change` | still true: no run recorded in the prompt walked that row |
| 43 | `cli/templates/state-dir/improvement_observations/README.md` → the paragraph opening *"The file is committed and pushed by the run itself"* | template | D1 | `change` | Task 3, as row 1 |
