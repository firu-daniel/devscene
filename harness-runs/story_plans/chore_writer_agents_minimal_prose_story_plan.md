# Story: Bring the writer, implementer, conventions and QA agent files to the minimal-prose bar

## Context

This branch revises thirteen files under `plugin/agents/` against the bar `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule` sets for agent files: keep only what the reader must do, the facts it needs to do that, and every edge case, and state each rule as a direct instruction. The plan cuts rationale, narrative about callers and other components, maintainer history and restatements of a rule another section already states. Twelve of the thirteen files change. `plugin/agents/test-fix-plan-writer.md` was read against the bar and is kept unchanged: every line in it carries an instruction, fact or edge case its reader acts on.

Five shared blocks change, each in every file that carries a copy, so eight reviewer files outside the thirteen are edited for those blocks alone: the location clause in the conventions-document `## Read first` bullet, its surface-layer variant in the UI-test plan writer and reviewer, the phase-off skip sentence, the dispatch-wire sentence, and the `take the strings from it rather than from memory` clause. Blocks read against the bar and kept whole: the `## Resolved values` lead-in's opening sentences, the `<app_dir>` sentences, the `## Minimal prose — every line carries a rule` section (byte-identical in four files by decision), the `## Unsolicited dispatch guidance` section, the rejected-findings paragraph, the `CLAUDE.md` routing-table precedence line, and the `<app_root>` row's mode-contract sentence, which five instruction files share.

Constraints that bind every task: behaviour does not change. Every literal another file quotes or cites stays byte-identical, including frontmatter, headings, dispatch keys, return fields and outcome values, cited bold labels, and the sentences `ARCHITECTURE.md` and `.claude/context/plugin.md` quote. A sentence that settles which of two rules wins is a rule and stays. No listed cut removes a phrase a test pins, so no test changes. All tasks are in the `plugin` layer.

**Top risks:** the likeliest failure is a cut that removes a literal another file quotes, or that leaves one copy of a shared block different from the others. Task 1 makes every shared-block edit, and every task runs a per-cut `git grep` before each removal. The second is a cut that drops a behaviour: each task's verification compares the file against `HEAD` for a surviving statement of every behaviour. The third is drift in the pinned sections that Tasks 2–4 handle, which those tasks protect by naming each one as never edited.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_writer_agents_minimal_prose/task_<K>_plan.md`.

1. [x] **Task 1** — Rewrite the five shared blocks in every file that carries a copy _(layer: plugin)_ _(points: 15)_
2. [x] **Task 2** — Bring `conventions-writer.md` to the bar _(layer: plugin)_ _(points: 15)_
3. [x] **Task 3** — Bring `conventions-reviewer.md` to the bar _(layer: plugin)_ _(points: 15)_
4. [ ] **Task 4** — Bring `task-plan-writer.md` and `layer-implementer.md` to the bar _(layer: plugin)_ _(points: 10)_
5. [ ] **Task 5** — Bring `ui-tests-plan-writer.md` to the bar _(layer: plugin)_ _(points: 15)_
6. [ ] **Task 6** — Bring `user-review-fix-plan-writer.md` to the bar _(layer: plugin)_ _(points: 10)_
7. [ ] **Task 7** — Bring `docs-writer.md` and `statistics-plan-writer.md` to the bar _(layer: plugin)_ _(points: 10)_
8. [ ] **Task 8** — Bring `qa-tester.md` to the bar _(layer: plugin)_ _(points: 15)_
9. [ ] **Task 9** — Bring `qa-tester-mobile-mcp.md` and `README.txt` to the bar _(layer: plugin)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Revise the writer, implementer, conventions and QA agent files under `plugin/agents/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`)"*, bounded by its `## Decided` list *"`conventions-writer.md`, `conventions-reviewer.md`, `task-plan-writer.md`, `layer-implementer.md`, `ui-tests-plan-writer.md`, `user-review-fix-plan-writer.md`, `docs-writer.md`, `test-fix-plan-writer.md`, `statistics-plan-writer.md`, `qa-tester.md`, `qa-tester-mobile-mcp.md`, `qa-tester-mobile-maestro.md` and `README.txt`"* and by *"when it does, it makes the same change in every file that carries a copy, wherever that file is"*.

**Derivation entry — the listed files (command).** Re-run verbatim from the checkout root: `git ls-files plugin/agents/conventions-writer.md plugin/agents/conventions-reviewer.md plugin/agents/task-plan-writer.md plugin/agents/layer-implementer.md plugin/agents/ui-tests-plan-writer.md plugin/agents/user-review-fix-plan-writer.md plugin/agents/docs-writer.md plugin/agents/test-fix-plan-writer.md plugin/agents/statistics-plan-writer.md plugin/agents/qa-tester.md plugin/agents/qa-tester-mobile-mcp.md plugin/agents/qa-tester-mobile-maestro.md plugin/agents/README.txt`

**Derivation entry — copies of the shared blocks and shared clauses this branch changes (command).** Re-run verbatim from the checkout root: `git grep -l -F -e "generates at those configured paths (conventionally under" -e "generates at that layer's configured" -e "not a licence to improvise" -e "are the wire between you and the" -e "a harness fact the policy must exempt" -e "which anticipates output rather than evidencing it" -e "binds regardless of who wrote it" -e "so writer and reviewer cannot disagree" -e "The dispatch is prose, not a keyed block" -- plugin cli docs scripts .claude README.md ARCHITECTURE.md`

**Derivation entry — copies of every other sentence a task cuts or rewords (procedure).** **Artifact:** the `**Work:**` bullets of `harness-runs/task_plans/chore_writer_agents_minimal_prose/task_2_plan.md` to `task_9_plan.md`. **Traversal:** the task files in number order; in each, its `**Work:**` bullets top to bottom; under each bullet, every sentence it cuts or rewords, in the order it names them. **Decision rule:** take the whole sentence as it stands in the file before the edit, or its longest run on one line where it wraps, and run `git grep -l -F -e '<that sentence>' -- plugin cli docs scripts .claude README.md ARCHITECTURE.md` from the checkout root. Every file it prints outside the thirteen listed files is a site. A file carrying only a fragment of the sentence inside a different sentence is not reached. The first walk reached one sentence outside the thirteen files: the surface-layer location clause of `ui-tests-plan-writer.md`'s `## Read first`, carried byte for byte by `ui-tests-plan-reviewer.md`. That cut moved to Task 1 as a shared-block edit, the shared-block command entry now reaches it, and its row is 24. Re-walked after that move, the procedure reaches no sentence outside the thirteen files apart from fragments inside different sentences (`plugin/instructions/unit_loop_core.md`'s `because it usually documents or wires up`). Sentences a file outside the thirteen quotes were taken off the cut list instead: the mobile declaration sentence and the `Stopping loudly is the point.` sentences (`ARCHITECTURE.md`), and the `that omission is deliberate` sentence (`.claude/context/plugin.md`).

**Derivation entry — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger, the one standing tracked artifact under `harness-runs/` that holds rules; no standing matrix under `harness-runs/` covers `plugin/agents/`. **Traversal:** its topic headings in file order, then the one-line rules under each. **Decision rule:** a rule is reached when it names a file either command entry prints, or a section of one. No rule is reached, so no row comes from this entry.

**Closure invariant:** every path either command entry prints appears as a row below, every row is a path a derivation entry reaches, and every file either procedure reaches appears as a row.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/conventions-writer.md` | — | both command entries | `change` | Task 1 (shared blocks), Task 2 |
| 2 | `plugin/agents/conventions-reviewer.md` | — | both command entries | `change` | Task 1 (shared blocks), Task 3 |
| 3 | `plugin/agents/task-plan-writer.md` | — | both command entries | `change` | Task 1 (shared block), Task 4 |
| 4 | `plugin/agents/layer-implementer.md` | — | listed-files entry | `change` | Task 4 |
| 5 | `plugin/agents/ui-tests-plan-writer.md` | — | both command entries | `change` | Task 1 (shared block), Task 5 |
| 6 | `plugin/agents/user-review-fix-plan-writer.md` | — | listed-files entry | `change` | Task 6 |
| 7 | `plugin/agents/docs-writer.md` | — | both command entries | `change` | Task 1 (shared blocks), Task 7 |
| 8 | `plugin/agents/statistics-plan-writer.md` | — | listed-files entry | `change` | Task 7 |
| 9 | `plugin/agents/test-fix-plan-writer.md` | — | listed-files entry | `no-change` | read against the bar line by line; every line is an instruction, fact or edge case its reader acts on, so no cut is made |
| 10 | `plugin/agents/qa-tester.md` | — | both command entries | `change` | Task 1 (shared blocks), Task 8 |
| 11 | `plugin/agents/qa-tester-mobile-mcp.md` | — | both command entries | `change` | Task 1 (shared block), Task 9 |
| 12 | `plugin/agents/qa-tester-mobile-maestro.md` | — | both command entries | `change` | Task 1 (shared block) only; every other line is a rule or a sentence `ARCHITECTURE.md` quotes |
| 13 | `plugin/agents/README.txt` | — | listed-files entry | `change` | Task 9 |
| 14 | `plugin/agents/architecture-reviewer.md` (`## Read first` conventions bullet) | — | shared-block entry | `change` | Task 1 — that clause only; the rest of the file is `chore_review_agents_minimal_prose`'s |
| 15 | `plugin/agents/branch-reviewer.md` (`## Read first` conventions bullet) | — | shared-block entry | `change` | Task 1 — that clause only |
| 16 | `plugin/agents/business-parity-reviewer.md` (`## Read first` conventions bullet) | — | shared-block entry | `change` | Task 1 — that clause only |
| 17 | `plugin/agents/review-plan-reviewer.md` (`## Read first` conventions bullet) | — | shared-block entry | `change` | Task 1 — that clause only |
| 18 | `plugin/agents/skeptic-reviewer.md` (`## Read first` conventions bullet) | — | shared-block entry | `change` | Task 1 — that clause only |
| 19 | `plugin/agents/task-plan-reviewer.md` (`## Read first` conventions bullet) | — | shared-block entry | `change` | Task 1 — that clause only |
| 20 | `plugin/agents/docs-reviewer.md` (skip paragraph, wire sentence, read-the-writer paragraph) | — | shared-block entry | `change` | Task 1 — those three sentences only |
| 21 | `docs/analyze.md` | — | shared-block entry | `no-change` | carries `binds regardless of who wrote it` and `so writer and reviewer cannot disagree` only as fragments inside its own design-rationale sentences, not as a copy of either block |
| 22 | `docs/development.md` | — | shared-block entry | `no-change` | carries `which anticipates output rather than evidencing it` only inside its own gate-criterion sentence, not as a copy |
| 23 | `docs/work-report-research/qa-tester-mobile-mcp.md` | — | shared-block entry | `no-change` | a dated research record that quotes the agent file as it stood when the record was written; editing it falsifies the record |
| 24 | `plugin/agents/ui-tests-plan-reviewer.md` (`## Read first` surface-layer conventions bullet) | — | shared-block entry | `change` | Task 1 — that clause only |
