## Goal

Revise the planning instruction files under `plugin/instructions/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`): cut every line no named reader needs, and restate as a direct instruction any rule that is carried by its argument.

The bar only binds text a change writes, so prose that predates it has never been checked against it. Files already in good shape stay as they are: a file left unchanged is a valid outcome, and no cut is made just to show progress.

## Decided

- The instruction corpus is revised in four branches. This one covers: `plan_orchestration_instructions.md`, `plan_orchestration_instructions_core.md`, `plan_orchestration_instructions_autonomous.md`, `plan_orchestration_instructions_semi_autonomous.md`, `task_plan_writing_instructions_core.md`, `task_plan_writing_instructions_autonomous.md`, `task_plan_writing_instructions_semi_autonomous.md`, `task_plan_implementation_instructions.md` and `plan_review_rounds.md`.
- A block of text that several files carry as their own copy is not a literal another file quotes. This branch may cut or reword such a block, and when it does, it makes the same change in every file that carries a copy, wherever that file is: the agent files and the other instruction files included. Finding a copy in another file is a reason to change that copy too, never a reason to keep the sentence. _(2026-12-17)_
- A test that pins a phrase this branch cuts or rewords changes with that cut, in this branch. A phrase is kept only when another file quotes it as a literal, never because a test pins it. _(2026-12-17)_
- The plan names a reader for every sentence it keeps on purpose. Every shared block kept whole, and every section a task marks as not to be edited, is listed in the plan with the reader who would reach the wrong answer without each sentence it keeps. A copy in another file, a test that pins it, or "read against the bar and kept whole" with no reader named is not a reason to keep it. _(2026-12-17)_
- `chore_writer_agents_minimal_prose` kept seven shared blocks whole with no reader named, among them the `## Resolved values` lead-in and the `<repo_root>` / `<app_dir>` row. Its user review made each of them a Must Fix. _(2026-12-17)_
- The plan finds every copy and every test pin before it lists a cut. Each copy is a target of the task that makes the cut, and each pinned test gets a task in the layer that owns it. No task file tells the implementer to leave a cut out because it found a copy. _(2026-12-18)_

## Constraints

- Behaviour does not change: every instruction, fact and edge case a reader needs to act stays, reworded or not.
- Every literal another file quotes or cites stays byte-identical: wire strings, return-field names, sentinel lines, and every heading cited as `file → ## Heading`. Only the heading line is fixed. The section body under it is read against the bar and cut like any other prose, except for a literal another file quotes from it.

## Not this branch's work

- The instruction files the other three branches cover, prose in any other plugin directory, and in the conventions documents and templates outside `plugin/`. The one exception is a copy of a shared block this branch changes, as `## Decided` says.

## Done when

- The type check and the whole test suite pass.
- Every string, field name and cited heading another file quotes from the files in scope is still present in them, byte-identical.
- Every shared block this branch changes reads the same in every file that carries a copy.
- The branch's task plan names every file in scope, either with its cuts or as kept unchanged.
- The branch's task plan names, for every sentence it keeps in a shared block or in a section a task marks as not to be edited, the reader who would reach the wrong answer without it.


