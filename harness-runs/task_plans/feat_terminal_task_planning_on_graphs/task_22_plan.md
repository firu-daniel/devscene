### Task 22 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` lists who cites what, and which cross-fork anchors are kept, as the plugin tasks left them.

**Depends on:** Tasks 16 to 20. After them, `plugin/instructions/task_plan_writing_instructions_autonomous.md` is no fork: it holds the session's part of a task run's planning, `## Clarification channel — file format (canonical, single source of truth)` and `## Ask-vs-assume policy`. Its Overrides are gone, and the planning core has one fork, the semi-autonomous one.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] `## 1. Who cites each shared module`: re-derive each list these files enter or leave by `git grep` for the module's name over `plugin/`, and correct it. At least `terminal_walk.md` gains the planning file, and `run_reports.md`, `plan_review_rounds.md`, `prompt_injection_screen.md` and `untrusted_input.md` lose it where the file no longer cites them. The command leaves `prompt_injection_screen.md`'s list.
- [ ] `## 2. The mode contract`: the paragraph on what the autonomous forks serve, and family 2, now a core with one fork. `### Sanctioned cross-fork anchors`: in class (i) only the fix-plan file's `## Override 2 — resumability` stays, with its reason and citers corrected; class (i-b) keeps both anchors, now held by a file that is not a fork; class (ii) counts the forks that are left.
- [ ] The notes on the ledger, the pause protocol, the screen and the improvement observations: correct each sentence that gives the session of a task run a step the flow host takes now. Leave the rest.

**Verification:**

- For each module whose list changed, the plugin files `git grep -l` finds for it are the plugin files listed.
- `git grep -in "override 2"` over `plugin docs/instruction-files.md` names only the user-review fix-plan file's section.

**Deviations from plan:**

- `prompt_injection_screen.md`'s list keeps the planning file: that file still cites the module, in its clarification-channel section. Only the command left the list.
- `git grep -l` for `untrusted_input.md` also finds `plugin/README.md`, which the list leaves out, as it did before this task. The README describes the module and points at none of its headings, and `cli/test/untrusted-input-corpus.test.mjs` fails on a listed file outside its own set.
- The `git grep -in "override 2"` check also prints the document's own sweep command under `### Sanctioned cross-fork anchors`, which names no section.
- The notes on the improvement observations needed no change: none of their sentences gives the session a step the flow host takes now.
