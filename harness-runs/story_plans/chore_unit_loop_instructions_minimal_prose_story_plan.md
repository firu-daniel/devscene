# Story: Bring the unit-loop and run-state instruction files to the minimal-prose bar

## Context

This branch revises nine files under `plugin/instructions/` against `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader that counts is the agent that runs the file: a sentence stays only if that agent would do something different without it. All nine files change.

Three kinds of text leave them. Notes for whoever edits the harness (who cites a section, which parser reads a template, how to add a table row) and descriptions of how a feature works move to a new developer document, `docs/instruction-files.md`, or are dropped where `docs/` already states them. Arguments for a rule that nobody acts on are deleted. Rules carried by an argument are restated as direct instructions.

Some of the cut text is a block that other instruction files carry as their own copy. Every copy changes in the same task, so files outside the nine are edited for those blocks alone.

Constraints that bind every task: behaviour does not change; every heading another file cites stays byte-identical, even where nothing is left under it; every literal another file reads or quotes stays byte-identical. A maintainer sentence that a developer document quotes moves to `docs/` word for word, and the quotation is re-pointed. A copy elsewhere, a test or a comment is never a reason to keep a sentence. Each task file names the agent that needs each passage it keeps on purpose.

**Ship order.** The notes are written to `docs/` first and the tests that parse a citer list are re-pointed next, so nothing is lost and the suite passes after every commit. That puts two `general` tasks and one `cli` task ahead of the `plugin` tasks, and a `cli` and a `general` task close the branch.

**Top risks:** a route or an edge case could be lost with a long paragraph, most likely in the loop's steps or the pause protocol; Tasks 8, 13 and 14 list what must survive and end on a comparison with the old text. A literal that a parser reads could change; Tasks 9 and 12 name the fixed cells and templates. A shared block could end up different in one copy; Tasks 4, 7 and 15 name every copy and end on a search for the old wording.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_unit_loop_instructions_minimal_prose/task_<K>_plan.md`.

1. [x] **Task 1** — Create `docs/instruction-files.md` with the citer rosters and the mode-contract notes _(layer: general)_ _(points: 20)_
2. [x] **Task 2** — Add the loop, ledger, pause, resolution and dispatch notes to `docs/instruction-files.md` _(layer: general)_ _(points: 20)_
3. [x] **Task 3** — Read the two tested citer rosters from `docs/instruction-files.md` _(layer: cli)_ _(points: 10)_
4. [x] **Task 4** — Cut the sentences several instruction files carry as their own copy _(layer: plugin)_ _(points: 20)_
5. [x] **Task 5** — Bring the return contract, run reports, main-checkout fallback and probe route to the bar _(layer: plugin)_ _(points: 15)_
6. [x] **Task 6** — Reduce `mode_contract.md` to what an orchestrator resolves by _(layer: plugin)_ _(points: 20)_
7. [ ] **Task 7** — Bring the unit loop's opening, bindings and routing to the bar, with their copies _(layer: plugin)_ _(points: 20)_
8. [ ] **Task 8** — Bring the unit loop's steps, review step and dispositioned outcome to the bar _(layer: plugin)_ _(points: 20)_
9. [ ] **Task 9** — Bring the test-run rule and the substitution table to the bar _(layer: plugin)_ _(points: 20)_
10. [ ] **Task 10** — State the dispatch boundary and the `context_notes:` form as rules _(layer: plugin)_ _(points: 15)_
11. [ ] **Task 11** — State the dispatch record, its commit and its disclosure as rules _(layer: plugin)_ _(points: 15)_
12. [ ] **Task 12** — Bring the ledger's opening, outcomes and templates to the bar _(layer: plugin)_ _(points: 20)_
13. [ ] **Task 13** — Bring ledger creation, flips, resume and the completion check to the bar _(layer: plugin)_ _(points: 20)_
14. [ ] **Task 14** — Bring the pause and self-pause protocol to the bar _(layer: plugin)_ _(points: 20)_
15. [ ] **Task 15** — Bring the clarification digest to the bar, with its sibling modules' copies _(layer: plugin)_ _(points: 20)_
16. [ ] **Task 16** — Update two tests that name text the plugin files no longer carry _(layer: cli)_ _(points: 5)_
17. [ ] **Task 17** — Point the developer documents and the typo check at the moved notes _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Revise the unit-loop and run-state instruction files under `plugin/instructions/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files"*, bounded by its `## Decided` list of nine files and by *"when it does, it makes the same change in every file that carries a copy, wherever that file is"*.

**Derivation entry D1 — the listed files (command).** Re-run verbatim from the checkout root: `git ls-files plugin/instructions/unit_loop_core.md plugin/instructions/autonomous_pause_and_ledger.md plugin/instructions/dispatch_discipline_instructions.md plugin/instructions/mode_contract.md plugin/instructions/clarification_digest_instructions.md plugin/instructions/agent_return_contract.md plugin/instructions/run_reports.md plugin/instructions/main_repo_resolution.md plugin/instructions/probe_route.md`

**Derivation entry D2 — copies of the shared sentences this branch changes (command).** Re-run verbatim from the checkout root, against the branch's base commit: `git grep -l -F -e 'points and never restates' -e 'A citer points' -e 'otherwise inert' -e 'a copy creates a second owner' -e 'never from the immediate citing file' -e 'rather than repo-relative, because the main checkout' -e 'The run-copy root this run executes in' -e 'owns the mechanism and the full vocabulary' -e 'second activation point' -e 'bullet list is edited to add it' -e 'absolute write, repo-relative commit' -e 'Phase D re-runnable region' -e 'resolves as the **Placeholder resolution.** note below states' -e 'the configured names travel through this' -e 'This file supplies no mode-specific values' -e '-conflict generators' -- plugin cli docs scripts devscene-flow-host devscene-run-report .claude README.md ARCHITECTURE.md`

**Derivation entry D3 — what parses, quotes or describes the moved text (command).** Re-run verbatim from the checkout root, against the branch's base commit: `git grep -l -F -e 'Who may cite this' -e 'named above may activate it' -e 'Sanctioned cross-fork anchors' -e 'Which files use this' -e 'returns hits only under' -e 'mode_contract.md|Ein' -e 'git grep -Ein' -e 'activation' -e 're-flipping an already-' -- plugin cli/test scripts docs/analyze.md docs/development.md docs/sandbox-verification.md docs/structured-agent-returns.md .claude`

**Derivation entry D4 — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger. **Traversal:** its topic headings in file order, then the rules under each. **Decision rule:** a rule is reached when it names a file D1 prints. No rule is reached, so no row comes from this entry.

**Closure invariant:** every path a derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/unit_loop_core.md` | — | D1, D2, D3 | `change` | Tasks 4, 7, 8, 9 |
| 2 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | D1, D3 | `change` | Tasks 12, 13, 14 |
| 3 | `plugin/instructions/dispatch_discipline_instructions.md` | — | D1, D2, D3 | `change` | Tasks 4, 10, 11 |
| 4 | `plugin/instructions/mode_contract.md` | — | D1, D2, D3 | `change` | Task 6 |
| 5 | `plugin/instructions/clarification_digest_instructions.md` | — | D1, D2, D3 | `change` | Tasks 4, 15 |
| 6 | `plugin/instructions/agent_return_contract.md` | — | D1, D2, D3 | `change` | Tasks 4, 5 |
| 7 | `plugin/instructions/run_reports.md` | — | D1, D2, D3 | `change` | Tasks 4, 5 |
| 8 | `plugin/instructions/main_repo_resolution.md` | — | D1, D2, D3 | `change` | Tasks 4, 5 |
| 9 | `plugin/instructions/probe_route.md` | — | D1, D2, D3 | `change` | Tasks 4, 5 |
| 10 | `plugin/instructions/improvement_observations_instructions.md` | — | D2, D3 | `change` | Tasks 4, 15 — shared blocks only, the conflict argument and the write-mechanics paragraph among them (Task 15) |
| 11 | `plugin/instructions/docs_phase_instructions.md` | — | D2, D3 | `change` | Tasks 4, 15 — shared blocks only |
| 12 | `plugin/instructions/untrusted_input.md` | — | D2, D3 | `change` | Task 4 — shared sentences only; its roster stays, as another branch's file |
| 13 | `plugin/instructions/finding_grades.md` | — | D2, D3 | `change` | Task 4 — the roster's closing sentence only |
| 14 | `plugin/instructions/plan_review_rounds.md` | — | D2, D3 | `change` | Task 4 — the roster's closing sentence only |
| 15 | `plugin/instructions/prompt_injection_screen.md` | — | D2, D3 | `change` | Task 4 — the roster's closing sentence only |
| 16 | `plugin/instructions/review_files.md` | — | D2, D3 | `change` | Task 4 — the roster's closing sentence only |
| 17 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | D2 | `change` | Task 4 — the paragraph above the binding table; Task 7 — one sentence of the opening blockquote |
| 18 | `plugin/instructions/task_plan_writing_instructions_core.md` | — | D2 | `change` | Task 4 — the paragraph above the binding table; Task 7 — one sentence of the opening blockquote |
| 19 | `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` | — | D2 | `change` | Task 4 — the paragraph above the binding table; Task 7 — one sentence of the opening blockquote |
| 20 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | D2 | `change` | Task 4 — the paragraph above the binding table; Task 7 — one sentence of the opening blockquote, and the `<layer_names>` row, which is deleted |
| 21 | `plugin/commands/analyze.md` | — | D2, D3 | `change` | Task 7 — the `<layer_names>` row; Task 11 — the clause that names the activation list |
| 22 | `cli/test/agent-return-schemas.test.mjs` | — | D3 | `change` | Task 3 |
| 23 | `cli/test/main-repo-resolution-corpus.test.mjs` | — | D3 | `change` | Task 3 |
| 24 | `cli/test/review-files-corpus.test.mjs` | — | D3 | `change` | Task 16 |
| 25 | `cli/test/untrusted-input-corpus.test.mjs` | — | D3 | `no-change` | it reads the roster in `untrusted_input.md`, which stays |
| 26 | `scripts/check-typos.sh` | — | D3 | `change` | Task 17 |
| 27 | `docs/structured-agent-returns.md` | — | D3 | `change` | Task 17 |
| 28 | `docs/analyze.md` | — | D3 | `change` | Task 17 |
| 29 | `docs/development.md` | — | D3 | `change` | Task 17 |
| 30 | `docs/sandbox-verification.md` | — | D3 | `no-change` | a dated measurement record; the heading it cites stays |
| 31 | `docs/work-report-research/layer-implementer.md` | — | D2 | `no-change` | a dated research record that quotes the corpus as it stood |
| 32 | `docs/work-report-research/test-fix-plan-writer.md` | — | D2 | `no-change` | a dated research record that quotes the corpus as it stood |
| 33 | `.claude/context/plugin.md` | — | D3 | `no-change` | a conventions document, never a plan target; what this branch makes stale in it is raised in `corpus_staleness` and quoted under **Owed after the merge** |
| 34 | `.claude/review-sweep.md` | — | D3 | `no-change` | written by `/devscene:analyze sweep`; its **Repo-rooted plugin path in a contract** exemption quotes a sentence Task 6 moves, so the next sweep drops it |
| 35 | `cli/test/flow-walker-resume.test.mjs` | — | D3 | `change` | Task 16 — the comment that quotes §1.6's **Idempotency** sentence |
| 36 | `plugin/instructions/plan_orchestration_instructions.md` | — | D2 | `change` | Task 7 — the `<layer_names>` row only |
| 37 | `plugin/commands/branch-start-plan.md` | — | D2 | `change` | Task 7 — the `<layer_names>` row only |
| 38 | `cli/templates/state-dir/dispatch_additions/README.md` | — | D2 | `no-change` | it tells a person why the files are per branch; no agent runs it, and it is a home for the argument the instruction files drop |
| 39 | `cli/templates/state-dir/improvement_observations/README.md` | — | D2 | `no-change` | as row 38 |
| 40 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | D2 | `no-change` | its sentence on the conflict risk explains the flow to a person, in words of its own |

**Kept undecided, for a person to settle.** The `<state_dir>` row's sentence *"It is never dot-named: no path segment of it may begin with a dot."* is carried by many plugin files, and the configuration check already refuses such a value. The action that may depend on it: an agent that picks a state directory itself when the key is missing or looks wrong. `.claude/context/plugin.md` → `## A worked example` also quotes the row as a literal. It stays in every copy.

**Owed after the merge, by hand.** These rules now live in `docs/instruction-files.md` and belong in `.claude/context/plugin.md`, in place of its statements that a module lists its own citers:

- *"A shared module is pointed at and never restated. `docs/instruction-files.md` → `## 1. Who cites each shared module` lists the documents that may point at it, for each module listed there; a new citer joins that list. An edit that rewords or moves a heading updates every listed document in the same change."*
- *"The fork-to-fork citations kept are enumerated in `docs/instruction-files.md` → `## 2. The mode contract`. A citation outside its classes is a Must Fix."*
- *"Mint a binding only where the core cannot state the behaviour mode-free, or where the value is a mode-specific literal. A core holds no reader-naming escalation phrase, no slash-command name, no absolute machine path and no step any mode deletes."*
