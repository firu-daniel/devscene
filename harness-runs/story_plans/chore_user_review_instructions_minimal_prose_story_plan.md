# Story: Bring the user-review instruction files to the minimal-prose bar

## Context

This branch revises the seven user-review files under `plugin/instructions/` against `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader that counts is the agent that runs the file: a sentence stays only if that agent would do something different without it. All seven files change; none is kept as it is.

Three kinds of text leave them. Notes for whoever edits the harness move to `docs/instruction-files.md`, or are dropped where `docs/` already has them. Descriptions of how a feature works, and arguments for a rule, are deleted. A rule carried by its argument is restated as a direct instruction.

Some of the cut text is a block that other instruction files carry as their own copy. Every copy changes in the task that cuts the block, so instruction files outside the seven are edited, for those blocks alone. Three commands, two developer documents and one README that `init` ships are edited because they copy or describe text that changes. A copy left as it is has a named reader in the task that makes the cut.

Constraints that bind every task: behaviour does not change; every heading stays byte-identical; every literal another file quotes stays byte-identical. A copy elsewhere, a test or a comment is never a reason to keep a sentence. Each task file names the agent that needs each shared or frozen passage it keeps, and says where each maintainer note it cuts now lives.

No test changes: the search for pins found none on a phrase this branch cuts.

**Ship order.** The notes go into `docs/` first, so that nothing is lost between commits. That puts one `general` task ahead of the `plugin` tasks; a second one closes the branch. The one `cli` task corrects the shipped README just before the cut that would make it untrue.

**Top risks:** a route or an edge case could be lost with a long paragraph, most likely in the resume cases, the review round's set or the clarification reroute; Tasks 6, 8 and 13 list what must survive. A shared block could end up different in one copy; Tasks 2 to 8, 10, 12 and 13 name every copy and end on a search for the old wording. A binding could be dropped while a step still uses it; Tasks 5, 7 and 8 remove `<app_root>` from the fix-plan family only, after a search of each file.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_user_review_instructions_minimal_prose/task_<K>_plan.md`.

1. [x] **Task 1** — Add the user-review notes to `docs/instruction-files.md` _(layer: general)_ _(points: 10)_
2. [x] **Task 2** — Cut the blocks the orchestrating cores share _(layer: plugin)_ _(points: 20)_
3. [x] **Task 3** — Cut the blocks the autonomous forks share _(layer: plugin)_ _(points: 20)_
4. [x] **Task 4** — Bring the supervised fixes file to the bar, with its sibling files' copies _(layer: plugin)_ _(points: 20)_
5. [x] **Task 5** — Bring the fix-plan core's opening, tables and steps 1 to 6 to the bar _(layer: plugin)_ _(points: 20)_
6. [x] **Task 6** — Bring the fix-plan core's gates, round close and convergence to the bar _(layer: plugin)_ _(points: 20)_
7. [x] **Task 7** — Bring the supervised fix-plan fork and the semi-autonomous fixes fork to the bar _(layer: plugin)_ _(points: 20)_
8. [x] **Task 8** — Bring the autonomous fix-plan fork's bindings, reroute and resume cases to the bar _(layer: plugin)_ _(points: 20)_
9. [x] **Task 9** — Bring the autonomous fix-plan fork's commits, ledger and safety steps to the bar _(layer: plugin)_ _(points: 20)_
10. [x] **Task 10** — Bring the fixes core's opening, tables and setup to the bar _(layer: plugin)_ _(points: 20)_
11. [x] **Task 16** — State in the shipped UI-test README why an augment is not re-graded _(layer: cli)_ _(points: 5)_
12. [x] **Task 11** — Bring the fixes core's QA and Run gates phases to the bar _(layer: plugin)_ _(points: 15)_
13. [x] **Task 12** — Bring the fixes core's closing phase and stop lists to the bar _(layer: plugin)_ _(points: 15)_
14. [x] **Task 13** — Bring the autonomous fixes fork's bindings and reroute to the bar _(layer: plugin)_ _(points: 20)_
15. [x] **Task 14** — Bring the autonomous fixes fork's ledger and Phase D overrides to the bar _(layer: plugin)_ _(points: 15)_
16. [x] **Task 15** — Correct the developer documents that describe the changed text _(layer: general)_ _(points: 5)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Revise the user-review instruction files under `plugin/instructions/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files"*, bounded by its `## Decided` list of seven files and by *"when it does, it makes the same change in every file that carries a copy, wherever that file is"*.

**Derivation entry D1 — the listed files (command).** Re-run verbatim from the checkout root: `git ls-files 'plugin/instructions/user_review_fix*'`

**Derivation entry D2 — copies of the shared text this branch changes (command).** Re-run verbatim from the checkout root, against the branch's base commit: `git grep -l -F -e 'then the Run gates phase, which runs the whole-tree type check' -e 'A gated directory that is absent' -e 'and that ordering rule itself' -e 'the one ordering this phase adds' -e 'which is a normal outcome' -e 'This loop has no phases, so it has exactly one write point' -e 'Whether the flow stops at the hand-off or falls through' -e 'Do NOT add anything to a dispatch prompt beyond' -e 'above rebase every' -e 'there is no autonomous extension past that point' -e 'A no-commit return does nothing beyond' -e 'refuse to commit or push to, and the branches the hard boundary' -e 'the file-based channel is the headless behavior only' -e 'The watcher detects' -e 'The watcher classifies' -e 'On a main-repo run that is the main checkout' -e 'because the implementers this' -e 'always belongs to the committing role' -e 'NOT the shared core' -e 'Guard it on the full list being' -e 'The index carries the Context paragraph' -e 'files upfront' -e 'is your own count of the blocks' -e 'are **not** under it — they are plugin assets' -e 'Take any other package script' -e 'routing is an index-only operation' -e 'exactly as a supervised flow does' -e 'this core supplies no default' -e 'an unresolved one means you have not read it' -e 'That section states the facts the hand-off carries' -e 'hat loop continues past it' -e 'in this same session, which is what distinguishes' -e 'loses them at PR time' -e 'cap halt is a plain report' -e 'plays the role of' -e 'in the paths below; the commit' -e 'skipping an absent path with a warning' -e 'the writer reports no parity exclusions' -e 'inside its run copy' -e 'per-finding pointers + ' -e 'because that copy is the one the unattended permission profile runs' -- plugin cli docs scripts devscene-flow-host devscene-run-report .claude README.md ARCHITECTURE.md`

**Derivation entry D3 — what quotes or describes the changed text (command).** Re-run verbatim from the checkout root, against the branch's base commit: `git grep -l -F -e '## Override A' -e 'Override 2(a)' -e 'its prohibitions list' -e 'both forks' -e 'Step 4 is cited from' -e 'opens by citing it' -e 'each opening on a blockquote' -e 'states why. The tester agent' -- plugin docs .claude cli/test cli/templates scripts ':!docs/*-research/*'`

**Derivation entry D4 — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger. **Traversal:** its topic headings in file order, then the rules under each. **Decision rule:** a rule is reached when it names a file D1 prints. No rule is reached, so no row comes from this entry.

**Closure invariant:** every path a derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/user_review_fix_plan_writing_instructions.md` | — | D1, D2 | `change` | Tasks 2, 4, 7 |
| 2 | `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` | — | D1, D2, D3 | `change` | Tasks 2, 5, 6 |
| 3 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | D1, D2, D3 | `change` | Tasks 2, 3, 8, 9 |
| 4 | `plugin/instructions/user_review_fixes_instructions.md` | — | D1, D2 | `change` | Task 4 |
| 5 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | D1, D2 | `change` | Tasks 2, 10, 11, 12 |
| 6 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | D1, D2, D3 | `change` | Tasks 3, 13, 14 |
| 7 | `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md` | — | D1, D2 | `change` | Tasks 4, 7 |
| 8 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | D2 | `change` | Tasks 2, 10, 12 — shared blocks only; the cap-halt sentence stays, its reader named in Task 10 |
| 9 | `plugin/instructions/task_plan_writing_instructions_core.md` | — | D2 | `change` | Tasks 2, 5, 6 — shared blocks only; the cap-halt sentence stays, its reader named in Task 10 |
| 10 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | D2 | `change` | Tasks 2, 3 — shared sentences only; the reason for naming the main checkout's wrapper stays, its reader named in Task 8 |
| 11 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | D2, D3 | `change` | Tasks 3, 13 — shared blocks only; the `$REPO_ROOT` clause stays, its reader named in Task 8 |
| 12 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | D2, D3 | `change` | Tasks 2, 3, 8 — shared sentences only; the staging list stays, its reader named in Task 9 |
| 13 | `plugin/instructions/plan_orchestration_instructions.md` | — | D2 | `change` | Task 4 — the opening blockquote only |
| 14 | `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` | — | D2 | `change` | Tasks 4, 7 — the `<repo_root>` and `<ask>` binding rows only |
| 15 | `plugin/instructions/code_review_fixes_instructions.md` | — | D2 | `change` | Task 4 — shared blocks only |
| 16 | `plugin/instructions/code_review_instructions.md` | — | D2 | `change` | Task 4 — the gate-run item only |
| 17 | `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | D3 | `change` | Tasks 3, 8 — the clauses that describe changed text |
| 18 | `plugin/commands/branch-start-plan-autonomous.md` | — | D3 | `change` | Task 3 — the clause that describes `## Override A` |
| 19 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | D3 | `no-change` | it cites the `Override 2(a)` label, which stays |
| 20 | `plugin/instructions/prompt_injection_screen.md` | — | D3 | `no-change` | as row 19 |
| 21 | `cli/templates/scripts/autonomous-watcher.sh` | `cli/templates` | D3 | `no-change` | a comment names the label, which stays |
| 22 | `scripts/autonomous-watcher.sh` | `scripts` | D3 | `no-change` | as row 21 |
| 23 | `cli/templates/scripts/prompt-injection-screen.sh` | `cli/templates` | D3 | `no-change` | as row 21 |
| 24 | `scripts/prompt-injection-screen.sh` | `scripts` | D3 | `no-change` | as row 21 |
| 25 | `docs/instruction-files.md` | — | D3 | `change` | Tasks 1, 15 |
| 26 | `docs/flow-graph-walker.md` | — | D3 | `change` | Task 15 |
| 27 | `.claude/context/plugin.md` | — | D3 | `no-change` | a conventions document, never a plan target; what this branch makes stale is quoted below and raised in `corpus_staleness` |
| 28 | `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md` | — | D2 | `change` | Tasks 7, 8 — three shared clauses only |
| 29 | `plugin/instructions/qa_test_instructions.md` | — | D2 | `change` | Task 10 — the `<scripts_dir>` row only |
| 30 | `plugin/instructions/unit_loop_core.md` | — | D2 | `change` | Task 10 — one parenthesis in the `UR-A` row |
| 31 | `plugin/commands/branch-implement-user-review-semi-autonomous.md` | — | D2 | `change` | Task 10 — one parenthesis in step 3 |
| 32 | `plugin/instructions/task_plan_implementation_instructions.md` | — | D2 | `no-change` | it names the index sections to read; its reader is named in Task 4 |
| 33 | `plugin/agents/architecture-reviewer.md` | — | D2 | `no-change` | the reviewer needs the mapping; its reader is named in Task 6 |
| 34 | `plugin/agents/business-parity-reviewer.md` | — | D2 | `no-change` | as row 33 |
| 35 | `cli/templates/state-dir/ui_test_plans/README.md` | — | D3 | `change` | Task 16 |

**Kept undecided, for a person to settle.** None. The `<state_dir>` row's sentence on dot-named directories stays in every copy, as the task prompt settles.

**Owed after the merge, by hand, in `.claude/context/plugin.md` → `## Naming`.** The bullet on supervised item-loop files says they open on a blockquote saying they are not cores. Replace it with: *"A supervised item-loop flow carries the family name with no suffix and is not a core — `plugin/instructions/plan_orchestration_instructions.md` and `plugin/instructions/user_review_fixes_instructions.md`. Never bind either as a core (`plugin/instructions/mode_contract.md` → `## Which files use this`)."*
