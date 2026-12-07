# Story: Keep the story index's `## Context` to story-level background

## Context

This branch narrows what a story index's `## Context` may hold, so that task-level spec lives only in the per-task files. Context keeps what the story delivers, the constraints that bind every task, any exception to the layer ship order, a `Top risks:` paragraph and the `Manual setup required:` list, under a word cap. The writer's contract states the rule and the cap once, the reviewer grades against that statement as a Must Fix, the sample index and its per-task files are brought into line, and the autonomous planning fork stops sending a single task's assumption to Context. The `## Scope register` contract is untouched (task prompt, first line).

The decisions on the prompt's leads, and why. A per-task file becomes self-contained on its own: the implementer already reads Context only when its detail file refers to it (`plugin/agents/layer-implementer.md` → `### Semi-autonomous and autonomous modes`), so spec held only in Context reaches no implementer, and a copy of task-file spec in Context is the duplication to remove. Two repetitions stay on purpose: the producer and consumer task files both state a cross-task contract (writer step 8), and a story-wide constraint is restated in each task file it binds, because the implementer does not read Context. The cap is 500 words, a little above the sample's 401, counted by one `awk` with no pipe. It is stated once, in the writer, and the reviewer cites it rather than restating it, which keeps the lessons ledger's "one rule in two places" entry from applying. The reviewer's new grade sits under its existing `### Story-index structure` group row (Broken contract), so no trigger row is added.

Constraints on every task. Every target is prose under `plugin/`, so this is the `plugin` layer throughout and the readiness order is dependency order: the writer's wording ships first because every other task cites it. Headings, bold labels and quoted literals other files cite stay byte-identical. An agent definition grows only by the words its new behaviour needs (`.claude/context/plugin.md` → `## Writing agent prose`). No task runs a test suite: the change creates or edits no test file.

**Top risks:** the reviewer's grade and the samples must cite the writer's Context bullet by a label that Task 1 creates and the others restate byte for byte. Task 2 checks that label after Task 1 lands, and Task 1 owns its exact text. The `must-fix-triggers-corpus` guard scans the writer, which has no triggers table, so a grading phrase there fails the run; Task 1 keeps every such phrase out of the writer, and the sample's three `Top risks:` entries keep their order because other fixtures cite them by ordinal (Task 3).

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom; the commit step flips each one to `[x]` as that task's commit lands. **Only the committing role flips a marker** — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none: no implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else (sub-step bullets inside the per-task files) are informational progress markers only — never the iteration source, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_lean_story_index_context/task_<K>_plan.md`.

1. [x] **Task 1** — Narrow the story index's Context and its word cap in the plan writer _(layer: plugin)_ _(points: 15)_
2. [x] **Task 2** — Grade task-level detail and an over-cap Context as Must Fix in the plan reviewer _(layer: plugin)_ _(points: 10)_
3. [ ] **Task 3** — Trim the sample story index's Context and restate self-containment in the samples _(layer: plugin)_ _(points: 15)_
4. [ ] **Task 4** — Send a one-task assumption to its task file in the autonomous planning fork _(layer: plugin)_ _(points: 5)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The rules about Context appear in several files that quote one another, so they need to change together"* — *"Planning should find the full set with a grep for `## Context` and `Top risks`."*

**Derivation entry — corpus files (command).** Re-run verbatim from the repository root; read-only:

```
git grep -lE '## Context|Top risks|\(Context \+ |Context \+ Phase 2' -- plugin cli/templates ':(glob)docs/*.md' README.md ARCHITECTURE.md harness-runs/README.md ':(glob)harness-runs/*/README.md'
```

The two `Context \+` alternatives reach the prose shorthand "(Context + Phase 2 Readiness …)" that names the index without the heading. `harness-runs/` is searched only for its directory READMEs, which are this repository's self-adopted copies of the `cli/templates/state-dir/` READMEs; every other file there is a run artifact, not corpus.

**No standing-artifact row class is owed.** No standing matrix under `harness-runs/` covers a `plugin/` file this plan targets: `harness-runs/lessons.md` and `harness-runs/improvement_suggestions.md` are the only standing files there, and neither names the story index's Context.

**Closure invariant:** every file the derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/templates/claude/CLAUDE.md` → `## Context files (read on demand)` | — | `## Context` | `no-change` | the adopter's context-file table, not a plan index |
| 2 | `cli/templates/state-dir/architecture_branch_reviews/README.md` ("a `## Context` paragraph") | template | `## Context` | `no-change` | the architecture branch-review index's own Context, a different index family |
| 3 | `cli/templates/state-dir/architecture_reviews/README.md` ("the story index's `## Context` plus every per-task file") | template | `## Context` | `no-change` | names the plan reviewer's inputs, which stay the same; says nothing about what Context holds |
| 4 | `cli/templates/state-dir/business_parity_branch_reviews/README.md` ("a `## Context` paragraph") | — | `## Context` | `no-change` | a different index family |
| 5 | `cli/templates/state-dir/business_parity_reviews/README.md` ("The reviewer reads the story index's `## Context` plus every per-task file") | — | `## Context` | `no-change` | names the reviewer's inputs, which stay the same |
| 6 | `cli/templates/state-dir/qa_reviews/README.md` ("roll-up of every test the round ran in its `## Context`") | — | `## Context` | `no-change` | the QA-review index's Context, a different index family |
| 7 | `cli/templates/state-dir/story_plans/README.md` ("a `## Context` section and, immediately after it") | template | `## Context` | `no-change` | its structure and its reader list (branch reviewer, skeptic, UI-test writer) stay true; it names no implementer reading Context |
| 8 | `cli/templates/state-dir/ui_test_plans/README.md` ("a `## Context` paragraph") | — | `## Context` | `no-change` | the UI-test index, a different index family |
| 9 | `docs/converging-plan-reviews.md` (`## Context discipline`) | — | `## Context` | `no-change` | cites a heading of the fix-plan core, not the story index |
| 10 | `docs/development.md` ("the capture's code-review `## Context` paragraph") | — | `## Context` | `no-change` | the frozen capture's code-review index |
| 11 | `plugin/agents/architecture-reviewer.md` (`story_path` row, "Its `## Context` is shared by every detail file") | — | `## Context` | `no-change` | reads Context with the whole task set in plan-review mode; Context stays shared background |
| 12 | `plugin/agents/branch-reviewer.md` (`Story plan` row, "Read for intent") | — | `## Context` | `no-change` | reads Context for what the branch is trying to do, which background still gives |
| 13 | `plugin/agents/business-parity-reviewer.md` (`story_path` row) | — | `## Context` | `no-change` | same reading as row 11 |
| 14 | `plugin/agents/layer-implementer.md` ("the story index's `## Context` only if the detail file refers to it") | — | `## Context` | `no-change` | already the reading the new self-containment wording describes |
| 15 | `plugin/agents/skeptic-reviewer.md` (`Story plan` row, "A **claim to verify**") | — | `## Context` | `no-change` | reads Context for intent, as row 12 |
| 16 | `plugin/agents/task-plan-reviewer.md` → `### Story-index structure` | — | `## Context`, `Top risks` | `change` | Task 2 |
| 17 | `plugin/agents/task-plan-writer.md` → `## Process` step 7 (a), (b), steps 8–9, `## Revision mode` | — | `## Context`, `Top risks` | `change` | Task 1 |
| 18 | `plugin/agents/test-fix-plan-writer.md` ("`## Context` — branch, log path") | — | `## Context` | `no-change` | the test-fix index's Context, a different index family |
| 19 | `plugin/agents/ui-tests-plan-reviewer.md` ("this one file plus the index `## Context`"; story Context "shared framing") | — | `## Context` | `no-change` | the UI-test index's own self-containment rule, outside the predicate; story Context as framing stays true |
| 20 | `plugin/agents/ui-tests-plan-writer.md` (same two phrases) | — | `## Context` | `no-change` | as row 19 |
| 21 | `plugin/agents/user-review-fix-plan-writer.md` ("`## Context` paragraph — branch name") | — | `## Context` | `no-change` | the fix-plan index, a different index family |
| 22 | `plugin/commands/analyze.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 23 | `plugin/commands/branch-answer.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 24 | `plugin/commands/branch-implement-plan-semi-autonomous.md` ("the thin index: `## Context` + `## Phase 2 Readiness`") | — | `## Context` | `no-change` | names the index's sections, which stay the same |
| 25 | `plugin/commands/branch-implement-plan.md` ("the thin index: `## Context` + …") | — | `## Context` | `no-change` | as row 24 |
| 26 | `plugin/commands/branch-implement-review.md` → `## Context:` | — | `## Context` | `no-change` | the command's own section heading |
| 27 | `plugin/commands/branch-implement-user-review-semi-autonomous.md` ("fix-plan **index** (Context + …") | — | `Context \+` | `no-change` | the fix-plan index, a different family |
| 28 | `plugin/commands/branch-implement-user-review.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 29 | `plugin/commands/branch-pause.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 30 | `plugin/commands/branch-prompt.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 31 | `plugin/commands/branch-qa-test.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 32 | `plugin/commands/branch-resume.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 33 | `plugin/commands/branch-review.md` → `## Context:` | — | `## Context` | `no-change` | the command's own section heading |
| 34 | `plugin/commands/branch-start-docs-autonomous.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 35 | `plugin/commands/branch-start-plan-autonomous.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 36 | `plugin/commands/branch-start-plan-semi-autonomous.md` ("(Context + Phase 2 Readiness list)") | — | `Context \+` | `no-change` | names the index's sections, which stay the same |
| 37 | `plugin/commands/branch-start-plan.md` ("(`## Context` + `## Phase 2 Readiness — Ordered Fix List`, no `## Tasks`)") | — | `## Context` | `no-change` | names the sections and defers the shape to `sample_task_plan.md`, which Task 3 updates |
| 38 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 39 | `plugin/commands/branch-start-user-review-fix-plan.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 40 | `plugin/commands/branch-status.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 41 | `plugin/commands/branch-user-review.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 42 | `plugin/commands/read-mention.md` → `## Context` | — | `## Context` | `no-change` | the command's own section heading |
| 43 | `plugin/instructions/code_review_instructions.md` ("The story index carries the shared `## Context` + the readiness list") | — | `## Context` | `no-change` | names the index's sections for a reader, which stay the same |
| 44 | `plugin/instructions/plan_orchestration_instructions.md` ("pass the index path for shared `## Context` it may need") | — | `## Context` | `no-change` | Context as optional background, which is the new reading |
| 45 | `plugin/instructions/plan_orchestration_instructions_core.md` (`<story_path>` row and the other index rows) | — | `## Context` | `no-change` | names each index's sections, which stay the same |
| 46 | `plugin/instructions/qa_test_instructions.md` ("a `## Context` paragraph whose per-test roll-up") | — | `## Context` | `no-change` | the QA-review index, a different family |
| 47 | `plugin/instructions/task_plan_implementation_instructions.md` ("its `## Context` (shared feature context)") | — | `## Context` | `no-change` | the supervised implementer reads Context as background, which stays permitted |
| 48 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy` ("a `> Assumption:` note in the story index `## Context`") | — | `## Context` | `change` | Task 4 |
| 49 | `plugin/instructions/unit_loop_core.md` (step 1 and row `A`, "immediately after `## Context`") | — | `## Context` | `no-change` | names the index's sections and their order, which stay the same |
| 50 | `plugin/instructions/user_review_fix_plan_writing_instructions.md` (`## Context discipline`) | — | `## Context` | `no-change` | cites a heading of the fix-plan core |
| 51 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` ("a `> Assumption:` note in the fix-plan index `## Context`") | — | `## Context` | `no-change` | the fix-plan index's own assumption rule, a different family |
| 52 | `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` ("fix-plan `## Context` + per-finding files"; `## Context discipline`) | — | `## Context` | `no-change` | the fix-plan index, a different family |
| 53 | `plugin/instructions/user_review_fixes_instructions_core.md` (`<fix_plan_path>` row) | — | `## Context` | `no-change` | the fix-plan index, a different family |
| 54 | `plugin/samples/sample_code_review.md` ("the story index's second `Top risks:` entry") | — | `Top risks` | `no-change` | Task 3 keeps the sample's three `Top risks:` entries in their order, so the ordinal still resolves |
| 55 | `plugin/samples/sample_story/task_1_plan.md` (blockquote, "plus the story index's `## Context`") | — | `## Context`, `Top risks` | `change` | Task 3 |
| 56 | `plugin/samples/sample_story/task_2_plan.md` (blockquote) | — | `## Context`, `Top risks` | `change` | Task 3 |
| 57 | `plugin/samples/sample_story/task_3_plan.md` (blockquote) | — | `## Context`, `Top risks` | `change` | Task 3 |
| 58 | `plugin/samples/sample_story_plan.md` → `## Context` | — | `## Context`, `Top risks` | `change` | Task 3 |
| 59 | `plugin/samples/sample_task_plan.md` → `## The split: thin index + self-contained per-item files` | — | `## Context`, `Top risks` | `change` | Task 3 |
| 60 | `plugin/samples/sample_user_review_fix_plan.md` (its own `## Context`) | — | `## Context` | `no-change` | the fix-plan index, a different family |
| 61 | `harness-runs/architecture_branch_reviews/README.md` | self-adopted | `## Context` | `no-change` | mirror of row 2; same reason |
| 62 | `harness-runs/architecture_reviews/README.md` | self-adopted | `## Context` | `no-change` | mirror of row 3; same reason |
| 63 | `harness-runs/story_plans/README.md` | self-adopted | `## Context` | `no-change` | mirror of row 7; same reason |
