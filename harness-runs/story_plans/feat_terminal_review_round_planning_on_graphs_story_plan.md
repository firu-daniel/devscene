# Story: A user-review round typed in a terminal walks the headless round's graphs up to its committed fix plan

## Context

A round started with `/devscene:branch-start-user-review-fix-autonomous` follows long instruction documents today: its session writes the round's ledger, screens the input files, builds every prompt and makes the commits. A headless round does the same from two graphs and the flow host's code. This story moves the typed round's start and fix planning onto those graphs. Its session starts the agents it is told to start, hands back what they return, and talks to the user. Once the fix plan is committed, the same session goes on with the fixes from its instructions, as today.

**How it works.** The mechanism is the one that already drives a task run and a docs catalog run. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs agents or an answer, or until the fix plan is committed, prints one action and exits.

**What is new.**

- The round's writer starts from the last commit, so the run puts files back that the user may have edited, the lessons ledger among them. A typed round asks first.
- The round's observations are written by its session at the end, long after the flow host handed over. What the flow host noticed waits outside the checkout, and one call puts it into the file at that step.

**What binds every task.**

- A headless run, a docs catalog run, a typed task run, and the supervised and semi-autonomous flows behave as before.
- No graph file changes, because that would change the digest every running round has recorded.
- Prompts, files, ticks and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed round.
- There is no fallback to the old way and no setting for it.
- Conventions documents are not edited.

**Ship order.** The flow host and the run report package ship before `cli`, although `cli` is the first configured layer, because the shipped script describes a command that must exist. The flow host's README follows `cli`, whose header it cites. The checks over the plugin's text are loosened before the plugin tasks cut that text. The catch-all layer is last.

**Top risks:** A restore or a commit could take the user's edit, or a restore could erase what the writer just wrote, which Tasks 2, 5 and 6 prevent and Task 14 proves. A new round could go on from an older round's saved walk, or a cut round be repeated, which Task 7 prevents and Tasks 12 and 13 prove. The two routes could come apart, or observations be lost or doubled, which Tasks 11 and 15 compare.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_planning_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Take the judgement of the user's files out of the task planning module _(layer: devscene-flow-host)_ _(points: 15)_
2. [x] **Task 2** — Tell the user's edits of a round's planning files from the run's _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Keep the commits after a stopped fix planning off the user's edits _(layer: devscene-flow-host)_ _(points: 8)_
4. [x] **Task 4** — Let no agent of a round work from a file that was not screened _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Let the fix plan's writer and gates be handed out and taken back _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Run the fix-planning row in a typed round _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Drive a round's start and fix planning from a terminal _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Hand the observations of a round's planning over once _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Open `run` and `returned` to a user-review round _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Give the session one call for the observations of the planning _(layer: devscene-flow-host)_ _(points: 10)_
11. [x] **Task 11** — Hold a typed round's planning equal to a headless one _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Prove that a new round starts, and a planned one goes straight on _(layer: devscene-flow-host)_ _(points: 15)_
13. [x] **Task 13** — Prove interruptions, stops and changes of route _(layer: devscene-flow-host)_ _(points: 20)_
14. [x] **Task 14** — Prove the user's changes survive a round's planning _(layer: devscene-flow-host)_ _(points: 20)_
15. [x] **Task 15** — Prove the planning's observations reach the round once _(layer: devscene-flow-host)_ _(points: 15)_
16. [x] **Task 16** — Free the flow host from the screen steps the session loses _(layer: devscene-flow-host)_ _(points: 8)_
17. [x] **Task 17** — Take the round's summary heading from the flow host's records _(layer: devscene-run-report)_ _(points: 5)_
18. [x] **Task 18** — Name the round and the new verb in the shipped walker script _(layer: cli)_ _(points: 15)_
19. [x] **Task 19** — Let the plugin corpus checks admit the cut round instructions _(layer: cli)_ _(points: 15)_
20. [x] **Task 20** — Bring the other shipped texts in line _(layer: cli)_ _(points: 10)_
21. [x] **Task 21** — Document the typed round in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
22. [x] **Task 22** — Take a round's start and planning out of the ledger and pause module _(layer: plugin)_ _(points: 15)_
23. [x] **Task 23** — Give the fixes half what it needs after the flow host's planning _(layer: plugin)_ _(points: 20)_
24. [x] **Task 24** — Take the autonomous planning out of the fix-plan core and the shared lists _(layer: plugin)_ _(points: 15)_
25. [x] **Task 25** — Cut the round's command and fix-plan file to the session's part _(layer: plugin)_ _(points: 20)_
26. [x] **Task 26** — Cut the screen's document to the prompt and the two rules that stay _(layer: plugin)_ _(points: 8)_
27. [ ] **Task 27** — Say in the plugin's flow documents how a typed round runs _(layer: plugin)_ _(points: 10)_
28. [ ] **Task 28** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
29. [ ] **Task 29** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 15)_
30. [ ] **Task 30** — Document how a user-review round typed in a terminal runs _(layer: general)_ _(points: 20)_
31. [ ] **Task 31** — Record the decisions and update the watcher reference _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The fixes and everything after them still find everything they do themselves, and so do the supervised and semi-autonomous user-review flows."* and *"The documentation says how a user-review round typed in a terminal runs, and which part of it still follows the session's instructions."*

**Derivation entry A — files naming the round's command, its fix-plan instructions or its two graphs (command).** Re-run verbatim:

```
git grep -lE "user_review_fix_plan_writing_instructions|branch-start-user-review-fix-autonomous|user_review_(setup|fix_planning)" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that speak of a flow typed in a terminal (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|action: done|--engine <docs|session_observations" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — files naming the screen's document, the observations module or the fix plan's writer, and three state-directory READMEs (command).** Re-run verbatim:

```
git grep -lE "prompt_injection_screen|improvement_observations_instructions|user-review-fix-plan-writer|^# (scratch|autonomous_logs|clarifications)/" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry D — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed user-review round a step of its start or fix planning.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry D reaches none. The research folders under `docs/` are left out because they record what was true when they were written. Rows 3 and 23 also name files no entry reaches: the screen's document and the observations module, which entry C's pattern names, and the two copies of the revisions README.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A, C | `change` | Task 25 |
| 2 | `plugin/instructions/terminal_walk.md` | — | B | `change` | Task 25 |
| 3 | `plugin/instructions/prompt_injection_screen.md`; `plugin/instructions/improvement_observations_instructions.md` | — | named by C's pattern | `change` | Task 26; Task 23 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | A, B, C | `change` | Task 22 |
| 5 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | A, C | `change` | Task 23 |
| 6 | `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B, C | `change` | Task 24 |
| 7 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B, C | `change` | Task 27 |
| 8 | `plugin/instructions/user_review_fix_plan_writing_instructions.md`, `plugin/commands/branch-start-user-review-fix-plan.md` | — | A, C | `no-change` | the supervised flow, whose steps and headings in the core stay |
| 9 | `plugin/agents/architecture-reviewer.md`, `plugin/agents/business-parity-reviewer.md`, `plugin/agents/user-review-fix-plan-writer.md` | — | A, C | `no-change` | name the core's steps and dispatch blocks, which stay |
| 10 | `plugin/agents/README.txt`, `plugin/schemas/user-review-fix-plan-writer.return.json`, `plugin/samples/sample_user_review.md`, `plugin/samples/sample_user_review_fix_plan.md` | — | C | `no-change` | the writer's roster, schema and format |
| 11 | `plugin/instructions/untrusted_input.md` | — | C | `no-change` | says where an agent's report goes; the flow host asks the writer's questions through the same field |
| 12 | `plugin/instructions/clarification_digest_instructions.md` | — | C | `no-change` | the round's digest stays the session's |
| 13 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | B | `no-change` | the docs catalog flow |
| 14 | `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/README.md` | template | A, B | `change` | Task 18 |
| 15 | `cli/templates/scripts/prompt-injection-screen.sh` (header) | template | A, B, C | `change` | Task 20 |
| 16 | `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md` | template | B, C | `change` | Task 20 |
| 17 | `cli/templates/scripts/flows/user_review_setup.graph.json`, `cli/templates/scripts/flows/user_review_fix_planning.graph.json` | template | A, C | `no-change` | any change would change the digest of every running round; the stale sentence on their only reader is recorded by Task 31 |
| 18 | `cli/templates/scripts/flows/docs_catalog_setup.graph.json`, `docs_catalog_documents.graph.json`, `task_setup.graph.json`, `task_plan_writing.graph.json` in the same folder | template | B, C | `no-change` | other flows; the heading they take the prompt from stays |
| 19 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/remote-run.sh`, `cli/templates/scripts/run-summary.sh` | template | A, B, C | `no-change` | headless runs, or the summary the round's session still writes |
| 20 | `cli/templates/claude/settings.autonomous.json` | — | B | `no-change` | the unattended profile |
| 21 | `cli/templates/state-dir/clarification_digests/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md`, `docs_catalog/README.md`, `scratch/README.md`, `autonomous_logs/README.md`, `clarifications/README.md`, `improvement_suggestions.md` | template | B, C | `no-change` | parts of a round its session still does, or files this story writes no differently |
| 22 | `cli/README.md` | — | A | `no-change` | names the graphs as shipped files only |
| 23 | `cli/templates/state-dir/plan_revisions/README.md` and `harness-runs/plan_revisions/README.md` | both | the answers file's writer | `change` | Task 20 and Task 28 |
| 24 | `scripts/flow-walker.sh`, `scripts/prompt-injection-screen.sh`, `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md` | self-adopted | A, B, C | `change` | Task 28 |
| 25 | `scripts/autonomous-watcher.sh`, `scripts/remote-run.sh`, `scripts/run-summary.sh`, and the six graphs of rows 17 and 18 under `scripts/flows/` | self-adopted | A, B, C | `no-change` | as rows 17 to 19 |
| 26 | `harness-runs/clarification_digests/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/test_fix_plans/README.md`, `harness-runs/scratch/README.md`, `harness-runs/autonomous_logs/README.md`, `harness-runs/clarifications/README.md` | self-adopted | B, C | `no-change` | as row 21 |
| 27 | `scripts/check-command-spelling.sh` | — | A | `no-change` | an exemption for a dated record |
| 28 | `devscene-flow-host/README.md` | — | A, B, C | `change` | Task 21 |
| 29 | `docs/instruction-files.md` | — | A, B, C | `change` | Task 29 |
| 30 | `docs/cli.md` | — | B, C | `change` | Task 30 |
| 31 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text), `docs/watcher.md`, `docs/converging-plan-reviews.md` | — | A, B, C | `change` | Task 31 |
| 32 | `docs/config.md` | — | B | `no-change` | already says that a typed user-review round gets no end-of-run checks |
| 33 | `docs/development.md`, `docs/remote-execution.md`, `docs/github-run-control.md` | — | A, B, C | `no-change` | speak of gates, jobs or the GitHub route |
| 34 | `docs/outer-loop-verification.md`, `docs/sandbox-verification.md`, `docs/retrieval-eval-results.md` | — | A, B, C | `no-change` | dated records |
| 35 | `schemas/README.md`, `schemas/devscene.config.schema.json` | — | A, B | `no-change` | name the graphs as validated files, or what a key means |
| 36 | `README.md`, `ARCHITECTURE.md` | — | B, C | `no-change` | speak of what the screen catches and what a person types |
| 37 | `.claude/context/conventions.md`, `.claude/context/plugin.md`, `.claude/context/devscene-flow-host.md` | — | B, C | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
