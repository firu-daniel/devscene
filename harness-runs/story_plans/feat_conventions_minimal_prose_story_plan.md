# Story: One minimal-prose entry for every author and grader of a conventions document

## Context

This branch makes the `## Minimal prose — every line carries a rule` entry that `plugin/agents/layer-implementer.md` carries the one rule that every author and grader of a conventions document works under. The entry gets new wording once, in `layer-implementer`: it now defines **non-rule prose** and drops its implementer-only sentence. That wording is then copied byte-for-byte into `conventions-writer`, `conventions-reviewer` and the `/devscene:analyze` command. The conventions reviewer gains a document-pass check (18) and a corpus check `C7`. Both raise non-rule prose with a correction that states the rule without its argument. `plugin/instructions/finding_grades.md`, which every grading reviewer reads, and the three reviewers carrying the **Prose volume** paragraph grade non-rule prose added to a conventions document as Must Fix. The shared cross-layer skeleton that `devscene init` ships gains a rule block. It binds every edit to any conventions document, a hand edit included, and the conventions writer keeps it through `prior_rule_block`. A new corpus test holds the copies, the definition and the grade lines together. Gate 8's sensitivity leg plants the new shape.

Constraints that bind every task:

- No task edits a conventions document. This repository's `.claude/context/*.md` and the frozen capture under `examples/notes-app/.claude/context/` stay as they are, and rewriting them is outside this branch.
- The definition of non-rule prose is one literal, carried byte-identical wherever it appears.
- `conventions-writer.md` and `conventions-reviewer.md` keep carrying no Must Fix grading phrase and no `finding_grades.md` citation.
- No durable file gains a line coordinate.

Ship order exception: Task 6, the corpus test, is a `cli` task that ships after the `plugin` tasks because it reads the text they write. Task 1, the other `cli` task, ships first in configured order.

**Top risks:** The likeliest failure is the four copies of the entry drifting apart, so a writer and its reviewer apply different rules. Task 2 fixes the one source wording, and Task 6's test holds every copy byte-identical to it. The second risk is a grader meeting two answers: the new Must Fix beside the existing "padding is Should Fix" sentence and the "Never a Must Fix" list. Task 5 states the precedence in both places and changes the three shared paragraphs identically, so the existing `direct-instruction-corpus` guard stays green.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`** — the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_conventions_minimal_prose/task_<K>_plan.md`.

1. [x] **Task 1** — Add the every-line-carries-a-rule block to the shared conventions skeleton `init` ships _(layer: cli)_ _(points: 10)_
2. [ ] **Task 2** — Reword `layer-implementer`'s minimal-prose entry into the shared form that defines non-rule prose _(layer: plugin)_ _(points: 10)_
3. [ ] **Task 3** — Carry the entry in `conventions-writer` and `/devscene:analyze` _(layer: plugin)_ _(points: 15)_
4. [ ] **Task 4** — Carry the entry in `conventions-reviewer` and grade documents by it: check (18) and corpus check `C7` _(layer: plugin)_ _(points: 20)_
5. [ ] **Task 5** — Grade non-rule prose added to a conventions document as Must Fix in `finding_grades.md` and the three Prose-volume reviewers _(layer: plugin)_ _(points: 15)_
6. [ ] **Task 6** — Add the `minimal-prose-corpus` test holding the entry copies, the definition and the grade lines _(layer: cli)_ _(points: 15)_
7. [ ] **Task 7** — Register the new test as a tree guard and plant the `C7` shape in Gate 8 _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Give every agent and command that writes or reviews a conventions document the same `## Minimal prose — every line carries a rule` entry that `plugin/agents/layer-implementer.md` carries, and make the conventions reviewer grade a document against it."* The register also covers the prompt's decided grade, *"Every reviewer that grades its findings grades non-rule prose in a conventions document as **Must Fix**"*, and its hand-edit binding through *"the conventions document `devscene init` ships"*.

**Derivation entry D1 — writers and reviewers of a conventions document (command).** Re-run verbatim from the repository root: `git grep -l -E 'conventions-writer|conventions-reviewer' -- plugin/agents plugin/commands plugin/instructions plugin/docs`

**Derivation entry D2 — every grader of findings (command).** `git grep -l 'finding_grades.md' -- plugin`

**Derivation entry D3 — existing minimal-prose and prose-grade statements (command).** `git grep -n -E 'Minimal prose|never Must Fix|Never a Must Fix' -- plugin cli/templates`

**Derivation entry D4 — the conventions skeletons `init` ships (command).** `git ls-files cli/templates/claude/context`

**Derivation entry D5 — text this branch's new check and rule block make false (command).** `git grep -n -E 'skeletons carry none|C1.{1,8}C6' -- plugin docs/development.md docs/analyze.md`

**Derivation entry D6 — the conventions documents themselves (command).** `git ls-files .claude/context examples/notes-app/.claude/context`

**Derivation entry D7 — standing-artifact rows (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `## ` topic headings in file order, then the `- **` one-line rules under each (`grep -nE '^## |^- \*\*' harness-runs/lessons.md`). **Decision rule:** a rule is reached when it sits under `## Agent prose` or `## Tests and tree guards`.

**Closure invariant:** every site each derivation entry reaches appears as a row below, and every hit a command entry emits is accounted for by a row.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule` | — | D3 | `change` | Task 2 |
| 2 | `plugin/agents/layer-implementer.md` → `### Match a sibling's schema, not its length` ("bounded by `## Minimal prose — every line carries a rule` above") | — | D3 | `no-change` | it cites the heading, which Task 2 keeps byte-identical |
| 3 | `plugin/agents/conventions-writer.md` → `## House rules` ("**Minimal prose.** State the rule, not the argument for it — in the document you write as well.") | — | D1, D3 | `change` | Task 3 replaces it with the entry |
| 4 | `plugin/agents/conventions-writer.md` → `## Invocation contract` (the "**corpus check id**" bullet, `C1`–`C6`) | — | D5 | `change` | Task 3 |
| 5 | `plugin/agents/conventions-writer.md` → `### Return fields` → `prior_rule_block` ("skeletons carry none") | — | D5 | `change` | Task 3 |
| 6 | `plugin/commands/analyze.md` → `## Context` / `## Steps` (4b) ("bound by the writer's own content rules, by reference") | — | D1 | `change` | Task 3 |
| 7 | `plugin/agents/conventions-reviewer.md` → `## House rules` ("**Minimal prose.** State the rule, not the argument for it.") | — | D1, D3 | `no-change` | it governs the reviewer's own returned findings, a point-in-time output the entry does not bind; the entry lands beside it in Task 4 |
| 8 | `plugin/agents/conventions-reviewer.md` → `## What to verify` (checks, the sweep run list, check (2) "skeletons carry none") | — | D1, D5 | `change` | Task 4 |
| 9 | `plugin/agents/conventions-reviewer.md` → `## The corpus pass — what to verify` ("The ids below are `C1`–`C6`") | — | D5 | `change` | Task 4 |
| 10 | `plugin/agents/conventions-reviewer.md` → `### Return fields` → `check_id` (`C1`–`C6`) | — | D5 | `change` | Task 4 |
| 11 | `plugin/schemas/conventions-reviewer.return.json` → `check_id` description ("C1-C6") | — | D5 | `change` | Task 4 |
| 12 | `plugin/instructions/dispatch_discipline_instructions.md` → `## The receiving side — the roster that carries the backstop` ("Two exclusions") | — | D1, D2 | `no-change` | it neither writes nor grades a conventions document |
| 13 | `plugin/instructions/mention_reading.md` ("*Field names byte-stable*") | — | D1 | `no-change` | it quotes the writer's wire phrase only |
| 14 | `plugin/instructions/finding_grades.md` → `## Calibration`, `## Never a Must Fix on its own` | — | D3 | `change` | Task 5 |
| 15 | `plugin/agents/layer-reviewer.md` → **Prose volume — the receiving side.**, `### Must Fix triggers` | — | D2, D3 | `change` | Task 5 |
| 16 | `plugin/agents/branch-reviewer.md` → **Prose volume — the receiving side.**, `### Must Fix triggers` | — | D2, D3 | `change` | Task 5 |
| 17 | `plugin/agents/skeptic-reviewer.md` → **Prose volume — the receiving side.**, `### Must Fix triggers` | — | D2, D3 | `change` | Task 5 |
| 18 | `plugin/agents/branch-reviewer.md` → "**Extract carry-over candidates:**" | — | D3 | `no-change` | it names grades for carry-over and states no prose grade |
| 19 | `plugin/agents/architecture-reviewer.md` | — | D2 | `no-change` | it grades by `finding_grades.md`, which carries the new rows (Task 5), and states no grade for other prose |
| 20 | `plugin/agents/business-parity-reviewer.md` | — | D2 | `no-change` | as row 19 |
| 21 | `plugin/agents/qa-tester.md` | — | D2 | `no-change` | as row 19 |
| 22 | `plugin/agents/review-plan-reviewer.md` | — | D2 | `no-change` | as row 19 |
| 23 | `plugin/agents/task-plan-reviewer.md` → **No text without a reader.** | — | D2 | `no-change` | as row 19; its agent-file check is unchanged, and a plan asking for non-rule prose takes the new `## Calibration` row |
| 24 | `plugin/agents/test-fix-plan-writer.md` | — | D2 | `no-change` | as row 19 |
| 25 | `plugin/agents/ui-tests-plan-reviewer.md` | — | D2 | `no-change` | as row 19 |
| 26 | `plugin/agents/user-review-fix-plan-writer.md` | — | D2 | `no-change` | as row 19 |
| 27 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | D2 | `no-change` | it points at `finding_grades.md` and grades nothing |
| 28 | `plugin/instructions/plan_review_rounds.md` | — | D2 | `no-change` | it cites `### The entry fields` only |
| 29 | `cli/templates/claude/context/conventions.md` | — | D4 | `change` | Task 1 |
| 30 | `cli/templates/claude/context/layer.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 31 | `cli/templates/claude/context/api.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 32 | `cli/templates/claude/context/data-layer.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 33 | `cli/templates/claude/context/data-storage.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 34 | `cli/templates/claude/context/docs-catalog.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 35 | `cli/templates/claude/context/domain.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 36 | `cli/templates/claude/context/module.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 37 | `cli/templates/claude/context/package.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 38 | `cli/templates/claude/context/presentation.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 39 | `cli/templates/claude/context/state-slices.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 40 | `cli/templates/claude/context/tests.md` | — | D4 | `no-change` | a layer skeleton: the hand-edit binding of **any** conventions document is stated once, in the shared skeleton every no-argument analyze run covers (row for `conventions.md`) |
| 41 | `docs/development.md` → **Gate 8** → "**Between the runs — plant, by hand.**" (`C1`–`C6`) | — | D5 | `change` | Task 7 |
| 42 | `.claude/context/cli.md` | — | D6 | `no-change` | a conventions document: never a plan target. The task prompt puts its rewrite out of scope, and no rule it states is falsified |
| 43 | `.claude/context/conventions.md` | — | D6 | `no-change` | a conventions document: never a plan target. The task prompt puts its rewrite out of scope, and no rule it states is falsified |
| 44 | `.claude/context/devscene-flow-host.md` | — | D6 | `no-change` | a conventions document: never a plan target. The task prompt puts its rewrite out of scope, and no rule it states is falsified |
| 45 | `.claude/context/devscene-run-report.md` | — | D6 | `no-change` | a conventions document: never a plan target. The task prompt puts its rewrite out of scope, and no rule it states is falsified |
| 46 | `.claude/context/docs-retrieval.md` | — | D6 | `no-change` | a conventions document: never a plan target. The task prompt puts its rewrite out of scope, and no rule it states is falsified |
| 47 | `.claude/context/graphscene.md` | — | D6 | `no-change` | a conventions document: never a plan target. The task prompt puts its rewrite out of scope, and no rule it states is falsified |
| 48 | `.claude/context/plugin.md` | — | D6 | `no-change` | a conventions document: never a plan target. The task prompt puts its rewrite out of scope, and no rule it states is falsified |
| 49 | `examples/notes-app/.claude/context/conventions.md` | — | D6 | `no-change` | frozen capture (`.claude/context/conventions.md` → `## Documents of record`) and a conventions document |
| 50 | `examples/notes-app/.claude/context/data-layer.md` | — | D6 | `no-change` | frozen capture (`.claude/context/conventions.md` → `## Documents of record`) and a conventions document |
| 51 | `examples/notes-app/.claude/context/domain.md` | — | D6 | `no-change` | frozen capture (`.claude/context/conventions.md` → `## Documents of record`) and a conventions document |
| 52 | `examples/notes-app/.claude/context/presentation.md` | — | D6 | `no-change` | frozen capture (`.claude/context/conventions.md` → `## Documents of record`) and a conventions document |
| 53 | `examples/notes-app/.claude/context/tests.md` | — | D6 | `no-change` | frozen capture (`.claude/context/conventions.md` → `## Documents of record`) and a conventions document |
| 54 | `harness-runs/lessons.md` → `## Agent prose` → "State a new behaviour once, in the section that decides it" | — | D7 | `no-change` | the plan complies: non-rule prose is defined in the entry and repeated only where a grader cannot read the entry, under Task 6's check |
| 55 | `harness-runs/lessons.md` → `## Agent prose` → "When an agent definition has to give back words" | — | D7 | `no-change` | no definition here gives back words |
| 56 | `harness-runs/lessons.md` → `## Agent prose` → "Keep a machine-read contract the model never acts on" | — | D7 | `no-change` | only the schema's description string changes (Task 4) |
| 57 | `harness-runs/lessons.md` → `## Agent prose` → "A shared instruction module carries only what its runtime reader acts on" | — | D7 | `no-change` | `finding_grades.md` gains only rows a grader acts on |
| 58 | `harness-runs/lessons.md` → `## Agent prose` → "A value a script or graph may route on" | — | D7 | `no-change` | `C7` is one token |
| 59 | `harness-runs/lessons.md` → `## Agent prose` → "When a change makes agent definitions state one rule in two places" | — | D7 | `no-change` | the plan complies: Task 6 ships the static check, Task 7 registers it |
| 60 | `harness-runs/lessons.md` → `## Tests and tree guards` → "Register a tree guard only when its test can be run by the single-file command of every layer" | — | D7 | `no-change` | the plan complies: the catch-all document's `cli` single-file command runs it, as it runs the existing guards over `plugin/**` |
| 61 | `harness-runs/lessons.md` → `## Tests and tree guards` → "A static check guarding a \"must route to X\" rule" | — | D7 | `no-change` | not this branch's shape |
| 62 | `harness-runs/lessons.md` → `## Tests and tree guards` → "When a test suite would otherwise wait out a real retry backoff" | — | D7 | `no-change` | no retry here |
