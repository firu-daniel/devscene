# Story: Bring every file under `plugin/commands/` to the minimal-prose bar

## Context

This branch revises the files under `plugin/commands/` against the bar `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule` sets for agent, command and instruction files: each line a named reader needs, every rule a direct instruction rather than its argument. The prose was written before the bar existed. The plan cuts rationale, narrative, descriptions of other components and rules restated from the file or document that owns them. A file already at the bar stays unchanged: seven of the twenty-three are kept as they are, and the scope register below records each with its reason.

Constraints that bind every task: behaviour does not change, so every instruction, fact and edge case a reader acts on stays, reworded or not. Every literal another file quotes stays byte-identical: wire strings, return-field names, sentinel lines, every heading, step number and labelled sub-step another file cites, and every phrase a test pins. No cut touches a phrase a test pins, so the branch edits no test. All four tasks are in the `plugin` layer and edit disjoint files, so their order is arbitrary. Prose outside `plugin/commands/`, including the conventions documents and templates, is out of scope.

**Top risks:** the most likely failure is a cut that removes a literal another file or test quotes. `analyze.md` carries the most of these: its byte-identical minimal-prose section, the provenance-line phrases of (4a) and (4b), and the citations conventions documents point into. Task 1 guards it with a per-cut grep check and a re-grep of every pinned literal. The second risk is a cut to the setup steps or cited headings of the autonomous entry commands, which the flow host's setup graph and the forks' `<gate_launcher>` rows depend on. Task 4 leaves those steps untouched. The third is a dangling `## Resolved values` token or placeholder list after a cut, which every task re-checks.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker**: in every flow that runs the unit loop, that is the commit step, `commit-on-branch.sh --unit`, and in the supervised flow, which runs none, it is the orchestrator itself. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_commands_minimal_prose/task_<K>_plan.md`.

1. [x] **Task 1** — Bring `analyze.md` to the minimal-prose bar _(layer: plugin)_ _(points: 20)_
2. [x] **Task 2** — Bring the run-control commands answer, pause, resume, status and user-review to the bar _(layer: plugin)_ _(points: 20)_
3. [x] **Task 3** — Bring prompt, qa-test, the semi-autonomous plan start, the user-review fix-plan start and `README.txt` to the bar _(layer: plugin)_ _(points: 15)_
4. [ ] **Task 4** — Bring the semi-autonomous implement commands and the three autonomous engine commands to the bar _(layer: plugin)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Revise every file under `plugin/commands/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`)"*

**Derivation entry — corpus files (command).** Re-run verbatim from the checkout root: `git ls-files plugin/commands`

No standing tracked artifact under `harness-runs/` holds a row for a file in this set: `lessons.md` names no command file, and no standing matrix covers `plugin/commands/`. No mirrored copy of any of these files is tracked elsewhere, so every `Copy` cell is `—`.

**Closure invariant:** every path the derivation entry prints appears as a row below, and every row is a path it prints.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/README.txt` | — | command entry | `change` | Task 3 |
| 2 | `plugin/commands/analyze.md` | — | command entry | `change` | Task 1 |
| 3 | `plugin/commands/branch-answer.md` | — | command entry | `change` | Task 2 |
| 4 | `plugin/commands/branch-implement-plan-semi-autonomous.md` | — | command entry | `change` | Task 4 |
| 5 | `plugin/commands/branch-implement-plan.md` | — | command entry | `no-change` | Already at the bar: a heading-line context, the `## Resolved values` table, and four steps the reader acts on. Step 1 is the working-directory paragraph seven commands carry byte-identical, and editing one copy would split the block. |
| 6 | `plugin/commands/branch-implement-review.md` | — | command entry | `no-change` | Already at the bar. Step 3's split-review layout and round-suffix rule are facts the session acts on, and step 1 is the shared working-directory paragraph. |
| 7 | `plugin/commands/branch-implement-user-review-semi-autonomous.md` | — | command entry | `change` | Task 4 |
| 8 | `plugin/commands/branch-implement-user-review.md` | — | command entry | `no-change` | Already at the bar. The `## Context:` heading line's pointer to the semi-autonomous variant routes a user who wants it, step 3's fix-plan layout is acted on, and step 1 is the shared working-directory paragraph. |
| 9 | `plugin/commands/branch-pause.md` | — | command entry | `change` | Task 2 |
| 10 | `plugin/commands/branch-prompt.md` | — | command entry | `change` | Task 3 |
| 11 | `plugin/commands/branch-qa-test.md` | — | command entry | `change` | Task 3 |
| 12 | `plugin/commands/branch-resume.md` | — | command entry | `change` | Task 2 |
| 13 | `plugin/commands/branch-review.md` | — | command entry | `no-change` | Already at the bar. It has one context sentence, the parity framing gated on `phases.parity`, and two steps. |
| 14 | `plugin/commands/branch-start-docs-autonomous.md` | — | command entry | `change` | Task 4 |
| 15 | `plugin/commands/branch-start-plan-autonomous.md` | — | command entry | `change` | Task 4 |
| 16 | `plugin/commands/branch-start-plan-semi-autonomous.md` | — | command entry | `change` | Task 3 |
| 17 | `plugin/commands/branch-start-plan.md` | — | command entry | `no-change` | Already at the bar. Every step is an instruction the drafting session acts on: the existing-plan question, the conventions read, the single-layer and size ceilings, the three sample files, and the opt-in UI-test plan. Its untrusted-input pointer is pinned by `cli/test/untrusted-input-corpus.test.mjs`. |
| 18 | `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | command entry | `change` | Task 4 |
| 19 | `plugin/commands/branch-start-user-review-fix-plan.md` | — | command entry | `change` | Task 3 |
| 20 | `plugin/commands/branch-status.md` | — | command entry | `change` | Task 2 |
| 21 | `plugin/commands/branch-user-review.md` | — | command entry | `change` | Task 2 |
| 22 | `plugin/commands/read-mention.md` | — | command entry | `no-change` | Already at the bar. Each Context bullet states a fact the one-shot session acts on (its invoker, that it takes no argument, its tool set), and the steps point at `mention_reading.md` without restating it. |
| 23 | `plugin/commands/write-task-prompt.md` | — | command entry | `no-change` | Already at the bar: five direct steps and one scope fence. |
