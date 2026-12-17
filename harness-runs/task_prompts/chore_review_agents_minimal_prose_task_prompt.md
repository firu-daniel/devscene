## Goal

Revise the reviewer agent files under `plugin/agents/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`): cut every line no named reader needs, and restate as a direct instruction any rule that is carried by its argument.

The bar only binds text a change writes, so prose that predates it has never been checked against it. Files already in good shape stay as they are: a file left unchanged is a valid outcome, and no cut is made just to show progress.

## Decided

- The agent files are revised in two branches. This one covers: `architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `skeptic-reviewer.md`, `review-plan-reviewer.md`, `task-plan-reviewer.md`, `ui-tests-plan-reviewer.md`, `layer-reviewer.md`, `docs-reviewer.md` and `prompt-injection-reviewer.md`. _(2026-12-16)_
- A block of text that several files carry as their own copy is not a literal another file quotes. This branch may cut or reword such a block, and when it does, it makes the same change in every file that carries a copy, wherever that file is, including files outside the list above. _(2026-12-17)_
- A test that pins a phrase this branch cuts or rewords changes with that cut, in this branch. A phrase is kept only when another file quotes it as a literal, never because a test pins it. _(2026-12-17)_
- A first run of this branch was discarded: its plan froze every shared block and every test-pinned phrase, and cut 1.6% of the words. _(2026-12-17)_
- In `chore_commands_minimal_prose`, the one Must Fix was a cut sentence that read like narrative but settled which of two rules wins. A sentence that resolves a clash between two rules is a rule.

## Constraints

- Behaviour does not change: every instruction, fact and edge case a reader needs to act stays, reworded or not.
- Every literal another file quotes or cites stays byte-identical: wire strings, return-field names, sentinel lines, and every heading cited as `file → ## Heading`.

## Not this branch's work

- Any other prose in the writer, implementer, conventions and QA agent files and in `plugin/agents/README.txt` (their own branch, `chore_writer_agents_minimal_prose`); the instruction files (four branches of their own); prose in any other plugin directory, and in the conventions documents and templates outside `plugin/`. The one exception is a copy of a shared block this branch changes, as `## Decided` says.

## Done when

- The type check and the whole test suite pass.
- Every string, field name and cited heading another file quotes from the files in scope is still present in them, byte-identical.
- Every shared block this branch changes reads the same in every file that carries a copy.
- The branch's task plan names every file in scope, either with its cuts or as kept unchanged.

