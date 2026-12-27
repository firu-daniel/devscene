### 1. Decide from the records, not from memory, that a restarted round is in its fixes

**Site:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `_run_rows`, at `fixing = isinstance(error, _FixesEdited)`
- `_run_start`, at `fixing = _ledger_rounds_fixes_begun(worktree, state_dir, branch)` and its `fixing: bool` parameter
- `_FixesEdited`, raised in `_run_fix_items_row` and `_require_screened_fixes`

**Problem.** `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` states: *"The records are the source of truth, re-read on every arrival, and nothing passes between phases in memory, except the facts `run_engine` alone sets on `EngineRequest`"*, and lists those facts. The module's own docstring repeats it: *"Nothing passes between phases in memory but the facts `run_engine` alone sets on `EngineRequest`"*.

This change adds a fact that is on neither list. When an input file was edited while the fix row ran, the row's `PromptEdited` is turned into the subclass `_FixesEdited`. `_run_rows` keeps that as the local `fixing` and hands it to the next `_run_start`, which decides from it whether the setup row gets `fixing_round`, whether the older walks are discarded and whether the gate runs first. So what the fix row found out reaches the setup row in memory.

The same question is already answered from the records in the same function: a call resumed at the setup row takes `fixing` from `_ledger_rounds_fixes_begun`, over `host/fix_item_entry.py` → `fixes_begun`. One decision therefore has two sources.

The records give the same answer at every place `_FixesEdited` is raised:
- Out of the fix row, it comes from a prompt being built. `pick_entry` has by then run `on_picked`, which writes `OpenFixStore`'s record of the open fix, so `fixes_begun` holds.
- Out of `_require_screened_fixes`, it comes after the fix row resolved, when `R3` is resolved in `HEAD`, or after a resumed setup row for which `fixes_begun` already held.

An edit found while the plan is made must still let a newer review file take the round over. There `R3` is open in `HEAD`, the index has no ticked entry and no fix of the round was picked, so `fixes_begun` is false.

This is a Should Fix: no wrong result of the present code was found.

**Fix.** All in `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`:

1. Delete `_FixesEdited`. In `_run_fix_items_row`, return `await _drive_loop(...)` with no `try`. In `_require_screened_fixes`, let `PromptEdited` propagate.
2. In `_run_rows`, delete the local `fixing` and catch `except PromptEdited:` again. Pass `_run_start` the existing local `edited` in its place, as `edited=edited`: it says only that this pass follows an edit in the same drive.
3. In `_run_start`, replace the parameter `fixing` with `edited: bool` and compute the value from the records in both cases:

   ```python
   fixing = (
       of_round
       and (resumed or edited)
       and _ledger_rounds_fixes_begun(worktree, state_dir, branch)
   )
   ```

   A first pass of a new `run` still has `fixing` false, so a newer review file starts its round there, as now. Leave the rest of the function as it is.
4. Bring the docstrings in line. `_run_start`'s says that `edited` is whether an input file was edited earlier in this drive. In the module docstring, the bullet that opens *"After a `PromptEdited` out of the fix row or out of `require_screened_fixes`"* says instead that, after a `PromptEdited` and in a call resumed at the setup row, the steps go by the ledger's round once `fixes_begun` holds for it.

**Tests.** `devscene-flow-host/tests/test_engine_run.py` already covers the behaviour to keep:
- `test_a_prompt_edited_during_the_fixes_keeps_the_round_although_a_newer_review_waits`
- `test_a_prompt_edited_before_the_hand_off_after_the_fixes_hands_off_in_the_same_round`
- `test_a_newer_review_file_dropped_while_the_plans_gate_is_out_starts_its_own_round`
- `test_an_edit_found_before_the_fixes_or_before_the_hand_off_takes_the_whole_start_again`

Their expected values stay as they are. If a fixture stands in for the fix row without leaving the records the real row leaves, change the fixture, not the expectation.

**Deviations from plan:**
- The `fixing` expression has the finding's terms on one line, as `ruff format` requires.
- The four tests of `devscene-flow-host/tests/test_engine_run.py` named under **Tests** were not run, since this unit does not edit that file: deferred to the Run gates phase. That they still pass rests on reading them and `_fake_fixes`, which commits `R3` resolved as the real row does.
