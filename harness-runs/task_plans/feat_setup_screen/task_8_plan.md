### Task 8 — Widen check 10 to the screen's shared document and document the setup screen in the flow host

**Goal:** Three things. Let the harness's core-agreement check 10 accept the `screen_review` node's `promptSource`, which names the screen's shared instruction document rather than the setup flow's core. Prove that the writer-pair filter drops both screen-park origins. Bring `devscene-flow-host/README.md` up to the setup row that now dispatches.

**Depends on:**

- **Task 1.** `screen_review`'s `promptSource` is `instructions/prompt_injection_screen.md → ## The steps → ### The reviewer's dispatch block`, and it has no `prompts`.
- **Task 2.** That heading holds one fenced block.
- **Task 3.** It provides `host/screen_calls.py` → `SCREEN_ORIGIN`, which `host/planning_entry.py` now imports.
- **Task 7.** Its halt park is written as `Raised by: prompt-injection-reviewer (prompt-injection screen) (script-driven planning)`, while a script-written screen park carries the origin with no suffix.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_planning_entry.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] **`core_agreement.py`.**
  - Add `PROMPT_SOURCE_DOCUMENTS: Final[Mapping[str, tuple[str, ...]]]`, mapping `"task_setup"` to `("plugin/instructions/prompt_injection_screen.md",)`. These are the shared modules a flow's dispatch nodes may cut their prompt from besides the flow core.
  - Check 10 accepts a `promptSource` whose document is the flow's core **or** one of its listed documents, and otherwise reports as today. The block-count rule is unchanged.
  - Rewrite the docstring's check-10 line to say so.
  - CORE_FOR_FLOW, check 15 and the `_FUNCTION_TABLES` rows are unchanged: `SETUP_FUNCTIONS` already carries the screen functions (Task 5).
- [ ] **`test_core_agreement.py`.** Add planted cases asserting the exact violation text:
  - a `task_setup` dispatch node naming a document neither in the core nor in the list is the `'<doc>' is not <core>` finding;
  - one naming the listed document is no finding;
  - one naming it with a heading of two blocks is the block-count finding.

  The existing real-graph case must report no finding for the real `task_setup` graph.
- [ ] **`test_planning_entry.py`.** Add a case: answered pairs raised by `prompt-injection-reviewer (prompt-injection screen)`, by the same origin followed by ` (script-driven planning)`, and by `task_setup screen_plan (script-driven planning)` are all dropped from the writer pairs, while a writer-raised pair is kept. Expected literals are written from the origins above.
- [ ] **`devscene-flow-host/README.md`.**
  - **The run driver.**
    - Replace *"and it dispatches no agent"* with: the setup row dispatches `prompt-injection-reviewer` through `ClaudeExecutor`, one per file the screen lists.
    - Add the screen's nodes and the `<screen_park>` entry and exit rule.
    - Add that its `SAFE` pairs are appended under `P0` and committed, and that a passed edit is committed and pushed.
  - **The module list.** Add `host/screen_calls.py`, `host/screen_functions.py`, `host/screen_dispatch.py`, `host/screen_record.py` and `records/worktree_status.py`, one clause each.
  - **Check 11.** Note that `SETUP_FUNCTIONS` now binds the six screen functions.
  - **Check 10.** Add a sentence naming `PROMPT_SOURCE_DOCUMENTS`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, the real `task_setup` and `task_plan_writing` graphs included.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_entry.py` passes.
- `grep -n "dispatches no agent" devscene-flow-host/README.md` finds nothing.

**Deviations from plan:**

- The block-count finding now names the document the blocks were read from (`in {document}`) rather than always the flow core. For a core-sourced node it is the same string, so the existing planning-graph case is unchanged. For `screen_review`, naming the setup core would have pointed the reader at a file that has no such heading.
- `test_core_agreement.py` → `test_a_setup_function_the_setup_table_does_not_hold_is_found` was already failing at HEAD. It replaced the setup graph's whole `vocabulary.functions` with one name, so the six screen functions Task 1 added failed GraphScene's vocabulary check in `load_graph`. It now renames only `check_task_prompt`'s declared entry and keeps its expected violation literal.
- `test_core_agreement.py` also has two cases beyond the three the plan named. `test_the_setup_flow_lists_the_screen_document` pins `PROMPT_SOURCE_DOCUMENTS` and the graph's `screen_review` source. `test_another_flows_listed_document_is_found` checks that the list applies per flow: a planning node naming the screen document is still a finding. `_plant` now takes extra documents to copy.
- The README's `## The layers` table also lists the five new modules' symbols, next to the run-driver module list the plan named. The `<ask>` park sentence in **The run driver.** now says `task_setup <N>` rather than only `task_setup check_task_prompt`, because every setup function node now parks there.
