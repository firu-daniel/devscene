## Goal

Revise the review, QA, docs and input-handling instruction files under `plugin/instructions/` so that each one meets the minimal-prose bar the plugin sets for its own agent, command and instruction files (`## Minimal prose — every line carries a rule`): cut every line no named reader needs, and restate as a direct instruction any rule that is carried by its argument.

The bar only binds text a change writes, so prose that predates it has never been checked against it. Files already in good shape stay as they are: a file left unchanged is a valid outcome, and no cut is made just to show progress.

## Decided

- The instruction corpus is revised in four branches. This one covers: `code_review_instructions.md`, `code_review_fixes_instructions.md`, `review_files.md`, `finding_grades.md`, `qa_test_instructions.md`, `docs_phase_instructions.md`, `docs_orchestration_instructions_autonomous.md`, `prompt_injection_screen.md`, `untrusted_input.md`, `mention_reading.md`, `improvement_observations_instructions.md`, `task_prompt_writing.md` and `README.md`.
- A block of text that several files carry as their own copy is not a literal another file quotes. This branch may cut or reword such a block, and when it does, it makes the same change in every file that carries a copy, wherever that file is: the agent files and the other instruction files included. Finding a copy in another file is a reason to change that copy too, never a reason to keep the sentence. _(2026-12-17)_
- A test that pins a phrase this branch cuts or rewords changes with that cut, in this branch. A phrase is kept only when another file quotes it as a literal, never because a test pins it. _(2026-12-17)_
- The plan names a reader for every sentence it keeps on purpose. Every shared block kept whole, and every section a task marks as not to be edited, is listed in the plan with the reader who would reach the wrong answer without each sentence it keeps. A copy in another file, a test that pins it, or "read against the bar and kept whole" with no reader named is not a reason to keep it. _(2026-12-17)_
- `chore_writer_agents_minimal_prose` kept seven shared blocks whole with no reader named, among them the `## Resolved values` lead-in and the `<repo_root>` / `<app_dir>` row. Its user review made each of them a Must Fix. _(2026-12-17)_
- The plan finds every copy and every test pin before it lists a cut. Each copy is a target of the task that makes the cut, and each pinned test gets a task in the layer that owns it. No task file tells the implementer to leave a cut out because it found a copy. _(2026-12-18)_
- The search for copies covers every sentence a task cuts or rewords, not a selection of them. `chore_user_review_instructions_minimal_prose` left out three reworded sentences, and their old wording stayed in other files until a hand edit after the run. _(2026-12-19)_
- A sentence cut because another file states the same fact is cut only where that other file does state it, and the plan quotes the statement. Where no file does, the branch adds the fact to the file of the agent that acts on it. `chore_user_review_instructions_minimal_prose` cut the only statement that a revised UI test goes back to `[ ]`, and no file told the UI-test plan writer so until the skeptic review. _(2026-12-19)_
- A comment or docstring that quotes or names a phrase is not a reason to keep the phrase. The branch that cuts the phrase updates the comment. `chore_planning_instructions_minimal_prose` kept four sentences because test comments quoted them, and left two other comments quoting sentences it had deleted until its reviews found them. _(2026-12-18)_
- This branch also moves out three maintainer notes left in files that earlier branches revised, before the reader was defined: `plugin/instructions/plan_review_rounds.md` → `## Who may cite this`, `plugin/agents/qa-tester-mobile-mcp.md` → `## Tool closure — why the allowlist is `Read` only today`, and the clause in `plugin/commands/branch-prompt.md` step 4 saying which script its conditions restate. It also deletes two headings `chore_unit_loop_instructions_minimal_prose` left with nothing under them, which only dated research records still cite: `## Activation` in `plugin/instructions/dispatch_discipline_instructions.md` and `### Sanctioned cross-fork anchors` in `plugin/instructions/mode_contract.md`. The rest of those files is not read again. _(2026-12-18)_
- The lists of who may cite a shared module leave all five files that still carry one: `finding_grades.md`, `plan_review_rounds.md`, `prompt_injection_screen.md`, `review_files.md` and `untrusted_input.md`. `docs/instruction-files.md` says these five keep their own list. That describes today's state and is not a decision to keep them. _(2026-12-18)_
- The reader the bar asks for is the agent that runs the file: the sentence stays only if that agent would do something different without it. A person who edits the harness, or who wants to learn how it works, is not that reader. Any other sentence leaves the file, by whom it serves: _(2026-12-18)_
  - **Someone editing the harness**, such as who cites a section, what to update when something moves, or which tools parse a file: move it to `docs/instruction-files.md`, the document `chore_unit_loop_instructions_minimal_prose` created for these notes. A rule that belongs in `.claude/context/plugin.md` is cut too, and the plan quotes it in full as a step owed after the merge.
  - **Someone learning how a feature works:** move it to `docs/`, or delete it where `docs/` already says it.
  - **Nobody:** delete it.
- A sentence that reads like documentation but changes what the agent does stays, restated as a direct instruction. Where the plan cannot tell which kind a sentence is, it keeps the sentence and lists it with the action that may depend on it, so a person can settle it. _(2026-12-18)_
- The `<state_dir>` row's sentence that no path segment of the directory may begin with a dot stays, in every file that carries it and in both its forms. It guards an agent that meets a missing or wrong `stateDir`. The plan does not list it as undecided. _(2026-12-18)_
- `README.md` is written for people, so its reader is a person browsing the directory, not an agent. It is read against the bar with that reader. _(2026-12-18)_

## Constraints

- Behaviour does not change: every instruction, fact and edge case a reader needs to act stays, reworded or not.
- Every literal another file quotes or cites stays byte-identical: wire strings, return-field names, sentinel lines, and every heading cited as `file → ## Heading`. Only the heading line is fixed. The section body under it is read against the bar and cut like any other prose, except for a literal another file quotes from it.

## Not this branch's work

- The instruction files the other three branches cover, prose in any other plugin directory, and in the conventions documents and templates outside `plugin/`. The exceptions are a copy of a shared block this branch changes and the notes, headings and lists `## Decided` names.

## Done when

- The type check and the whole test suite pass.
- Every string, field name and cited heading another file quotes from the files in scope is still present in them, byte-identical.
- Every shared block this branch changes reads the same in every file that carries a copy.
- The branch's task plan names every file in scope, either with its cuts or as kept unchanged.
- The branch's task plan names, for every sentence it keeps in a shared block or in a section a task marks as not to be edited, the reader who would reach the wrong answer without it.
- The branch's task plan names, for every maintainer note or feature description it cuts, where that fact now lives, or that nobody needs it.


