### 1. A round's list the user ticked whole and also edited ends the call with exit 2 instead of a question

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_run.py` (`_run_walk`) — "if isinstance(entry, LoopDone):"
**Class:** Wrong behaviour
**Failure:** If a user ticks every finding of the last failed round's list and adds a line to it, commits neither, and types `/devscene:branch-start-plan-autonomous`, then `flow-walker.sh run` exits 2 with `phase 'task_interactive_test_fixes' ended its walk with a finding of '<list>' still open`, each time it is typed, instead of asking about the change.

The task prompt requires that a change of the user's "is treated during these fixes as it is during the run's other fixes". `docs/cli.md` says the run asks the user to commit a change in the index whose findings are being fixed. Here it does so only while the file on disk has an open entry:

- `reopen_index_ticks` leaves the file alone, because it differs from `HEAD` in more than ticks.
- `read_test_round` reads `HEAD`, where the findings are open, so `_run_table` in `host/engine_run.py` runs the row of the fixes.
- `decide_loop_entry` reads the file on disk, finds no open entry, and answers `LoopDone`, because the row owns no ledger entry. The walk never reaches `pick`, whose guard (`host/terminal_loop.py` → `GuardedLoopFunctions._before_pick`) would ask with `INDEX_CHANGED_CAUSE`.
- `_run_table` finds the list still open in `HEAD` and raises `FIXES_LEFT_OPEN`.

The loop rows of the reviews own a ledger entry, so in the same state they start at `pick` and ask. The implementers of Tasks 7 and 9 recorded this as an open point, and `docs/flow-graph-walker.md` now records it as a cost.

**Confirmed by a probe.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/ticked_list_probe.py`, over the helpers of `tests/test_terminal_tests_users_changes.py`, stopped at the first implementer's hand-out, edited the list and started a new session. With the line added and no tick, the run asked at `pick`: `… has changes that no commit holds. Commit it, then answer.` With the same line and every finding ticked, the call failed with the message above. The fix below was not run.

**Fix:**

1. In `loop_run.py`, import `is_as_committed` from `devscene_flow_host.records.git_tracked`. In `_run_walk`, directly before `if isinstance(entry, LoopDone):`, send this one case to `pick`:

   ```python
   if (
       call is not None
       and isinstance(entry, LoopDone)
       and row.generator is None
       and row.ledger_entry is None
       and not await asyncio.to_thread(
           is_as_committed,
           worktree,
           loop_path(row.index, state_dir=state_dir, branch=branch),
       )
   ):
       # `pick` asks about the user's change in the index.
       entry = StartLoop(PICK_NODE)
   ```

   The question is then a park at `pick`. After the answer, `_fixes_come_first` takes the run back to this row, and `pick` goes on once the list is committed.

2. In the module docstring, under "With `LoopRequest.terminal` set", add this item:

   ```
   - On a row with no `generator` and no `ledger_entry`, `LoopDone` over an index that is not as `HEAD`
     holds it is `StartLoop(PICK_NODE)` instead, so that `pick` asks about the user's change.
   ```

3. In `devscene-flow-host/tests/test_terminal_tests_users_changes.py`, add this case after `test_an_edit_in_the_rounds_list_is_asked_about_before_the_next_finding`:

   ```python
   def test_a_rounds_list_ticked_whole_and_edited_is_asked_about(
       tmp_path: Path, monkeypatch: pytest.MonkeyPatch
   ) -> None:
       run = _planted(tmp_path, monkeypatch, main_checkout=False)
       with run.with_ui_tests(["It opens"]):
           _to_the_fixes(run, _FAILS_TWICE)
           mine = _with_a_line(run.read(_MERGED), "MINE").replace("[ ]", "[x]")
           run.write(_MERGED, mine)

           action = drive_session(run, "task", _testers())
           assert (
               f"{_MERGED} has changes that no commit holds. Commit it, then answer."
           ) in _question(action, "question_1.md")
           assert run.read(_MERGED) == mine

           commit(run.copy, [run.copy / _MERGED], _MY_COMMIT)
           passes = _testers(_passes(1, round_number=2))
           _assert_done(drive_session(run, "task", passes, replies=["Done.\n"]))

       assert _implementers(run) == 0
   ```

   In that file's docstring, extend the item that opens "an edit in the round's list" with: "Made together with a tick on every finding, it is asked about too."

4. In `docs/flow-graph-walker.md` → `### A task run's interactive-test fixes typed in a terminal`, in the bullet that opens "**The tests' row always comes first, with two exceptions**", delete the sentence that opens "When the user ticks every finding in the round's list and also changes the list in another way".
