# Story: Agent, command and instruction files are written as direct instructions

## Context

Agent, command and instruction files keep growing with prose that no reader acts on. This story stops it at four points: the task-plan writer does not plan such text, the task-plan reviewer reports a plan that asks for it, the layer implementer does not write it, and the branch reviewer reports it when it is added. Both reviewers grade it Must Fix.

Three constraints bind every task. The covered files are named the same way everywhere: "agent, command or instruction file". What may stay in them is also named the same way: what the reader must do, the facts it needs to do that, and every edge case. No word count, line budget or ratio is introduced. The text this branch adds to the plugin meets the rule itself, and existing wordy files are not rewritten.

The four definitions are not enough on their own. The shared grading rules require a failure sentence and list merely descriptive text as never a Must Fix, and two further reviewers carry a byte-identical copy of the branch reviewer's prose paragraph, which grades padding Should Fix. Those change too, or the same finding would be graded lower elsewhere in the plugin.

**Exception to the layer ship order:** the `cli` task ships after the `plugin` tasks, because its suite asserts text those tasks write. The catch-all task stays last.

**Top risks:** a reviewer could still downgrade the finding because the grading rules give it no failure sentence, which Task 1 guards by stating one. The wording could drift between the definitions, so that they disagree on which files are covered or what may stay; Task 4 guards this with a static check. A reviewer could also flag a needed fact or an edge case as padding, which the shared wording in Tasks 1, 2 and 3 prevents by naming both as text that stays.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]` — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere (sub-step bullets in per-task files) are informational only, and the commit step never touches them.

1. [x] **Task 1** — Grade unneeded text in agent, command and instruction files Must Fix in every diff reviewer _(layer: plugin)_ _(points: 15)_
2. [x] **Task 2** — Plan only what the reader of an agent, command or instruction file needs, and review plans for it _(layer: plugin)_ _(points: 10)_
3. [ ] **Task 3** — Hold instruction and command files to the agent-definition bar in the layer implementer _(layer: plugin)_ _(points: 10)_
4. [ ] **Task 4** — Add the static check that holds the shared wording and grade aligned _(layer: cli)_ _(points: 15)_
5. [ ] **Task 5** — Register the new suite as a tree guard _(layer: general)_ _(points: 5)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

- *"Each of the four agent definitions states its part of the rule above, once, as a direct instruction."*
- *"No remaining text in the plugin allows an instruction or command file a looser bar than an agent definition."*
- *"Both reviewer definitions grade such a finding Must Fix, and no severity rule elsewhere in the plugin grades it lower."*

**Derivation entry — the four definitions (command).** Re-run verbatim: `git ls-files -- plugin/agents/task-plan-writer.md plugin/agents/task-plan-reviewer.md plugin/agents/layer-implementer.md plugin/agents/branch-reviewer.md`

**Derivation entry — prose bars and severity rules (command).** Re-run verbatim: `git grep -nE 'Minimal prose|stricter bar|Prose volume|argument for it|only describes|supporting material|Style, wording' -- plugin`

**Closure invariant:** every site either entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/task-plan-writer.md` → `## Process` step 5 | — | first entry | `change` | Task 2 |
| 2 | `plugin/agents/task-plan-reviewer.md` → `### Completeness (Must Fix)` and `### Must Fix triggers` | — | first entry | `change` | Task 2 |
| 3 | `plugin/agents/layer-implementer.md` → **Agent definitions take the stricter bar:** | — | both entries | `change` | Task 3 |
| 4 | `plugin/agents/layer-implementer.md` → `### Name the consumer, then place the evidence` ("keep supporting material") | — | second entry | `change` | Task 3 — it lets an instruction file carry derivations and audit trails |
| 5 | `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule` (the heading) | — | second entry | `no-change` | other text cites the heading; the bar under it is row 3 |
| 6 | `plugin/agents/layer-implementer.md` → `### Match a sibling's schema, not its length` ("is bounded by `## Minimal prose") | — | second entry | `no-change` | it points at the bar and states none |
| 7 | `plugin/agents/branch-reviewer.md` → **Prose volume — the receiving side.** and `### Must Fix triggers` | `branch-reviewer` copy | both entries | `change` | Task 1 |
| 8 | `plugin/agents/layer-reviewer.md` → **Prose volume — the receiving side.** and `### Must Fix triggers` | `layer-reviewer` copy | second entry | `change` | Task 1 |
| 9 | `plugin/agents/skeptic-reviewer.md` → **Prose volume — the receiving side.** and `### Must Fix triggers` | `skeptic-reviewer` copy | second entry | `change` | Task 1 |
| 10 | `plugin/instructions/finding_grades.md` → `## Never a Must Fix on its own` ("A sentence that only describes the project") | — | second entry | `change` | Task 1 |
| 11 | `plugin/instructions/finding_grades.md` → `## Nice to Have` ("Style, wording or ordering.") | — | second entry | `no-change` | it grades how needed text is worded; the calibration rows Task 1 adds settle text that is not needed |
| 12 | `plugin/agents/conventions-writer.md` → **Minimal prose.** | `conventions-writer` copy | second entry | `no-change` | already states the rule without the argument for it |
| 13 | `plugin/agents/conventions-reviewer.md` → **Minimal prose.** | `conventions-reviewer` copy | second entry | `no-change` | already states the rule without the argument for it |
| 14 | `plugin/agents/user-review-fix-plan-writer.md` ("never the argument for it") | — | second entry | `no-change` | it governs a lessons-ledger entry, which is not an agent, command or instruction file |
