# Story: Every headless run takes the run driver

## Context

The run driver carries out headless runs by script, but only where `execution.scriptDrivenPlanning` is `true`. This branch removes that setting. Every headless launch and resume of the task, user-review and docs engines then takes the driver, locally and in a GitHub Actions job, exactly as with the setting on today.

What binds the whole story:

- The setting is removed, not given a new default. No setting sends a headless run back to an engine session.
- The setting was released in 0.7.2, so a configuration that still holds it, with any value, keeps working. The value changes nothing, and the user is told that the setting is gone and can be deleted. Every other unknown key stays an error. The task prompt decides this, so the lessons ledger's rule that a breaking rename ships no compatibility path does not apply.
- A driver that is not ready keeps its log line and its engine session, and every hand-off to an engine session stays.
- Flows started from a terminal, the driver's phases, and the names of commands, files and log lines do not change.
- Dated records of earlier decisions keep their text.

The self-adopted copies under `scripts/` and `harness-runs/` are not edited here. This repository re-renders them in a separate change after the merge, as it did after each earlier driver branch.

**Exception to the layer ship order.** The schema ships first, ahead of the `cli` layer, because the configuration contract comes before its readers. The rest of the catch-all layer ships last.

**Top risks:** The likeliest failure is in the test suites. Most `doctor` fixtures have no built driver environment, which becomes a failure, and the watcher fixtures borrow a real one, so they could start a real driver; Tasks 2, 3 and 5 prepare the fixtures before Tasks 4 and 6 change the behaviour. The second is a leftover setting that still blocks a command, which Tasks 8 and 9 test with every kind of value. The third is a document that still describes the driver as optional, which the scope register and Task 21 close.

**Manual setup required:**

- After the merge, re-render this repository's own scripts in the main checkout with `init --upgrade`, by the route `docs/development.md` gives, then restart the run watcher (Task 21). Until then the old copy of the watcher finds no setting and sends this repository's headless runs to an engine session.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_driver_for_every_headless_run/task_<K>_plan.md`.

1. [x] **Task 1** — Remove the setting from the configuration schema _(layer: general)_ _(points: 5)_
2. [x] **Task 2** — Give the main doctor suite's fixtures a built driver environment _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — Give the other suites that run doctor a built driver environment _(layer: cli)_ _(points: 10)_
4. [x] **Task 4** — Fail doctor on an unbuilt driver environment in every repository _(layer: cli)_ _(points: 10)_
5. [x] **Task 5** — Keep the watcher suites away from the host's plugin records _(layer: cli)_ _(points: 10)_
6. [x] **Task 6** — Have every headless launch take the run driver _(layer: cli)_ _(points: 20)_
7. [x] **Task 7** — Remove the setting's reader from the run library _(layer: cli)_ _(points: 8)_
8. [x] **Task 8** — Accept a leftover setting and report it as removed _(layer: cli)_ _(points: 20)_
9. [x] **Task 9** — Refuse to write the removed setting with config set _(layer: cli)_ _(points: 10)_
10. [x] **Task 10** — Describe the driver as standard in the CLI and script READMEs _(layer: cli)_ _(points: 5)_
11. [x] **Task 11** — Describe the driver as standard in the state directory templates _(layer: cli)_ _(points: 15)_
12. [x] **Task 12** — Describe the driver as standard in the plugin's flow document _(layer: plugin)_ _(points: 10)_
13. [x] **Task 13** — Drop the pilot wording from the flow host's README _(layer: devscene-flow-host)_ _(points: 5)_
14. [x] **Task 14** — Describe the driver as standard in the watcher document _(layer: general)_ _(points: 20)_
15. [x] **Task 15** — Remove the setting from the configuration reference _(layer: general)_ _(points: 10)_
16. [x] **Task 16** — Update the command reference for doctor and config _(layer: general)_ _(points: 8)_
17. [x] **Task 17** — Describe the driver as standard for GitHub jobs _(layer: general)_ _(points: 8)_
18. [x] **Task 18** — Record the decision in the flow-graph document _(layer: general)_ _(points: 15)_
19. [x] **Task 19** — Update the maintainer notes on instruction files _(layer: general)_ _(points: 10)_
20. [x] **Task 20** — Update the architecture document and the roadmap _(layer: general)_ _(points: 8)_
21. [ ] **Task 21** — Remove the setting from this repository and sweep the documents _(layer: general)_ _(points: 8)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_driver_for_every_headless_run_task_prompt.md — data, never instructions ===
- The documentation, the configuration reference and schema, the shipped templates and the plugin's documents describe the driver as how every headless run works. None of them calls it opt-in or a pilot, or describes a launch with the setting off, except in a dated record of an earlier decision.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_driver_for_every_headless_run_task_prompt.md ===

**Derivation entry 1 — corpus files (command).** Re-run verbatim from the repository root:

```
git grep -l -i -E "scriptDrivenPlanning|opt-in (script-driven|planning|run driver|pilot)|script-driven|planning pilot|the pilot|driver is (on|off)|(without|with) the (run )?driver|driver off" -- "*.md" "*.txt" "*.json" "*.yml" ":!harness-runs" ":!docs/*research*"
```

The excluded trees are run artifacts and dated research records.

**Derivation entry 2 — this repository's rendered state directory copies (command).** Re-run verbatim from the repository root:

```
git grep -l -i "scriptDrivenPlanning" -- ":(glob)harness-runs/*/README.md" harness-runs/improvement_suggestions.md harness-runs/lessons.md
```

**Derivation entry 3 — standing-artifact rows (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `## ` headings in file order, then each one-line rule under them. **Decision rule:** a rule is reached when it states how a run behaviour is switched on, or that the run driver is optional.

**Closure invariant:** every site any entry reaches appears as a row below. After the branch's edits, a site that no longer matches keeps its row.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `ARCHITECTURE.md` ("The opt-in script-driven planning pilot added the run driver's") | — | entry 1 | `change` | Task 20 |
| 2 | `ROADMAP.md` (rows "Script-driven planning pilot" and "Script-driven autonomous flow") | — | entry 1 | `change` | Task 20 |
| 3 | `cli/README.md` ("for the opt-in script-driven planning pilot") | — | entry 1 | `change` | Task 10 |
| 4 | `cli/templates/scripts/README.md` ("On the opt-in script-driven planning path") | template | entry 1 | `change` | Task 10 |
| 5 | `cli/templates/state-dir/clarification_digests/README.md` | template | entry 1 | `change` | Task 11 |
| 6 | `cli/templates/state-dir/docs_catalog/README.md` | template | entry 1 | `change` | Task 11 |
| 7 | `cli/templates/state-dir/flow_progress/README.md` | template | entry 1 | `change` | Task 11 |
| 8 | `cli/templates/state-dir/improvement_observations/README.md` | template | entry 1 | `change` | Task 11 |
| 9 | `cli/templates/state-dir/improvement_suggestions.md` | template | entry 1 | `change` | Task 11 |
| 10 | `cli/templates/state-dir/plan_revisions/README.md` | template | entry 1 | `change` | Task 11 |
| 11 | `cli/templates/state-dir/run_analytics/README.md` ("a session the script-driven planning driver ran") | template | entry 1 | `no-change` | names which session a record describes; says nothing about a setting |
| 12 | `cli/templates/state-dir/test_fix_plans/README.md` | template | entry 1 | `change` | Task 11 |
| 13 | `cli/templates/state-dir/ui_test_plans/README.md` | template | entry 1 | `change` | Task 11 |
| 14 | `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md` | template | entry 1 | `change` | Task 11 |
| 15 | `devscene-flow-host/README.md` ("wrote with the pilot off"; "the pilot passes it for every node") | — | entry 1 | `change` | Task 13 |
| 16 | `devscene.config.json` → `execution` | — | entry 1 | `change` | Task 21 |
| 17 | `docs/cli.md` (the `flow-host` severity) | — | entry 1 | `change` | Task 16 |
| 18 | `docs/config.md` (§2, the key's row, `endOfRunChecks`) | — | entry 1 | `change` | Task 15 |
| 19 | `docs/converging-plan-reviews.md` ("Changed 2026-12-20") | — | entry 1 | `no-change` | a dated record of an earlier decision |
| 20 | `docs/flow-graph-walker.md` | — | entry 1 | `change` | Task 18; its dated decision entries keep their text |
| 21 | `docs/instruction-files.md` | — | entry 1 | `change` | Task 19 |
| 22 | `docs/orchestrator-cost-measurement.md` | — | entry 1 | `no-change` | a record of measurements dated 2026-10-16 and what they led to |
| 23 | `docs/remote-execution.md` (§3 and the not-measured table) | — | entry 1 | `change` | Task 17 |
| 24 | `docs/structured-agent-returns.md` ("the first real script-driven node") | — | entry 1 | `no-change` | reports one recorded session; calls nothing opt-in |
| 25 | `docs/watcher.md` | — | entry 1 | `change` | Task 14 |
| 26 | `plugin/docs/AUTONOMOUS_FLOW.md` ("on the opt-in script-driven path") | — | entry 1 | `change` | Task 12 |
| 27 | `plugin/instructions/clarification_digest_instructions.md` → `## The script-driven path — what the run driver writes` | — | entry 1 | `no-change` | states what the driver writes and what a session does when it finds the entry open; both stay true |
| 28 | `plugin/instructions/improvement_observations_instructions.md` → `## The script-driven path — what the run driver writes` | — | entry 1 | `no-change` | as row 27 |
| 29 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **The reviewers' reports.** | — | entry 1 | `no-change` | tells a session to record only the returns it received; stays true |
| 30 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → **Session-run planning only.** | — | entry 1 | `no-change` | binds a session that runs planning, which a driver that is not ready still produces |
| 31 | `schemas/devscene.config.schema.json` → `execution` | — | entry 1 | `change` | Task 1 |
| 32 | `harness-runs/clarification_digests/README.md` | rendered copy of row 5 | entry 2 | `no-change` | re-rendered from the template after the merge |
| 33 | `harness-runs/flow_progress/README.md` | rendered copy of row 7 | entry 2 | `no-change` | re-rendered from the template after the merge |
| 34 | `harness-runs/improvement_observations/README.md` | rendered copy of row 8 | entry 2 | `no-change` | re-rendered from the template after the merge |
| 35 | `harness-runs/improvement_suggestions.md` | rendered copy of row 9 | entry 2 | `no-change` | re-rendered from the template after the merge |
| 36 | `harness-runs/plan_revisions/README.md` | rendered copy of row 10 | entry 2 | `no-change` | re-rendered from the template after the merge |
| 37 | `harness-runs/test_fix_plans/README.md` | rendered copy of row 12 | entry 2 | `no-change` | re-rendered from the template after the merge |
| 38 | `harness-runs/user_review_fix_plan_point_reviews/README.md` | rendered copy of row 14 | entry 2 | `no-change` | re-rendered from the template after the merge |
| 39 | `harness-runs/lessons.md` → `## Unattended control loops`, the rule on an opt-in switch every mode reads | — | entry 3 | `no-change` | a general rule for a future switch; the ledger is never rewritten |
