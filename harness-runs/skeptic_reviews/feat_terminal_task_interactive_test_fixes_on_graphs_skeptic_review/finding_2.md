### 2. After a call killed at `pick`, an interrupted fix's half-made work is taken for the user's

**File:** `devscene-flow-host/src/devscene_flow_host/host/task_files.py` (`loop_units`, its inner `open_unit`) — "if node == PICK_NODE and row.generator is not None and recorded is not None:"
**Class:** Wrong behaviour
**Failure:** If a session ends while a finding's implementer is out, and the next call is killed after it saved the walk at `pick` and before `GuardedLoopFunctions` put the half-made files back, then the call after that has the finding fixed on top of those files, asks the user about "changes of yours" that the agent made, and leaves the agent's other files uncommitted.

The task prompt requires that a run "interrupted at any step of the fixes, started again, goes on from there". `docs/cli.md`, under **When the run cannot tell your edit from its own.**, says that "Two cases are the other way round, and count as yours"; this is a third one that it does not name.

**Why it is reachable:**

- A new `run` after the cut starts the fixes' walk again at `pick`, which writes the saved walk. The interrupted unit is put back only afterwards, in `GuardedLoopFunctions._before_pick`, which first reads git several times.
- A call killed in between leaves a walk whose stamp is not the one in the task files record. `TaskFiles` then takes its "another route went on" branch and asks `open_unit("pick", <recorded unit>)`.
- At `pick`, `open_unit` keeps the recorded unit only on a row with a review generator or with a findings folder. `test_round_fix_row` has neither, so no unit is open and every change counts as the user's.

The module docstring lists this state under *"Deliberately not covered"* for a **task**. The row of these fixes came to it with this branch and is not named there. The reviews' findings and a user-review round's fixes do keep the unit (`tests/test_task_files.py` → `test_a_call_killed_at_a_reviews_pick_keeps_the_interrupted_finding`, `test_a_call_killed_at_a_fixs_pick_keeps_the_interrupted_fix`).

**Proof, by a probe** (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<name>.py`, over the helpers of `tests/test_terminal_tests_interruptions.py`). The second implementer was cut after it had written `app/page.txt` and `app/left.txt`. The kill was simulated: `GuardedLoopFunctions.run` raised a `BaseException` at `pick`, so nothing after the saved walk ran.

- Without the kill, the next call put both files back, kept copies and ended `done`.
- With the kill, the call after it asked: "the commit of Finding 2 of round 1 of the interactive tests takes these files whole, and they hold changes of yours too: app/page.txt." `app/left.txt` stayed uncommitted, and no copy was kept.
- With the kill and a condition equivalent to the fix below for this row, both files were put back, copies were kept and the run ended `done`.

A second probe ran the body of the test in step 3: it fails on the code as it is, and passes with the condition of step 1 applied in memory.

**Fix:**

1. In `loop_units`, widen the condition to the row that owns no ledger entry, which is the row of these fixes alone:

   ```python
   if (
       node == PICK_NODE
       and recorded is not None
       and (row.generator is not None or row.ledger_entry is None)
   ):
       return recorded if first_open_entry() == recorded else None
   ```

   `recorded` carries its round (`LoopRow.park_label`), so an older round's finding never matches this round's first open entry. The task row owns entry `A` and keeps its present behaviour, which `test_another_route_outside_a_task_has_none_open` holds.

2. In the module docstring:
   - "`pick`, on a row with a review generator: the unit of a record of this flow" becomes "`pick`, on a row with a review generator or with no ledger entry, the fixes of a round of interactive tests: the unit of a record of this flow";
   - under *"Deliberately not covered"*, "A task, on a row with neither a review generator nor a findings folder, whose call was killed" becomes "A task, on a row with a ledger entry and neither a review generator nor a findings folder, whose call was killed".

3. In `devscene-flow-host/tests/test_terminal_loop.py`, add after `test_an_older_rounds_open_finding_is_not_this_rounds`:

   ```python
   def test_a_call_killed_at_pick_keeps_the_interrupted_finding(qa: _RoundFixes) -> None:
       qa.hands_out()
       qa.write("a.txt", "half made\n")
       # The next call saved its walk at `pick` and was killed.
       open_walker(qa.root, "feat_x", load_graph_file(qa.graph)).start("pick")

       qa.forget()
       qa.hands_out()
       assert qa.unit() == "Finding 1 of round 1 of the interactive tests"
       assert qa.copies() == {"a.txt": "half made\n"}
       assert qa.status() == []
   ```

   The file already imports `open_walker` and `load_graph_file`. In its docstring, under "Over the fixes of a round of interactive tests", add the item: "a finding whose agent was cut is put back also after a call killed at `pick`;".

**Deviations from plan:** `test_a_check_that_raises_is_the_calls_failure_and_names_no_machine_path`, in the same test file, failed for a reason outside this finding: since commit `3cc2ca71` (Finding 1), `GuardedLoopFunctions._before_pick` refuses an index that is gone from disk before it asks git, and the test's planted folder had no index. The test now plants one, so it reaches the git error it asserts. Its assertions are unchanged.
