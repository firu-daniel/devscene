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
  - **Check 11.** Note that `SETUP_FUNCTIONS` now binds the five screen functions.
  - **Check 10.** Add a sentence naming `PROMPT_SOURCE_DOCUMENTS`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, the real `task_setup` and `task_plan_writing` graphs included.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_planning_entry.py` passes.
- `grep -n "dispatches no agent" devscene-flow-host/README.md` finds nothing.
