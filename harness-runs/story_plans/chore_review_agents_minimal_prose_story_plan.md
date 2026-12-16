# Story: Bring the reviewer agent files under `plugin/agents/` to the minimal-prose bar

## Context

This branch revises the ten reviewer agent files the task prompt names against the bar `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule` sets for agent, command and instruction files: each line a named reader needs, every rule a direct instruction rather than its argument. The prose predates the bar. The plan cuts rationale, narrative about other components, and anecdotes that restate the rule beside them. It cuts no edge case, and no sentence that settles which of two rules wins. Every file gets at least one cut, and most get only a few: these files are mostly rules already.

Constraints that bind every task: behaviour does not change. Every literal another file or test quotes stays byte-identical: headings, frontmatter, wire strings, return fields, `### Must Fix triggers` rows, the shared blocks several agents carry word for word (`## Unsolicited dispatch guidance`, the `<repo_root>` row, the read-only allowlist sentence, the docs-tool bullet, the recorded-rejection paragraph, the site-anchor parenthetical, the no-remote fallback sentence), and every phrase a corpus test pins. No cut touches a pinned phrase, so the branch edits no test. Each listed cut is checked first with a grep of a distinctive substring across the tree. All four tasks are in the `plugin` layer and edit disjoint files. `conventions-reviewer.md` and the writer, implementer and QA agent files belong to `chore_writer_agents_minimal_prose`.

**Top risks:** the likeliest failure is a cut that removes a phrase a corpus test pins: the **Prose volume** paragraph and rows in the branch, layer and skeptic reviewers, the shared assumption-grep sentence, the review-park answer forms, and the graded lines the Must Fix trigger tables cover. Each task lists its pinned literals and re-greps them (Tasks 1–4). The second risk is a rewording that adds a grading phrase or a second copy of a once-only literal, which a corpus test counts. Tasks 1–3 check their added lines for both. The third is a cut that reads as narrative but resolves a clash between two rules, as the commands branch's one Must Fix was. Task 1 keeps the skeptic reviewer's de-duplication-versus-charter sentence, and every task keeps the phase-gate scope sentences.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker**: in every flow that runs the unit loop, that is the commit step, `commit-on-branch.sh --unit`, and in the supervised flow, which runs none, it is the orchestrator itself. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_review_agents_minimal_prose/task_<K>_plan.md`.

1. [ ] **Task 1** — Bring the branch and skeptic reviewers to the minimal-prose bar _(layer: plugin)_ _(points: 15)_
2. [ ] **Task 2** — Bring the architecture and business-parity reviewers to the minimal-prose bar _(layer: plugin)_ _(points: 15)_
3. [ ] **Task 3** — Bring the review-plan, task-plan and UI-test-plan reviewers to the minimal-prose bar _(layer: plugin)_ _(points: 15)_
4. [ ] **Task 4** — Bring the layer, docs and prompt-injection reviewers to the minimal-prose bar _(layer: plugin)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Revise the reviewer agent files under `plugin/agents/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`)"*, bounded by its `## Decided` list of ten files.

**Derivation entry — corpus files (command).** Re-run verbatim from the checkout root: `git ls-files 'plugin/agents/*-reviewer.md'`

No standing tracked artifact under `harness-runs/` holds a row for a file in this set: neither `lessons.md` nor `improvement_suggestions.md` names a reviewer agent file, and no standing matrix covers `plugin/agents/`. No mirrored copy of these files is tracked elsewhere, so every `Copy` cell is `—`.

**Closure invariant:** every path the derivation entry prints appears as a row below, and every row is a path it prints.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/architecture-reviewer.md` | — | command entry | `change` | Task 2 |
| 2 | `plugin/agents/branch-reviewer.md` | — | command entry | `change` | Task 1 |
| 3 | `plugin/agents/business-parity-reviewer.md` | — | command entry | `change` | Task 2 |
| 4 | `plugin/agents/conventions-reviewer.md` | — | command entry | `no-change` | Outside this branch: the task prompt's `## Not this branch's work` gives the conventions agent files to `chore_writer_agents_minimal_prose`. |
| 5 | `plugin/agents/docs-reviewer.md` | — | command entry | `change` | Task 4 |
| 6 | `plugin/agents/layer-reviewer.md` | — | command entry | `change` | Task 4 |
| 7 | `plugin/agents/prompt-injection-reviewer.md` | — | command entry | `change` | Task 4 |
| 8 | `plugin/agents/review-plan-reviewer.md` | — | command entry | `change` | Task 3 |
| 9 | `plugin/agents/skeptic-reviewer.md` | — | command entry | `change` | Task 1 |
| 10 | `plugin/agents/task-plan-reviewer.md` | — | command entry | `change` | Task 3 |
| 11 | `plugin/agents/ui-tests-plan-reviewer.md` | — | command entry | `change` | Task 3 |
