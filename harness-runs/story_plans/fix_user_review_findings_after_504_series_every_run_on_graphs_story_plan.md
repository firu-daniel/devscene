# Story: Fix the user's findings after every run phase moved onto graphs

## Context

This branch fixes seven problems the user found in real runs after the series that moved every run phase onto graphs was merged. Four are wrong lines in the run summary, one is a summary written before the run's own last push, one is a park that does not say what the user must do, and one is a session that stops on its own over a warning an implementer had no reason to give.

The summary's facts come from what is committed: unit commits and their body records, the merged lists of the interactive-test rounds, the improvement observations, and the remote-tracking ref. No fix here adds a record only the summary reads. A fact that cannot be read still blanks only its own place in the section.

Text one side writes and another reads has one owner, and a test holds each copy to it. That covers the park-point blocker, the heading of the workflow-change section, the opening of a park point's manual step, and the blocked-test wording.

**Ship-order exception.** The configured order puts `cli` and `plugin` before the Python layers. Here Task 1 (`plugin`) opens the branch, because the summary's reader matches a form it defines. The other `plugin` tasks and the `cli` corpus test follow the Python tasks: Task 8's text relies on the question Task 2 writes, and Task 9 reads the files Tasks 1 and 8 change. The catch-all task is last.

**Top risks:** a manual step dropped from the summary while it is still owed is worse than one listed too long, so Task 5 drops a step only on a ticked, undisposed park point whose files are all on the remote. The push Task 3 adds before the summary could stop or fail a step that is best-effort today, so its failure changes no outcome. Task 6 replaces a count of ticks by a count of commits, which its cases hold for a finding closed without a fix, one the user changed by hand, and one number used in two test rounds.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom, and the commit step flips each one to `[x]` as that task's commit lands. **Only the committing role flips a marker**: the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_user_review_findings_after_504_series_every_run_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Give a workflow park point's manual step a fixed opening _(layer: plugin)_ _(points: 8)_
2. [x] **Task 2** — State the workflow change and the push in the park's question _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Push the run's waiting commits before the summary is written _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Give the blocked-test wording one owner in the records _(layer: devscene-flow-host)_ _(points: 10)_
5. [x] **Task 5** — Leave an applied and pushed workflow change out of the owed steps _(layer: devscene-run-report)_ _(points: 15)_
6. [x] **Task 6** — Count only fixed test findings and name the unfixed ones _(layer: devscene-run-report)_ _(points: 20)_
7. [ ] **Task 7** — Give a blocked interactive test's recorded cause _(layer: devscene-run-report)_ _(points: 20)_
8. [ ] **Task 8** — Tell the user to push a workflow change before answering _(layer: plugin)_ _(points: 10)_
9. [ ] **Task 9** — Hold the new park-point literals with the corpus test _(layer: cli)_ _(points: 8)_
10. [ ] **Task 10** — Stop warnings about the user's files and hand every return back _(layer: plugin)_ _(points: 10)_
11. [ ] **Task 11** — Register the guard's new files and record the decisions _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Each of the seven has a test that fails without its fix, except where only an agent's instructions change."* The sites are the durable text that states one of the seven behaviours to an agent or a maintainer.

**Derivation entry 1 — the workflow park point (command).** `git grep -lE "workflow park point|Workflow change \(applied by hand\)" -- plugin docs devscene-flow-host/README.md devscene-run-report/README.md README.md ARCHITECTURE.md`

**Derivation entry 2 — what a unit's commit takes, and the fixed count (command).** `git grep -nE "stages every changed path|findings fixed across the rounds" -- plugin docs README.md ARCHITECTURE.md`

**Derivation entry 3 — who shows a question or writes its answer (command).** `git grep -lE "answer_<n>\.md|action: ask" -- plugin/commands plugin/instructions`

**Derivation entry 4 — the summary's own documentation (procedure).** **Artifact:** `devscene-flow-host/README.md`, `devscene-run-report/README.md`, `docs/flow-graph-walker.md` and `docs/watcher.md`. **Traversal:** in each, every heading in file order, then the paragraphs and bullets under it that name the run summary, a held push or a blocked test. **Decision rule:** a passage is a candidate when it says when the summary is written against the run's pushes, what its manual-setup, dispositioned-unit, blocked-test or unpushed lines hold, or which module owns the blocked-test wording.

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/task-plan-writer.md` → `## Process` step 5, **The human step.** | — | entry 1 | `change` | Task 1 |
| 2 | `plugin/agents/task-plan-reviewer.md` → **No task commits a workflow edit.** | — | entry 1 | `change` | Task 1 |
| 3 | `plugin/agents/layer-implementer.md` → **How you edit, in every mode.** | — | entry 1 reaches the file | `change` | Task 10; its park-point paragraph stays as it is, since Task 2 reads the blocker it defines |
| 4 | `plugin/agents/conventions-writer.md` → **The workflow-edit rule, in the document that owns `.github/workflows/`.** | — | entry 1 | `no-change` | it says the run parks with a question carrying the exact change, which Task 2 makes true |
| 5 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## The session's part`, the park-point bullet | task flow | entries 1 and 3 | `change` | Task 8 |
| 6 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part`, the park-point bullet | user-review flow | entry 1 | `change` | Task 8 |
| 7 | `plugin/docs/AUTONOMOUS_FLOW.md` → the four parks outside the ask-vs-assume policy | — | entry 1 | `no-change` | it names the park and cites `## The session's part`, which keeps its bullet |
| 8 | `docs/remote-execution.md` → `## 11. Security`, workflow edits | — | entry 1 | `change` | Task 11 — the question's writer is the flow host |
| 9 | `docs/flow-graph-walker.md` → **A park point whose change is on `HEAD` closes on `park_point_landed`** | — | entry 1 | `change` | Task 11 — a new bullet after it; the existing one stays true |
| 10 | `plugin/instructions/unit_loop_core.md` → `#### Row A`, **Commit staging.** | row `A` | entry 2 | `change` | Task 10 |
| 11 | `plugin/instructions/unit_loop_core.md` → `#### Row UR-A — user-review fix items`, **Commit staging.** | row `UR-A` | entry 2 | `change` | Task 10 |
| 12 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### D.2 Done summary`, the QA bullet | task flow | entry 2 | `change` | Task 10 |
| 13 | `plugin/instructions/user_review_fixes_instructions_core.md` → the **QA (Phase QA)** bullet | user-review flow | entry 2 | `change` | Task 10 |
| 14 | `plugin/commands/branch-answer.md` → `## Steps` | — | entry 3 | `change` | Task 8 |
| 15 | `plugin/commands/branch-status.md` | — | entry 3 | `no-change` | it reports state and takes no answer |
| 16 | `plugin/instructions/terminal_walk.md` → `## The actions`, `## The bounds` | — | entry 3 | `change` | Task 10 |
| 17 | `plugin/instructions/prompt_injection_screen.md` | — | entry 3 | `no-change` | its park is the screen's own, never a park point |
| 18 | `plugin/instructions/untrusted_input.md` | — | entry 3 | `no-change` | it classes an answer as task data, which stays true |
| 19 | `devscene-flow-host/README.md` → the paragraph on `unpushed_workflow_paths` and `held_push_paths` | — | entry 4 | `change` | Task 3 |
| 20 | `devscene-flow-host/README.md` → the passages on `host/test_observations.py` | — | entry 4 | `change` | Task 4 |
| 21 | `devscene-run-report/README.md` → `## The command line` | — | entry 4 | `no-change` | it states the verbs, exits and output form, none of which changes |
| 22 | `docs/flow-graph-walker.md` → `### A user-review round's section of the run summary` | — | entry 4 | `change` | Task 11 |
| 23 | `docs/watcher.md` → `## 4. Pausing, parking and the usage gate`, **A change to a workflow file parks a local run.** | — | entry 4 | `change` | Task 11 — a planned change parks earlier, with its own question |
