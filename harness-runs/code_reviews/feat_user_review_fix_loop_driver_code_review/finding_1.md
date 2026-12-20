### 1. A fix whose change is already on the branch is redone, then parks, and no answer closes it

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` (`EntryLoopExecutor._checked_review`) — "if outcome == FAIL_OUTCOME:"; and `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` (`UnitNotes`) — "def report_implemented(self) -> None:"
**Class:** Wrong behaviour
**Failure:** If the run driver reaches a fix that an earlier fix of the round already made, then `commit_entry` passes `--require-work`, the wrapper refuses with exit 5, and the round parks with reason `no_work` instead of ticking the fix.

**Problem.** The task prompt's "Done when" says: "A fix the implementer may not make, or whose change is already on the branch, closes as it does today." The refused fix and the landed park point do close. An ordinary fix that an earlier fix of the same round already covered does not.

For such a fix the implementer changes nothing and returns `implemented`: `already_passing` is admitted on row `G.4` only, and `park_point_landed` only for a park point. The reviewer passes it. `report_implemented` has made `UnitNotes.require_work` true, so the commit is refused as `no_work`, the fix is redone, and the second refusal parks the round.

Today's engine session passes no `--require-work` on row `UR-A` (`plugin/instructions/unit_loop_core.md` → `## Substitution table`). The wrapper then commits the tick with the review file and records `mark Finding <K> done — <set>`.

**Confirmed with a probe** over `tests/fix_item_drive_run.py`, run as `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/probe_fix_closes.py`. Fix 1 made the change; fix 2's implementer returned `implemented` with no edit.

- The drive ran fix 2's implementer and reviewer twice, then parked: "The A loop escalated at `commit`, reason `no_work`, on Finding 2 of user-review round 1."
- The answer "The first fix already made this change. Close it." led to two more implementer and reviewer pairs and the same park (`stopped: park`, `held: 1`).

That today's session closes the fix was confirmed by reading `cli/templates/scripts/commit-on-branch.sh` ("no work file was staged"), not by running a session.

**Fix.** On the fix row, let a layer's passing review settle the work its implementer owed. The run then knows that every layer closed, which keeps the ledger's rule in `harness-runs/lessons.md` ("A unit's tick never lands without its work"). A drive that enters past `pick` still has a fresh `UnitNotes` and still requires work, so an answered `commit` park over an emptied tree is still redone.

1. `host/entry_loop.py` → `UnitNotes`: add

   ```python
   def report_reviewed(self) -> None:
       self._without_work = True
   ```

   In the module docstring, the `UnitNotes.require_work` bullet says when work is not required. Add the new case: a layer that was implemented and whose review then passed in this drive, reported by `report_reviewed`.

2. `host/loop_prompts.py` → `_checked_review`: after the `if outcome == FAIL_OUTCOME:` block, on `PASS_OUTCOME`, call `self._notes.report_reviewed()`. Only a row given `reviews` reaches this method, so a task run does not change. A later layer's `implemented` calls `report_implemented` again, so work is owed until that layer's own review passes. State this in the module docstring beside the sentence on `report_implemented`.

3. Tests, all under `devscene-flow-host/tests/`:
   - `test_entry_loop.py`: `require_work` is false after `begin_unit`, `report_implemented`, `report_reviewed`, and true again after another `report_implemented`.
   - `test_loop_prompts.py`: a `PASS` with its review file clears the owed work when `reviews` is given; a `FAIL`, and a `PASS` without `reviews`, do not.
   - `test_user_review_fixes_drive.py`: two fixes, the second returning `implemented` with no edit. It is implemented and reviewed once, its commit holds its review file and the index alone, `R3` is ticked, and no question is written.
   - `test_loop_run.py`: remove `--require-work` from `_FIX_COMMIT`. Make the wrapper planted by `_plant_fix_repo` refuse an empty `src/` only when its arguments hold `--require-work`. `test_a_fix_whose_commit_finds_no_work_keeps_its_record` describes the old behaviour: replace it with one where the same idle implementer closes the fix, the walk ends, and the record is gone. `test_a_commit_park_answered_over_an_emptied_tree_redoes_the_whole_fix` must keep passing unchanged.
   - `test_user_review_fixes_interruptions.py`: remove `_paused` and its `pause-no-work` case, because a fix that changed only its finding file now lands. Remove the PAUSE from the header's first bullet with the sentence that explains it. Drop `_PAUSED` only if nothing else uses it. `test_fix_item_entry.py` → `test_a_started_fix_is_unfinished_when_no_work_led_the_walk_back_to_pick` still covers the state after `no_work`.

4. Documentation:
   - `devscene-flow-host/README.md`: in the sentence "every `commit` passes `--require-work` unless this drive saw every layer of the unit close", add that on the fix row a layer whose review passed in this drive counts as closed. In **A user-review round's fixes.** → **One fix, one commit.**, say that a reviewed fix whose change is already on the branch is committed with its tick and review files alone.
   - `docs/flow-graph-walker.md` → `### A user-review round's fixes`: add a decision bullet saying the same, with its reason: an earlier fix of the round can already have made the change, and a refused commit would park the round on a question no answer could settle. In the list under "This supersedes", name the `--require-work` sentence of the bullet **The resume rule is `decide_loop_entry`'s** as superseded for this row only.
