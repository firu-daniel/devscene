### 3. A task prompt edited while the last implementer is out reaches the reviews unscreened

**File:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (`_run_table`) — "return _hand_off(drive, consumed, entry)"
**Class:** Wrong behaviour
**Failure:** If the user edits the task prompt while the last task's implementer is out, then the next call prints `action: done` with the edit neither screened nor committed, and the session starts the reviews over it.

`require_screened_prompt` is asked only when a prompt is built (`host/terminal_loop.py` → `TerminalLoop.screened`). After the last task no prompt is built: the call commits the task, ticks `A` and hands off. For every earlier task the same edit is screened, because the next implementer's prompt follows.

The task prompt requires that an edit of it "is still screened first and then treated as today", and `docs/cli.md` promises that the edit "is screened before the next agent starts, and committed alone". The next agent here is a branch reviewer. The reviews read the task prompt, and the first review fix's commit takes every changed file, the unscreened prompt included. That last step was read from `ucl_stage_set` and `plugin/instructions/plan_orchestration_instructions_autonomous.md`, not run.

**Confirmed by a probe.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<probe>.py` drove the planted run of `tests/test_terminal_implementation_users_changes.py`, with the prompt edited while the second of two implementers was out. The run ended at `done`, next entry `A2g`. Only the two implementers had been started, no screen commit was made, and `git status` still showed the prompt modified. With the fix below patched in, the screen's reviewer went out after the tick of `A`, the edit was committed alone, and the drive then handed off at `A2g`.

**Fix:** ask once more before a terminal drive hands off, when a row ran in this pass over the table. `_run_rows` already answers `PromptEdited` with the setup row and the table again. A pass in which no row ran follows a setup row, which has screened the prompt, so it needs no check.

1. In `engine_run.py`, import `require_screened_prompt` beside `PromptEdited`, and in `_run_table` replace

   ```python
       if request.terminal is not None:
           return _hand_off(drive, consumed, entry)
   ```

   with

   ```python
       if request.terminal is not None:
           if request.row_ran:
               await asyncio.to_thread(require_screened_prompt, worktree, state_dir, branch)
           return _hand_off(drive, consumed, entry)
   ```

2. In the module docstring, in the item that opens "`PromptEdited` out of either table row is narrated", replace "out of either table row" with "out of either table row, or out of `require_screened_prompt` before the hand-off of a pass that ran a row,".

3. In `devscene-flow-host/README.md`, in the bullet **An edited task prompt.**, add after "No agent goes out while the prompt on disk is not one the ledger's `- screened:` lines hold.": "The same check comes before the hand-off after the last task, so the session's reviews never start over an unscreened edit."

4. In `devscene-flow-host/tests/test_engine_run.py`, add this case after `test_a_prompt_edited_while_the_implementer_is_out_is_screened_before_the_next_task`:

   ```python
   def test_a_prompt_edited_while_the_last_implementer_is_out_is_screened_before_the_hand_off(
       task_run: _TaskRun,
   ) -> None:
       task_run.at_the_first_task()
       task_run.implemented()
       assert task_run.call() == ["implement"]
       task_run.implemented()
       task_run.write(_PROMPT, "# Task prompt, edited\n")
       assert task_run.call() == ["screen_review"]
       assert _PROMPT_CHANGED in task_run.log
       assert _FLIPPED_A in task_run.subjects()

       task_run.is_screened()
       assert task_run.call() == EngineOutcome("handed_off", next_entry="A2g")
       assert git(task_run.root, "show", f"HEAD:{_PROMPT}") == "# Task prompt, edited\n"
   ```

   In that file's docstring, after "is screened once its task is committed, and the next task then goes out.", add "Edited while the last one is out, it is screened before the hand-off."

Run the one test file this fix edits: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py`.
