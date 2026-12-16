## Goal

Revise the reviewer agent files under `plugin/agents/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`): cut every line no named reader needs, and restate as a direct instruction any rule that is carried by its argument.

The bar only binds text a change writes, so prose that predates it has never been checked against it. Files already in good shape stay as they are: a file left unchanged is a valid outcome, and no cut is made just to show progress. This is one of two branches over `plugin/agents/`, part of "plugin: minimal prose sweep, in build order", after `chore_commands_minimal_prose`.

## Decided

- The agent files are revised in two branches. This one covers: `architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `skeptic-reviewer.md`, `review-plan-reviewer.md`, `task-plan-reviewer.md`, `ui-tests-plan-reviewer.md`, `layer-reviewer.md`, `docs-reviewer.md` and `prompt-injection-reviewer.md`. _(2026-12-16)_
- A test that pins a phrase this branch cuts changes with the cut, unless the phrase is a literal another file quotes.

## Constraints

- Behaviour does not change: every instruction, fact and edge case a reader needs to act stays, reworded or not.
- Every literal another file quotes or cites stays byte-identical: wire strings, return-field names, sentinel lines, and every heading cited as `file → ## Heading`.

## Leads

Starting points from the research, not requirements. The planning session decides what holds.

- In `chore_commands_minimal_prose`, the one Must Fix was a cut edge case: a "Nothing else moves — …" sentence in `analyze.md` read like narrative but settled which of two rules wins. Sentences that resolve a clash between two rules are rules.
- `cli/test/minimal-prose-corpus.test.mjs` pins **Prose volume** lines in `layer-reviewer.md`, `branch-reviewer.md` and `skeptic-reviewer.md` (`PROSE_VOLUME_FILES`).
- Fifteen test suites read files under `plugin/agents/`, among them `agent-return-schemas`, `review-files-corpus`, `direct-instruction-corpus`, `prompt-injection-verdict`, `review-questions-park`, `diff-base-corpus`, and `devscene-flow-host/tests/test_review_literals.py`.
- The frontmatter `tools:` allowlist is behaviour (the agent authoring rules in the always-loaded project file); the `description:` line is what a dispatcher sees in the agent listing.
- The `chore_commands_minimal_prose` plan checked each cut with a grep of a distinctive substring over `plugin cli docs scripts devscene-flow-host devscene-run-report graphscene README.md ARCHITECTURE.md`, and no gate round failed.

## Not this branch's work

- The writer, implementer, conventions and QA agent files and `plugin/agents/README.txt` (their own branch, `chore_writer_agents_minimal_prose`); the instruction files (four branches of their own); prose in any other plugin directory, and in the conventions documents and templates outside `plugin/`.

## Done when

- The type check and the whole test suite pass.
- Every string, field name and cited heading another file quotes from the files in scope is still present in them, byte-identical.
- The branch's task plan names every file in scope, either with its cuts or as kept unchanged.

