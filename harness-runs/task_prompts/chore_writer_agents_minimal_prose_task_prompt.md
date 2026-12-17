## Goal

Revise the writer, implementer, conventions and QA agent files under `plugin/agents/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`): cut every line no named reader needs, and restate as a direct instruction any rule that is carried by its argument.

The bar only binds text a change writes, so prose that predates it has never been checked against it. Files already in good shape stay as they are: a file left unchanged is a valid outcome, and no cut is made just to show progress. The maintainer re-runs `/devscene:analyze` over this repository once this branch merges, so the conventions writer and reviewer this branch revises are the ones that re-run dispatches.

## Decided

- The agent files are revised in two branches. This one covers: `conventions-writer.md`, `conventions-reviewer.md`, `task-plan-writer.md`, `layer-implementer.md`, `ui-tests-plan-writer.md`, `user-review-fix-plan-writer.md`, `docs-writer.md`, `test-fix-plan-writer.md`, `statistics-plan-writer.md`, `qa-tester.md`, `qa-tester-mobile-mcp.md`, `qa-tester-mobile-maestro.md` and `README.txt`. _(2026-12-16)_
- The section `## Minimal prose — every line carries a rule` is the bar itself, not prose under review: it stays byte-identical in `layer-implementer.md`, `conventions-writer.md`, `conventions-reviewer.md` and `commands/analyze.md`. _(2026-12-16)_
- A block of text that several files carry as their own copy is not a literal another file quotes. This branch may cut or reword such a block, and when it does, it makes the same change in every file that carries a copy, wherever that file is: the reviewer agent files, the instruction files and the samples included. Finding a copy in another file is a reason to change that copy too, never a reason to keep the sentence. _(2026-12-17)_
- A test that pins a phrase this branch cuts or rewords changes with that cut, in this branch. A phrase is kept only when another file quotes it as a literal, never because a test pins it. _(2026-12-17)_
- `chore_review_agents_minimal_prose` left whole every block it shared with a file outside its list, among them the `## Resolved values` lead-in and the `<repo_root>` / `<app_dir>` row, and planned no cut a test pins, so no test changed. It cut 6% of the words. Those blocks are this branch's to read against the bar. _(2026-12-17)_
- In `chore_commands_minimal_prose`, the one Must Fix was a cut sentence that read like narrative but settled which of two rules wins. A sentence that resolves a clash between two rules is a rule.

## Constraints

- Behaviour does not change: every instruction, fact and edge case a reader needs to act stays, reworded or not.
- Every literal another file quotes or cites stays byte-identical: wire strings, return-field names, sentinel lines, and every heading cited as `file → ## Heading`.

## Not this branch's work

- Any other prose in the ten reviewer agent files (merged in `chore_review_agents_minimal_prose`); the instruction files (four branches of their own); prose in any other plugin directory, and in the conventions documents and templates outside `plugin/`. The one exception is a copy of a shared block this branch changes, as `## Decided` says.

## Done when

- The type check and the whole test suite pass.
- Every string, field name and cited heading another file quotes from the files in scope is still present in them, byte-identical.
- Every shared block this branch changes reads the same in every file that carries a copy.
- The branch's task plan names every file in scope, either with its cuts or as kept unchanged.

