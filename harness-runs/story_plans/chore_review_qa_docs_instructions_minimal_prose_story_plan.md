# Story: Bring the review, QA, docs and input-handling instruction files to the minimal-prose bar

## Context

This branch reads thirteen files under `plugin/instructions/` against `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader that counts is the agent that runs the file: a sentence stays only if that agent would do something different without it. `README.md` is the exception, because people read it. Twelve files change. `task_prompt_writing.md` already meets the bar and stays as it is.

Three kinds of text leave these files. Notes for whoever edits the harness move to `docs/instruction-files.md`. Descriptions of how a feature works, and arguments for a rule, are deleted, with the document that already states the fact named in the task. A rule carried by its argument becomes a direct instruction.

Some of the cut text is a block that other files carry as their own copy. Every copy changes in the task that cuts the block, so some files outside the thirteen are edited, for those blocks alone.

The branch also clears leftovers of earlier branches: the five lists of who may cite a shared module, three maintainer notes and two empty headings. Two test suites read two of those lists. They move to the new home of the lists before the lists are cut.

Constraints that bind every task: behaviour does not change; every heading another file cites stays byte-identical, and so does every literal another file quotes. A copy elsewhere, a test or a comment is never a reason to keep a sentence. Each task names the agent that needs each shared or frozen passage it keeps, and says where each note it cuts now lives.

**Ship order.** The notes and lists go into `docs/` first, so that nothing is lost between commits, which puts one `general` task ahead of the others. One `cli` task sits between two `plugin` tasks, so that no commit leaves a test reading a list that is gone. A second `general` task closes the branch.

**Top risks:** an edge case could be lost with a long paragraph, most likely in the observations file's counting and revert rules or in the screen's fail-closed step; Tasks 11, 15 and 17 list what must survive. A shared block could end up different in one copy; Tasks 5 to 8, 10, 16 and 17 name every copy and end on a search for the old wording. A list could be cut while a test still reads it; Task 3 runs before Task 4 for that reason.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`**: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/chore_review_qa_docs_instructions_minimal_prose/task_<K>_plan.md`.

1. [x] **Task 1** — Add the citer lists and maintainer notes to `docs/instruction-files.md` _(layer: general)_ _(points: 20)_
2. [x] **Task 2** — Clear the leftovers of earlier branches _(layer: plugin)_ _(points: 10)_
3. [ ] **Task 3** — Point two test suites at the moved citer lists _(layer: cli)_ _(points: 15)_
4. [ ] **Task 4** — Bring the review-file, grading and untrusted-input modules to the bar _(layer: plugin)_ _(points: 15)_
5. [ ] **Task 5** — Bring the two code-review files to the bar _(layer: plugin)_ _(points: 20)_
6. [ ] **Task 6** — Bring the supervised QA file's opening and plan step to the bar _(layer: plugin)_ _(points: 20)_
7. [ ] **Task 7** — Bring the supervised QA file's server, dispatch and result steps to the bar _(layer: plugin)_ _(points: 20)_
8. [ ] **Task 8** — Bring the docs phase file to the bar _(layer: plugin)_ _(points: 20)_
9. [ ] **Task 9** — Bring the docs-catalog loop's setup, checklist and entry steps to the bar _(layer: plugin)_ _(points: 20)_
10. [ ] **Task 10** — Bring the docs-catalog loop's pause, commit and closing sections to the bar _(layer: plugin)_ _(points: 15)_
11. [ ] **Task 11** — Bring the screen's opening and steps 0 to 2 to the bar _(layer: plugin)_ _(points: 20)_
12. [ ] **Task 12** — Bring the screen's steps 3 to 6 and its closing sections to the bar _(layer: plugin)_ _(points: 20)_
13. [ ] **Task 13** — Bring the mention reader's file to the bar _(layer: plugin)_ _(points: 10)_
14. [ ] **Task 14** — Bring the observations file's opening and logging rules to the bar _(layer: plugin)_ _(points: 20)_
15. [ ] **Task 15** — Bring the observations file's trip-wires to the bar _(layer: plugin)_ _(points: 20)_
16. [ ] **Task 16** — Bring the observations file's dispositions, findings exception and entry format to the bar _(layer: plugin)_ _(points: 20)_
17. [ ] **Task 17** — Bring the observations file's commit, resume and summary sections to the bar _(layer: plugin)_ _(points: 20)_
18. [ ] **Task 18** — Rewrite the directory README for a person browsing it _(layer: plugin)_ _(points: 10)_
19. [ ] **Task 19** — Register the moved lists' tree guards and correct one developer note _(layer: general)_ _(points: 5)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Revise the review, QA, docs and input-handling instruction files under `plugin/instructions/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files"*, bounded by its `## Decided` list of thirteen files, by *"when it does, it makes the same change in every file that carries a copy, wherever that file is"*, and by the notes, headings and lists that section names.

**Derivation entry D1 — the listed files (command).** Re-run verbatim from the checkout root: `git ls-files plugin/instructions/code_review_instructions.md plugin/instructions/code_review_fixes_instructions.md plugin/instructions/review_files.md plugin/instructions/finding_grades.md plugin/instructions/qa_test_instructions.md plugin/instructions/docs_phase_instructions.md plugin/instructions/docs_orchestration_instructions_autonomous.md plugin/instructions/prompt_injection_screen.md plugin/instructions/untrusted_input.md plugin/instructions/mention_reading.md plugin/instructions/improvement_observations_instructions.md plugin/instructions/task_prompt_writing.md plugin/instructions/README.md`

**Derivation entry D2 — copies of the shared text this branch changes (command).** Re-run verbatim from the checkout root, against the branch's base commit: `git grep -l -F -e 'including the gate wrapper' -e 'which is the same gate that decides whether' -e 'the branch work starts from and merges' -e 'matches no path' -e 'heading confirms the match' -e 'normally point' -e 'because the branch renders no interactively-testable UI' -e 'the watcher owns it' -e 'is a no-op if nothing is listening' -e 'a portless call kills' -e "another run's server answered" -e 'including a branch that moved under the wrapper' -e 'Never run it after each item' -e 'files upfront' -e "the write is this step's last act" -e 'deliberately lean' -e 'a tripwire, not a boundary' -e 'priority signal, not noise' -e "discloses that machine's layout" -e 'the tool layer carries none of' -e 'or any other variable' -- plugin cli docs scripts devscene-flow-host devscene-run-report .claude README.md ARCHITECTURE.md ':!docs/*-research/*'` The sentences Tasks 4 to 17 cut or reword were searched for in the same paths; these are the phrases of those found in a second file.

**Derivation entry D3 — what carries, quotes or describes the removed lists, headings and labels (command).** Re-run verbatim from the checkout root, against the branch's base commit: `git grep -l -F -e '## Who may cite this' -e '### Sanctioned cross-fork anchors' -e '## Activation' -e '## Tool closure' -e 'Why it runs ahead of step 5' -e 'Discarded, never consumed' -e 'the conditions restate' -e 'That file holds the rules' -e 'Never read them, check for them' -- plugin docs .claude cli/test cli/templates scripts ':!docs/*-research/*'`

**Derivation entry D4 — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger. **Traversal:** its topic headings in file order, then the rules under each. **Decision rule:** a rule is reached when it names a file D1 prints. No rule is reached, so no row comes from this entry.

**Closure invariant:** every path a derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/code_review_instructions.md` | — | D1, D2 | `change` | Task 5 |
| 2 | `plugin/instructions/code_review_fixes_instructions.md` | — | D1, D2 | `change` | Task 5 |
| 3 | `plugin/instructions/review_files.md` | — | D1, D3 | `change` | Task 4 |
| 4 | `plugin/instructions/finding_grades.md` | — | D1, D3 | `change` | Task 4 |
| 5 | `plugin/instructions/qa_test_instructions.md` | — | D1, D2, D3 | `change` | Tasks 6, 7 |
| 6 | `plugin/instructions/docs_phase_instructions.md` | — | D1, D2 | `change` | Task 8 |
| 7 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | D1, D2 | `change` | Tasks 8, 9, 10 |
| 8 | `plugin/instructions/prompt_injection_screen.md` | — | D1, D2, D3 | `change` | Tasks 11, 12 |
| 9 | `plugin/instructions/untrusted_input.md` | — | D1, D3 | `change` | Task 4 |
| 10 | `plugin/instructions/mention_reading.md` | — | D1 | `change` | Task 13 |
| 11 | `plugin/instructions/improvement_observations_instructions.md` | — | D1, D2 | `change` | Tasks 8, 14, 15, 16, 17 |
| 12 | `plugin/instructions/task_prompt_writing.md` | — | D1 | `no-change` | read whole against the bar; each section tells the agent drafting a prompt what to write, leave out, or save where, and it carries no note to a maintainer |
| 13 | `plugin/instructions/README.md` | — | D1 | `change` | Task 18 |
| 14 | `plugin/instructions/user_review_fixes_instructions.md` | — | D2 | `change` | Task 5 — shared blocks only |
| 15 | `plugin/instructions/task_plan_implementation_instructions.md` | — | D2 | `change` | Task 5 — one sentence |
| 16 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | D2, D3 | `change` | Tasks 6, 7, 8, 16 — shared sentences only; the credentials sentence D3 finds stays, its reader named in Task 7 |
| 17 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | D2 | `change` | Task 6 — the `<scripts_dir>` row; Task 8 — the `<default_branch>` row; Task 16 — one clause in the **Branch delivery** bullet |
| 18 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | D2 | `change` | Task 10 — the parenthesis in **Honoring a PAUSE.**; Task 17 — the exit list |
| 19 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | D2 | `change` | Task 6 — the `<scripts_dir>` row; Task 17 — the exit list |
| 20 | `plugin/commands/branch-start-docs-autonomous.md` | — | D2 | `change` | Task 8 — the `<docs_root>` row only |
| 21 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | D2 | `no-change` | a document for people: what the default branch is for, that the docs flow is lean, what the screen is and why repeated reports help are facts a person reads it for |
| 22 | `plugin/instructions/plan_review_rounds.md` | — | D3 | `change` | Task 2 |
| 23 | `plugin/instructions/dispatch_discipline_instructions.md` | — | D3 | `change` | Task 2 |
| 24 | `plugin/instructions/mode_contract.md` | — | D3 | `change` | Task 2 |
| 25 | `plugin/agents/qa-tester-mobile-mcp.md` | — | D3 | `change` | Task 2 |
| 26 | `plugin/commands/branch-prompt.md` | — | D3 | `change` | Task 2 |
| 27 | `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | D3 | `change` | Task 11 — one sentence that points at cut text |
| 28 | `plugin/agents/conventions-writer.md` | — | D3 | `no-change` | it quotes *"That file holds the rules"*, which stays |
| 29 | `docs/instruction-files.md` | — | D3 | `change` | Tasks 1, 19 |
| 30 | `docs/guard-verification.md` | — | D3 | `no-change` | a dated record that quotes a sentence which stays |
| 31 | `cli/test/review-files-corpus.test.mjs` | — | D3 | `change` | Task 3 |
| 32 | `cli/test/untrusted-input-corpus.test.mjs` | — | D3 | `change` | Task 3 |
| 33 | `cli/test/main-repo-resolution-corpus.test.mjs` | — | D3 | `no-change` | its dated notes already say that its own list moved |
| 34 | `.claude/context/plugin.md` | — | D3 | `no-change` | a conventions document, never a plan target; what this branch makes stale is quoted below and raised in `corpus_staleness` |
| 35 | `plugin/instructions/task_plan_writing_instructions_core.md` | — | D2 | `change` | Task 6 — the parenthesis in **No-UI short-circuit.** |
| 36 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | D2 | `change` | Task 10 — the parenthesis in **PAUSE check.** |
| 37 | `plugin/agents/architecture-reviewer.md` | — | D2 | `change` | Task 8 — one clause in each of two token rows |
| 38 | `plugin/agents/branch-reviewer.md` | — | D2 | `change` | Task 8 — as row 37 |
| 39 | `plugin/agents/business-parity-reviewer.md` | — | D2 | `change` | Task 8 — as row 37 |
| 40 | `plugin/agents/review-plan-reviewer.md` | — | D2 | `change` | Task 8 — as row 37 |
| 41 | `plugin/agents/skeptic-reviewer.md` | — | D2 | `change` | Task 8 — as row 37 |
| 42 | `plugin/agents/user-review-fix-plan-writer.md` | — | D2 | `change` | Task 5 — one clause |
| 43 | `README.md` | — | D2 | `no-change` | a document for people; it tells an adopter what the screen does not protect against |
| 44 | `docs/watcher.md` | — | D2 | `no-change` | a document for people; its script table says what the screen script is |
| 45 | `cli/templates/scripts/README.md` | — | D2 | `no-change` | a document for people; it says what each script is |
| 46 | `cli/templates/state-dir/improvement_observations/README.md` | — | D2 | `no-change` | a document for people, and the home of the reason Task 16 cuts |
| 47 | `plugin/agents/statistics-plan-writer.md` | — | D2 | `change` | Task 16 — one clause in the `<default_branch>` row |
| 48 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | D2 | `change` | Task 10 — one clause in §1.6 |

**Kept undecided, for a person to settle.** None. The `<state_dir>` row's sentence on dot-named directories stays in every copy, as the task prompt settles.

**Owed after the merge, by hand, in `.claude/context/plugin.md`.** Two bullets say that some shared modules keep their own list of citers.

- `## Cores, forks and the single-owner rule`, the bullet opening **A shared module is pointed at and never restated.** Replace it with: *"**A shared module is pointed at and never restated.** `docs/instruction-files.md` → `## 1. Who cites each shared module` lists the documents that point at it; a new citer joins that list in the same change. An edit that rewords or moves a heading updates every listed document in the same change."*
- `## Registries — a name routed to an implementation`, the bullet on section 1 of that document. Replace it with: *"`docs/instruction-files.md` → `## 1. Who cites each shared module`."*
