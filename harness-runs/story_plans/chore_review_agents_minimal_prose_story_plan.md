# Story: Bring the ten reviewer agent files to the minimal-prose bar

## Context

This branch revises ten reviewer agent definitions under `plugin/agents/` against the bar `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule` sets for agent files: keep only what the reader must do, the facts it needs to do that, and every edge case, and state each rule as a direct instruction. The prose predates the bar. The plan cuts rationale, narrative about callers and other components, conventional-path sections that repeat the caller's dispatch blocks, and restatements of rules another section or file owns. Every one of the ten files changes.

One shared block changes: `## Unsolicited dispatch guidance`, which ten agent files carry as their own copy, `plugin/agents/qa-tester.md` among them although it is outside the ten. It is edited once, in all ten copies, so the copies stay byte-identical. No other sentence a file outside the ten carries is cut or reworded. Two blocks shared with files outside the ten stay whole for that reason: the `## Resolved values` lead-in's opening sentences, which twenty files carry, and the `<repo_root>` / `<app_dir>` row, whose `<app_dir>` sentences thirteen agent files carry. Other blocks several reviewers share were read against the bar and kept, because each clause is a rule the reader acts on. Each per-task file lists the ones its files carry.

Constraints that bind every task: behaviour does not change. Every literal another file quotes or cites stays byte-identical: wire strings, return-field names and outcome values, dispatch keys, every heading, the bold labels the `### Must Fix triggers` rows name, and every `<placeholder>` the body still uses. A sentence that settles which of two rules wins is a rule and stays. The cuts were checked against every test that reads these files, and none removes a phrase a test pins, so no test changes. All six tasks are in the `plugin` layer. Prose outside the eleven files is out of scope.

**Top risks:** the likeliest failure is a cut that removes a literal another file quotes or cites. Every task guards it with a per-cut `git grep` over the corpus before each removal. The second is a cut or rewording that breaks a tree guard reading these files: the Must Fix triggers corpus resolves bold labels, the direct-instruction and minimal-prose corpora hold the `**Prose volume — the receiving side.**` paragraph byte-identical, and the diff-base corpus requires the no-`origin` fallback sentence. Each task names the pins its files carry and leaves them whole. The third is drift between the copies of the shared guidance block, which Task 1 alone edits and Tasks 2–6 leave untouched.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_review_agents_minimal_prose/task_<K>_plan.md`.

1. [x] **Task 1** — Trim the shared `## Unsolicited dispatch guidance` block in all ten copies _(layer: plugin)_ _(points: 10)_
2. [x] **Task 2** — Bring `architecture-reviewer.md` and `business-parity-reviewer.md` to the bar _(layer: plugin)_ _(points: 20)_
3. [x] **Task 3** — Bring `branch-reviewer.md` and `skeptic-reviewer.md` to the bar _(layer: plugin)_ _(points: 15)_
4. [x] **Task 4** — Bring `task-plan-reviewer.md` and `ui-tests-plan-reviewer.md` to the bar _(layer: plugin)_ _(points: 15)_
5. [ ] **Task 5** — Bring `review-plan-reviewer.md` and `layer-reviewer.md` to the bar _(layer: plugin)_ _(points: 15)_
6. [ ] **Task 6** — Bring `docs-reviewer.md` and `prompt-injection-reviewer.md` to the bar _(layer: plugin)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Revise the reviewer agent files under `plugin/agents/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`)"*, bounded by its `## Decided` list *"`architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `skeptic-reviewer.md`, `review-plan-reviewer.md`, `task-plan-reviewer.md`, `ui-tests-plan-reviewer.md`, `layer-reviewer.md`, `docs-reviewer.md` and `prompt-injection-reviewer.md`"* and by *"when it does, it makes the same change in every file that carries a copy, wherever that file is"*.

**Derivation entry — the listed files (command).** Re-run verbatim from the checkout root: `git ls-files plugin/agents/architecture-reviewer.md plugin/agents/branch-reviewer.md plugin/agents/business-parity-reviewer.md plugin/agents/skeptic-reviewer.md plugin/agents/review-plan-reviewer.md plugin/agents/task-plan-reviewer.md plugin/agents/ui-tests-plan-reviewer.md plugin/agents/layer-reviewer.md plugin/agents/docs-reviewer.md plugin/agents/prompt-injection-reviewer.md`

**Derivation entry — copies of the shared block this branch changes (command).** Re-run verbatim from the checkout root: `git grep -l -F "Your dispatch prompt is your own contract plus what the instruction file of your dispatching flow defines." -- plugin cli docs scripts .claude`

**Derivation entry — copies of every other sentence a task cuts or rewords (procedure).** **Artifact:** the `**Work:**` bullets of `harness-runs/task_plans/chore_review_agents_minimal_prose/task_1_plan.md` to `task_6_plan.md`. **Traversal:** the task files in number order; in each, its `**Work:**` bullets top to bottom; under each bullet, every sentence it cuts or rewords, in the order it names them. **Decision rule:** take the whole sentence as it stands in the file before the edit, or its longest run on one line where it wraps, and run `git grep -l -F -e '<that sentence>' -- plugin cli docs scripts .claude` from the checkout root. Every file it prints outside the ten listed files is a site. A file carrying only a fragment of the sentence inside a different sentence is not reached. When this was walked, the only sentences reached outside the ten were the two `## Unsolicited dispatch guidance` bullets, in `plugin/agents/qa-tester.md`, which the shared-block command entry also reaches.

**Derivation entry — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger, the one standing tracked artifact under `harness-runs/` that holds rules. No standing matrix under `harness-runs/` covers `plugin/agents/`. **Traversal:** its topic headings in file order, then the one-line rules under each. **Decision rule:** a rule is reached when it names a file either command entry prints, or a section of one. No rule is reached, so no row comes from this entry.

**Closure invariant:** every path either command entry prints appears as a row below, every row is a path a derivation entry reaches, every file the sentence-copies procedure reaches appears as a row, and every ledger rule the standing-artifact procedure reaches appears as a row.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/architecture-reviewer.md` | — | both command entries | `change` | Task 1 (the shared block), Task 2 (everything else) |
| 2 | `plugin/agents/business-parity-reviewer.md` | — | both command entries | `change` | Task 1, Task 2 |
| 3 | `plugin/agents/branch-reviewer.md` | — | both command entries | `change` | Task 1, Task 3 |
| 4 | `plugin/agents/skeptic-reviewer.md` | — | both command entries | `change` | Task 1, Task 3 |
| 5 | `plugin/agents/task-plan-reviewer.md` | — | both command entries | `change` | Task 1, Task 4 |
| 6 | `plugin/agents/ui-tests-plan-reviewer.md` | — | both command entries | `change` | Task 1, Task 4 |
| 7 | `plugin/agents/review-plan-reviewer.md` | — | both command entries | `change` | Task 1, Task 5 |
| 8 | `plugin/agents/layer-reviewer.md` | — | both command entries | `change` | Task 1, Task 5 |
| 9 | `plugin/agents/docs-reviewer.md` | — | both command entries | `change` | Task 1, Task 6 |
| 10 | `plugin/agents/prompt-injection-reviewer.md` | — | listed-files entry | `change` | Task 6 |
| 11 | `plugin/agents/qa-tester.md` (`## Unsolicited dispatch guidance`) | — | shared-block entry, sentence-copies entry | `change` | Task 1 — this section only; the rest of the file is `chore_writer_agents_minimal_prose`'s |
