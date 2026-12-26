# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_26_plan.md` — the cut screen document gains a line none of its remaining readers acts on**
   The second Work bullet adds a line under `## The steps` of `plugin/instructions/prompt_injection_screen.md`, saying that the reviewer's block is the whole prompt and that nothing is added to it. After Tasks 22, 24, 25 and 26 no session dispatches `prompt-injection-reviewer`. The prompt is built in code: `devscene-flow-host/src/devscene_flow_host/host/screen_dispatch.py` → `ScreenPromptBuilder` cuts the fenced block and appends nothing, and `records/prompt_blocks.py` → `read_prompt_blocks` reads only the fence. A session started through `flow-walker.sh` already gets the same rule from `plugin/instructions/terminal_walk.md` → `## The actions` ("byte for byte, with nothing added"). What is left for a reader of the document is `## Edit and resume` and `## No override`. The two headings above the block have to stay for the graphs' `promptSource`, but `read_prompt_blocks` needs no text between them.
   **Raised against:** "One line under `## The steps` says that the block is the whole prompt and that nothing is added to it."
   **Must hold:** Task 26 asks for no sentence in `prompt_injection_screen.md` that changes nothing its remaining readers do. The headings `## The steps` and `### The reviewer's dispatch block` and the fenced block stay byte for byte.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 26's second Work bullet, then `plugin/instructions/prompt_injection_screen.md` gains a line saying that the block is the whole prompt and that nothing is added to it, which changes nothing its reader does.
   **Fix:** In `task_26_plan.md`, delete the sentence "One line under `## The steps` says that the block is the whole prompt and that nothing is added to it." from the second Work bullet. Say instead that no text is added between the two headings. That the block is the whole prompt is already recorded in `host/screen_dispatch.py`'s docstring, which Task 16 rewrites.

## Should Fix
- **`task_29_plan.md` — two passages of `docs/instruction-files.md` that this branch makes false are in no Work bullet.** `## 2. The mode contract` says "The three autonomous forks serve a flow typed in a terminal: its session reads the fork and runs the core", and describes family 2 alone as a core with one fork. After Task 25 the same is true of family 4. `## 10. Other notes` → `### The docs-catalog loop` says that `next:` names "`E` alone". Add both to the Work.
- **Story index, `## Scope register` row 20 — the disposition is wrong.** `cli/templates/claude/settings.autonomous.json` says that "the session of a flow typed in a terminal runs four of them", the prompt-injection screen `prompt-injection-screen.sh` among them. After this branch no session runs that script itself. Make the row `change`, owned by Task 20, or give a reason that covers this sentence.
- **`task_8_plan.md` — say what clears the `handed_over` mark.** Task 21 documents "what clears it", but Task 8 never states it. If the mark outlives the `start` that acted on it, a second call made before the new round's ledger is committed finds the older ledger's `R5o` resolved and drops what the first call noticed. State that the `start` or `resume` that acts on the mark removes it, and add a case.
- **`task_8_plan.md` — give `end_call`'s engine a default.** "`end_call` takes the engine", while its caller `commands/terminal_run.py` is changed only in Task 9. State that the default is the task engine, so that a typed task run keeps working at Task 8's own commit.
- **`task_6_plan.md` — the new park template is missing from `### Targets`.** The third Work bullet creates "a new template in `fix_plan_templates/`". Add the file under `devscene-flow-host/src/devscene_flow_host/host/fix_plan_templates/` with its name.
- **`task_1_plan.md` — the list of names that stay is short.** `tests/test_planning_files.py` also imports `PlanningFilesStore` and `planning_files_path`, and the task lets that file change only for "a private name that moved". Name both among the names `planning_files.py` keeps.

## Nice to Have
- **`task_24_plan.md`** — `devscene-flow-host/tests/core_agreement.py` also holds the graph to the core's `` `<revision_note>` is `<path>` `` sentence (`_STATED_NOTE`). Name it beside the two phrases that stay byte for byte.
- **Story index, `## Scope register`** — most rows group several sites in one `Site` cell. One row per site would make each disposition checkable on its own. Every site the three commands reach does appear in a row.
