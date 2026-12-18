# Story: Bring the planning instruction files to the minimal-prose bar

## Context

This branch revises nine files under `plugin/instructions/` against `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: a file keeps what its reader must do, the facts it needs to do that, and every edge case, each stated as a direct instruction. All nine change. The plan cuts four kinds of text: the argument for a rule, notes addressed to a maintainer of the files, descriptions of what the run driver or another component does, and a rule restated from the file that owns it.

Many of the cut sentences are shared blocks that other instruction and command files carry as their own copy. Every copy changes in the same task, so files outside the nine are edited for those blocks alone.

Constraints that bind every task: behaviour does not change; every heading stays byte-identical; every literal another file quotes stays byte-identical. A copy elsewhere, or a test that pins a phrase, is never a reason to keep it. Two tests pin prose this branch cuts. Each is loosened first, to a form that passes on the old text and on the new. Every task file that keeps a shared block names the reader who needs each kept sentence.

**Ship order.** The test changes in the `cli` and `devscene-flow-host` layers land before the `plugin` tasks, so the suite passes after every commit. Placing `devscene-flow-host` ahead of `plugin` is the one exception to the configured layer order.

The run driver's behaviour, cut from the two cores, is already recorded per phase in `docs/flow-graph-walker.md`; the last task confirms that and records anything missing.

**Top risks:** a cut that drops a literal another file or a parser reads, which the per-cut search in every plugin task guards. A shared block left different in one copy, which Tasks 3 to 17 guard by naming each copy as a target and ending on a search that must find no old wording. A behaviour lost with a long paragraph in the orchestration core, which Tasks 13 to 15 guard by listing the facts that must survive each cut.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_planning_instructions_minimal_prose/task_<K>_plan.md`.

1. [x] **Task 1** — Loosen the Phase G no-read pin to the sentence that stays _(layer: cli)_ _(points: 5)_
2. [x] **Task 2** — Read the planning cap from the halt message alone _(layer: devscene-flow-host)_ _(points: 10)_
3. [x] **Task 3** — Cut the shared token-row and roster sentences in every copy _(layer: plugin)_ _(points: 15)_
4. [x] **Task 4** — Shorten the `## Resolved values` lead-in in every copy _(layer: plugin)_ _(points: 15)_
5. [x] **Task 5** — Cut the blocks the orchestration cores share _(layer: plugin)_ _(points: 20)_
6. [x] **Task 6** — Cut the binding-table blocks the forks share _(layer: plugin)_ _(points: 15)_
7. [x] **Task 7** — Cut the override blocks the autonomous forks share _(layer: plugin)_ _(points: 20)_
8. [x] **Task 8** — Bring the supervised loop, its entry file and `plan_review_rounds.md` to the bar _(layer: plugin)_ _(points: 15)_
9. [x] **Task 9** — Bring `task_plan_writing_instructions_core.md` to the bar _(layer: plugin)_ _(points: 20)_
10. [x] **Task 10** — Bring the two semi-autonomous forks to the bar _(layer: plugin)_ _(points: 15)_
11. [x] **Task 11** — Bring the autonomous planning fork's bindings and Overrides 2 and 5 to the bar _(layer: plugin)_ _(points: 20)_
12. [x] **Task 12** — Bring the autonomous planning fork's commit overrides, channel and closing sections to the bar _(layer: plugin)_ _(points: 20)_
13. [ ] **Task 13** — Bring the orchestration core's setup and review phases to the bar _(layer: plugin)_ _(points: 20)_
14. [ ] **Task 14** — Bring the orchestration core's Phase E to the bar _(layer: plugin)_ _(points: 20)_
15. [ ] **Task 15** — Bring the orchestration core's Phases G and D and closing lists to the bar _(layer: plugin)_ _(points: 20)_
16. [ ] **Task 16** — Bring the autonomous orchestration fork's bindings and Overrides A to H to the bar _(layer: plugin)_ _(points: 20)_
17. [ ] **Task 17** — Bring the autonomous orchestration fork's Overrides I to L and commit-point list to the bar _(layer: plugin)_ _(points: 20)_
18. [ ] **Task 18** — Record the cap change and any missing driver fact in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Revise the planning instruction files under `plugin/instructions/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files"*, bounded by its `## Decided` list of nine files and by *"when it does, it makes the same change in every file that carries a copy, wherever that file is"*.

**Derivation entry — the listed files (command).** Re-run verbatim from the checkout root: `git ls-files plugin/instructions/plan_orchestration_instructions.md plugin/instructions/plan_orchestration_instructions_core.md plugin/instructions/plan_orchestration_instructions_autonomous.md plugin/instructions/plan_orchestration_instructions_semi_autonomous.md plugin/instructions/task_plan_writing_instructions_core.md plugin/instructions/task_plan_writing_instructions_autonomous.md plugin/instructions/task_plan_writing_instructions_semi_autonomous.md plugin/instructions/task_plan_implementation_instructions.md plugin/instructions/plan_review_rounds.md`

**Derivation entry — copies of the shared sentences this branch changes (command).** Re-run verbatim from the checkout root, against the branch's base commit: `git grep -l -F -e 'separate calls do not share shell state' -e 'they resolve from three different places' -e 'are neither Mode-contract **bindings**' -e 'owned by whoever created it' -e 'survives harness auto-compaction' -e 'boundary is restated here' -e 'this list does not restate them' -e 'column is load-bearing' -e 'both read orders converge' -e 'deliberately a different name' -e 'not necessarily the configured string' -e 'rather than generated wrappers' -e 'rather than a generated wrapper' -e 'not an entry beside the array' -e 'collectively keep the clean-tree' -e 'never end the turn intending to continue' -e 'the one later step that reads it' -e 'Context discipline is critical' -e 'writes no sandbox block' -e 'which is evaluated before any' -e 'Resolution form is a per-site fact' -e 'updates every roster member' -e 'This is a hand-off line, never a gate' -e 'no shipped script ever fast-forwards the local' -e 'arms are **not** interchangeable' -e 'The two skips have different provenances' -e 'because a STOP file is a user-initiated stop' -e "Do NOT execute this file without a fork's binding table" -e 'Nothing of the loop is restated here' -e 'The table is generic because' -e "It is the command the core's STOP messages name" -e 'Why a commit is needed here' -e 'Interaction with the hard boundary' -e 'deliberately leaves commits unpushed' -e 'produces the same round' -e 'so producing it opens no' -e 'so omissions are visible' -e 'that file is its only owner' -e 'both are valid for this one engine' -e 'This fork differs from the core only' -e 'commits unconverged rounds' -e 'is precisely the resume signal' -e 'othing is silently decided' -e 'Bound for completeness' -e 'The effective set is these together' -e 'already per-run-copy' -e 'Push after the commit' -e 'The ordering is named here because' -e 'is not allow-listed in the generated profile' -e 'omit-when-zero rule are' -e 'hard ceiling on Agent dispatches' -e 'an absent bullet and an unreachable figure' -e 'never a re-read of the live' -e 'one above the port a dev server takes by default' -e 'If the probe itself is refused' -e 'raw package-manager invocation' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md devscene-flow-host devscene-run-report`

**Derivation entry — text that pins or describes a cut (procedure).** **Artifact:** the two suites and the one document that state the planning cap's phrases. **Traversal:** the output of `git grep -n -E -e "three cap|two descriptions|cap phrases|step-4|_STEP4_PHRASE|caps at" -- devscene-flow-host docs/development.md docs/flow-graph-walker.md`, file by file. **Decision rule:** a file is a site when a printed line names a phrase of `task_plan_writing_instructions_core.md` → `## Setup (once per session)` step 4.

**Derivation entry — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger. **Traversal:** its topic headings in file order, then the rules under each. **Decision rule:** a rule is reached when it names a file either command entry prints. No rule is reached, so no row comes from this entry.

**Closure invariant:** every path a derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/plan_orchestration_instructions.md` | — | both command entries | `change` | Tasks 3, 4, 8 |
| 2 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | both command entries | `change` | Tasks 4, 5, 9, 13, 14, 15 |
| 3 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | both command entries | `change` | Tasks 3, 4, 5, 6, 7, 11, 16, 17 |
| 4 | `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` | — | both command entries | `change` | Tasks 3, 4, 5, 6, 10 |
| 5 | `plugin/instructions/task_plan_writing_instructions_core.md` | — | both command entries | `change` | Tasks 3, 4, 5, 9, 10 |
| 6 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | both command entries | `change` | Tasks 3, 4, 6, 7, 11, 12 |
| 7 | `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md` | — | both command entries | `change` | Tasks 4, 6, 9, 10 |
| 8 | `plugin/instructions/task_plan_implementation_instructions.md` | — | both command entries | `change` | Tasks 3, 4, 8 |
| 9 | `plugin/instructions/plan_review_rounds.md` | — | both command entries | `change` | Tasks 3, 8 |
| 10 | `plugin/instructions/mode_contract.md` | — | shared-sentence entry | `change` | Tasks 3, 7, 10, 12, 14, 15 — the shared sentences, and the statements about text this branch cuts |
| 11 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | shared-sentence entry | `change` | Tasks 3, 4, 5, 9, 13, 14, 15 — shared blocks only |
| 12 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 4, 5, 6, 7, 11, 12, 14, 16, 17 — shared blocks only |
| 13 | `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 4, 6, 10, 14 — shared blocks, and what it says of Phase E.1's credentials text |
| 14 | `plugin/instructions/user_review_fixes_instructions.md` | — | shared-sentence entry | `change` | Tasks 3, 4 — shared blocks only |
| 15 | `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` | — | shared-sentence entry | `change` | Tasks 4, 5, 9 — shared blocks only |
| 16 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 4, 5, 6, 7, 11, 12 — shared blocks only |
| 17 | `plugin/instructions/user_review_fix_plan_writing_instructions.md` | — | shared-sentence entry | `change` | Tasks 3, 4, 5, 6, 9, 10 — shared blocks only; its `<app_root>` row's `Bound for completeness` is a sentence of its own and stays |
| 18 | `plugin/instructions/unit_loop_core.md` | — | shared-sentence entry | `change` | Tasks 3, 8 — shared sentences only |
| 19 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | shared-sentence entry | `change` | Tasks 3, 16 — shared sentences only; it owns the `rm` reason, which stays |
| 20 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 4, 5, 7, 16 — shared blocks only |
| 21 | `plugin/instructions/docs_phase_instructions.md` | — | shared-sentence entry | `change` | Task 4 — lead-in only |
| 22 | `plugin/instructions/qa_test_instructions.md` | — | shared-sentence entry | `change` | Tasks 3, 4, 5, 14 — shared blocks only |
| 23 | `plugin/instructions/code_review_instructions.md` | — | shared-sentence entry | `change` | Tasks 3, 4 — shared blocks only |
| 24 | `plugin/instructions/code_review_fixes_instructions.md` | — | shared-sentence entry | `change` | Tasks 3, 4 — shared blocks only |
| 25 | `plugin/instructions/clarification_digest_instructions.md` | — | shared-sentence entry | `change` | Tasks 3, 4 — shared blocks only |
| 26 | `plugin/instructions/dispatch_discipline_instructions.md` | — | shared-sentence entry | `change` | Tasks 3, 4 — shared blocks only |
| 27 | `plugin/instructions/improvement_observations_instructions.md` | — | shared-sentence entry | `change` | Tasks 3, 4 — shared blocks only |
| 28 | `plugin/instructions/finding_grades.md` | — | shared-sentence entry | `change` | Task 3 — roster sentence only |
| 29 | `plugin/instructions/main_repo_resolution.md` | — | shared-sentence entry | `change` | Task 3 — roster sentence only |
| 30 | `plugin/instructions/probe_route.md` | — | shared-sentence entry | `change` | Tasks 3, 8 — roster sentences only |
| 31 | `plugin/instructions/prompt_injection_screen.md` | — | shared-sentence entry | `change` | Task 3 — roster sentence only |
| 32 | `plugin/instructions/review_files.md` | — | shared-sentence entry | `change` | Tasks 3, 8 — roster sentences only |
| 33 | `plugin/instructions/untrusted_input.md` | — | shared-sentence entry | `change` | Task 3 — roster sentence only |
| 34 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | shared-sentence entry | `change` | Tasks 4, 6, 16 — the lead-in, the read-order sentence and the `<protected_branches>` row |
| 35 | `plugin/commands/branch-implement-plan.md` | — | shared-sentence entry | `change` | Tasks 3, 5 — the `<repo_root>` and refused-call sentences |
| 36 | `plugin/commands/branch-implement-plan-semi-autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 5 — the `<repo_root>` and refused-call sentences |
| 37 | `plugin/commands/branch-implement-review.md` | — | shared-sentence entry | `change` | Tasks 3, 5 — the `<repo_root>` and refused-call sentences |
| 38 | `plugin/commands/branch-implement-user-review.md` | — | shared-sentence entry | `change` | Tasks 3, 5 — the `<repo_root>` and refused-call sentences |
| 39 | `plugin/commands/branch-implement-user-review-semi-autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 5 — the `<repo_root>` and refused-call sentences |
| 40 | `plugin/commands/branch-qa-test.md` | — | shared-sentence entry | `change` | Tasks 3, 5 — the `<repo_root>` and refused-call sentences |
| 41 | `plugin/commands/branch-start-user-review-fix-plan.md` | — | shared-sentence entry | `change` | Tasks 3, 5 — the `<repo_root>` and refused-call sentences |
| 42 | `plugin/commands/branch-start-plan.md` | — | shared-sentence entry | `change` | Task 3 — `<layer_names>` sentence only |
| 43 | `plugin/commands/branch-start-docs-autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 7, 16 — shared sentences only |
| 44 | `plugin/commands/branch-start-plan-autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 5, 7, 16 — shared sentences only, the refused-call one included |
| 45 | `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | shared-sentence entry | `change` | Tasks 3, 5, 7, 16 — shared sentences only, the refused-call one included |
| 46 | `cli/test/run-gates-park-answer.test.mjs` | — | shared-sentence entry | `change` | Task 1 |
| 47 | `cli/test/profile.test.mjs` | — | shared-sentence entry | `no-change` | its header describes the profile's `deny` list in a sentence of its own; it is not a copy of the push-guard sentence |
| 48 | `devscene-flow-host/tests/core_agreement.py` | — | pins procedure | `change` | Task 2 |
| 49 | `devscene-flow-host/tests/test_core_agreement.py` | — | pins procedure | `change` | Task 2 |
| 50 | `docs/flow-graph-walker.md` | — | pins procedure | `change` | Task 18 |
| 51 | `docs/work-report-research/task-plan-reviewer.md` | — | shared-sentence entry | `no-change` | a dated research record that quotes the corpus as it stood |
| 52 | `docs/work-report-research/reviews/task-plan-writer.md` | — | shared-sentence entry | `no-change` | a dated research record that quotes the corpus as it stood |
