# Story: The reader of an agent, command or instruction file is the agent that runs it

## Context

The minimal-prose bar keeps a sentence when a reader you can name would go wrong without it, and never says who may be named. Notes written for maintainers pass that test, and every agent that loads the file then reads them. This story defines the reader of an agent, command or instruction file as the agent that runs it, and says where a maintainer note or a feature description goes instead. The agents that write these files, the reviewers that grade them, and the agents that write and review a task plan all apply the same definition.

Constraints that bind every task:

- The definition is one wording, byte-identical in every plugin file that carries it.
- The bar asks the same as before of conventions documents, code comments, the lessons ledger and the project's root instruction file.
- Prose the plugin's files already hold is not rewritten to meet the new definition.
- No conventions document is edited.

**Exception to the layer ship order:** the `cli` task ships last, after the `plugin` tasks, because its suite asserts the text they write.

**Top risks:** the copies of the definition could drift apart, so that a writer and its reviewer apply different rules; Task 4 guards this with a static check. A reviewer could still accept a maintainer as the reader of a kept sentence, which Tasks 2 and 3 prevent by refusing that answer in the text each reviewer grades from. The definition could also leak into the test for other kinds of file, which Task 1 prevents by leaving the general test unchanged.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`** — the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_minimal_prose_agent_reader/task_<K>_plan.md`.

1. [x] **Task 1** — Define the reader in the four copies of the minimal-prose entry _(layer: plugin)_ _(points: 10)_
2. [x] **Task 2** — Grade added prose by the same reader in the finding grades and the three diff reviewers _(layer: plugin)_ _(points: 15)_
3. [x] **Task 3** — Apply the same reader when a task plan is written and reviewed _(layer: plugin)_ _(points: 10)_
4. [x] **Task 4** — Hold the reader definition identical across its copies in the direct-instruction suite _(layer: cli)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

- *"Every copy of the bar names the agent that runs the file as the reader of an agent, command or instruction file, and says where a maintainer note and a feature description go."*
- *"A change that adds a maintainer note to one of these files is a Must Fix for every reviewer that grades added prose, and naming a maintainer as its reader does not clear it."*
- *"A task that asks for such a note is a Must Fix in the task-plan review."*

**Derivation entry D1 — statements of the bar (command).** Re-run verbatim from the repository root: `git grep -nE 'Minimal prose|stricter bar|Prose volume|its reader must do|reader you can name|developer documentation|No text without a reader' -- plugin cli/templates .claude`

**Derivation entry D2 — every document that grades by the shared grades (command).** `git grep -l 'finding_grades.md' -- plugin`

**Derivation entry D3 — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- \*\*' harness-runs/lessons.md`. **Artifact:** that ledger. **Traversal:** its topic headings in file order, then the one-line rules under each. **Decision rule:** a rule is reached when its text names the minimal-prose bar or a file's reader.

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule` | `layer-implementer` copy | D1 | `change` | Task 1 |
| 2 | `plugin/agents/conventions-writer.md` → `## Minimal prose — every line carries a rule` | `conventions-writer` copy | D1 | `change` | Task 1 |
| 3 | `plugin/agents/conventions-reviewer.md` → `## Minimal prose — every line carries a rule` | `conventions-reviewer` copy | D1 | `change` | Task 1 |
| 4 | `plugin/commands/analyze.md` → `## Minimal prose — every line carries a rule` | `analyze` copy | D1 | `change` | Task 1 |
| 5 | `plugin/agents/layer-implementer.md` → `### Match a sibling's schema, not its length` ("Your own content is bounded by") | — | D1 | `no-change` | it points at the entry and states no bar |
| 6 | `plugin/agents/layer-implementer.md` → `## Working modes` ("where the detail file asks for text") | — | D1 | `no-change` | it points at the entry, so it refuses a maintainer note once row 1 changes |
| 7 | `plugin/agents/conventions-reviewer.md` → `## What to verify` ("18. **Every line carries a rule.**") | — | D1 | `no-change` | it grades conventions documents, whose test stays as it is |
| 8 | `plugin/agents/conventions-reviewer.md` → "**Minimal prose.** State the rule, not the argument for it." | — | D1 | `no-change` | it governs the reviewer's own returned findings |
| 9 | `plugin/commands/analyze.md` → `## Steps` ("composing them and apply both to what you compose") | — | D1 | `no-change` | it points at the entry, for the project's root instruction file, whose test stays as it is |
| 10 | `plugin/agents/branch-reviewer.md` → **Prose volume — the receiving side.** | `branch-reviewer` copy | D1, D2 | `change` | Task 2 |
| 11 | `plugin/agents/layer-reviewer.md` → **Prose volume — the receiving side.** | `layer-reviewer` copy | D1, D2 | `change` | Task 2 |
| 12 | `plugin/agents/skeptic-reviewer.md` → **Prose volume — the receiving side.** | `skeptic-reviewer` copy | D1, D2 | `change` | Task 2 |
| 13 | `plugin/agents/branch-reviewer.md` → `### Must Fix triggers` (both **Prose volume** rows) | `branch-reviewer` copy | D1 | `no-change` | the rows already grade such text Must Fix and name no reader |
| 14 | `plugin/agents/layer-reviewer.md` → `### Must Fix triggers` (both **Prose volume** rows) | `layer-reviewer` copy | D1 | `no-change` | as row 13 |
| 15 | `plugin/agents/skeptic-reviewer.md` → `### Must Fix triggers` (both **Prose volume** rows) | `skeptic-reviewer` copy | D1 | `no-change` | as row 13 |
| 16 | `plugin/instructions/finding_grades.md` → `## Calibration` | — | D1 | `change` | Task 2 |
| 17 | `plugin/agents/task-plan-writer.md` → `## Process` → **Agent, command and instruction files:** | — | D1 | `change` | Task 3 |
| 18 | `plugin/agents/task-plan-reviewer.md` → `### Completeness (Must Fix)` → **No text without a reader.** | — | D1, D2 | `change` | Task 3 |
| 19 | `plugin/agents/task-plan-reviewer.md` → `### Must Fix triggers` (the **No text without a reader** row) | — | D1 | `no-change` | it already gives the check its class |
| 20 | `cli/templates/claude/context/conventions.md` → **One harness rule, kept whatever else this document says** | — | D1 | `no-change` | it binds conventions documents only, whose test stays as it is |
| 21 | `.claude/context/conventions.md` → **One harness rule, kept whatever else this document says** | — | D1 | `no-change` | a conventions document, never a plan target; it binds conventions documents only, so nothing it states is falsified |
| 22 | `.claude/context/plugin.md` → `## Writing agent prose` ("**A rule is a direct instruction.**") | — | D1 | `no-change` | a conventions document, never a plan target; it states the bar without the new reader, so it is raised as a `stale-rule` entry of `corpus_staleness` for a supervised `/devscene:analyze plugin` re-run or a hand edit |
| 23 | `.claude/context/plugin.md` → `## Writing agent prose` ("**Each rule is stated once.**") | — | D1 | `no-change` | a conventions document, never a plan target; its four-copy rule still holds and Task 1 follows it |
| 24 | `.claude/context/plugin.md` → `## Writing agent prose` ("**Drop rationale the agent does not act on.") | — | D1 | `no-change` | a conventions document, never a plan target; it already names the agent |
| 25 | `plugin/agents/architecture-reviewer.md` | — | D2 | `no-change` | it grades by `finding_grades.md`, which gains the definition (Task 2), and carries no copy of the bar |
| 26 | `plugin/agents/business-parity-reviewer.md` | — | D2 | `no-change` | as row 25 |
| 27 | `plugin/agents/qa-tester.md` | — | D2 | `no-change` | as row 25 |
| 28 | `plugin/agents/review-plan-reviewer.md` | — | D2 | `no-change` | as row 25 |
| 29 | `plugin/agents/test-fix-plan-writer.md` | — | D2 | `no-change` | as row 25 |
| 30 | `plugin/agents/ui-tests-plan-reviewer.md` | — | D2 | `no-change` | as row 25 |
| 31 | `plugin/agents/user-review-fix-plan-writer.md` | — | D2 | `no-change` | as row 25 |
| 32 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | D2 | `no-change` | it points at the grades and grades nothing |
| 33 | `plugin/instructions/dispatch_discipline_instructions.md` | — | D2 | `no-change` | it points at the grades and states no bar |
| 34 | `plugin/instructions/plan_review_rounds.md` | — | D2 | `no-change` | it points at the grades and states no bar |
| 35 | `harness-runs/lessons.md` → `## Agent prose` ("A shared instruction module carries only what its runtime reader acts on.") | — | D3 | `no-change` | the definition agrees with it |
| 36 | `harness-runs/lessons.md` → `## Agent prose` ("Read a block several files carry as their own copies") | — | D3 | `no-change` | the plan complies: every copy changes together |
| 37 | `harness-runs/lessons.md` → `## Agent prose` ("A plan that keeps a sentence under the minimal-prose bar names the reader") | — | D3 | `no-change` | it still holds; the definition only settles which reader counts in these files |
