### 1. Never continue a first-write dispatch over a committed fix plan

**File:** `devscene-flow-host/src/devscene_flow_host/host/fix_plan_entry.py` (`_inputs_exist`) — "if (revision or node.id != WRITER_NODE) and not plan_committed:"
**Class:** Wrong behaviour
**Failure:** If the run driver is stopped or killed while the writer is out with an answer to a fix-plan park, then the next launch sends the writer "Write the user-review fix plan." over the committed plan, without the answer, and the count of failed rounds starts again.

**Problem.** An answered park starts the writer through `decide_fix_plan_entry` rule 5, as `StartWalk(WRITER_NODE, …, pairs)`. The saved `Dispatch` carries no prompt variant. Only `FixPlanPromptBuilder.variant` turns it into `feedback`, and only while the drive holds the pairs.

If that drive ends before the writer's draft is committed, the saved walk still stands at that dispatch. The watcher then archives the pair:

- `cli/templates/scripts/autonomous-watcher.sh` → `classify_run_exit` archives every pair the session launched with, on every exit that is neither a pause nor a park holding the pair ("This exit was NOT a pause, handled above, so the session consumed every pair"). That covers `stopped: stop`, the kill switch and a driver that died.
- The driver names no `held:` pair on a stop, by its own contract (`devscene-flow-host/src/devscene_flow_host/host/engine_run.py`, "`held` on `stop` or `kill-switch`").

On the next launch there is no pair, so rule 5 does not apply. Rule 6 accepts the saved dispatch, because `_inputs_exist` checks nothing for a writer dispatch that is not a revision. With no pairs its variant is `initial`. The writer rewrites a plan that was already written and reviewed, owes no revision note, and the limit counts from zero although no answer was applied.

The task prompt rules out both results: "The next launch continues from it and does not write a finished plan again" and "a resume never resets a review loop's limit".

**Proof.** A probe ran whole drives through `devscene-flow-host/tests/fix_plan_drive_run.py`, with the agents stubbed: five failed rounds, an answer to the limit park, an interruption while the writer was out, then the pair moved to `answered/` as the watcher does. That move was made by the probe; that the watcher makes it was confirmed by reading `classify_run_exit`, not by running the watcher.

| Interruption | Next launch, as shipped |
|---|---|
| `SIGKILL` of the driver | writer sent "Write the user-review fix plan. Branch: feat_x. …", answer not in the prompt, then handed off at `R3` with no question open |
| STOP, written during an undelivered writer run | the same |
| `SIGKILL`, saved walk also lost | no agent started, the limit's question asked again |

The last row is the right behaviour, and the first two should match it. With the condition below patched in, both did: `stopped: park`, no agent started, the limit's question open again.

**Fix.**

1. In `_inputs_exist`, replace

   ```python
        revision = declared_variant(node, dispatch) == REVISION_VARIANT
        if (revision or node.id != WRITER_NODE) and not plan_committed:
            return False
   ```

   with

   ```python
        revision = declared_variant(node, dispatch) == REVISION_VARIANT
        first_write = node.id == WRITER_NODE and not revision
        # A first write needs no plan in `HEAD`; a gate or a revision needs one.
        if plan_committed == first_write:
            return False
   ```

   The walk then falls to rule 7, which starts at the round from the committed files and the answers record. A dispatch whose pairs are still on disk never reaches this check, since rule 5 comes first.

2. In the module docstring, replace rule 6 with:

   ```
   6. A saved `Dispatch` or `DispatchSet` continues when its inputs exist: the plan index in `HEAD` for
      a gate or a revision, and on disk every findings file a revision carries. A writer's dispatch
      that is no revision continues only while `HEAD` holds no plan index: over a committed plan it
      was an answered start whose pairs are gone, and it would write the plan again.
   ```

3. In `devscene-flow-host/tests/test_fix_plan_entry.py`, add after `test_a_saved_first_writer_continues_with_no_plan`:

   ```python
   def test_a_saved_answered_writer_without_its_pairs_starts_at_the_round(tmp_path: Path) -> None:
       walker = _plant(tmp_path)
       _fail_rounds(tmp_path, 4, (1, 2, 3, 4))
       walker.start("fix_plan_writer", resume=RoundResume("fix_plan_round", 5))
       assert _decide(walker, tmp_path) == StartWalk("fix_plan_round", _closing(4, 4), ())
   ```

4. In `devscene-flow-host/tests/test_user_review_fix_plan_interruptions.py`, add after `test_an_answer_whose_plan_is_committed_is_consumed_and_not_sent_again`:

   ```python
   def test_an_answer_archived_before_it_was_applied_never_writes_the_plan_again(
       tmp_path: Path, monkeypatch: pytest.MonkeyPatch
   ) -> None:
       run = FixPlanRun(tmp_path, monkeypatch)
       parked = run.drive(architecture=[_FAIL] * 5)
       assert parked.answer == _PARKED
       question = run.question(1)
       run.answer(1, "Leave the button where it is\n")
       stopped = run.drive(writer=[{**_OVERLOADED, "writes": {"state/STOP": ""}}])
       assert stopped.answer == (3, "stopped: stop\n", "")
       # The watcher archives the pair on a stop.
       run.remove(
           "state/STOP",
           "state/clarifications/feat_x/question_1.md",
           "state/clarifications/feat_x/answer_1.md",
       )

       resumed = run.drive()

       assert resumed.answer == _PARKED
       assert resumed.agents() == []
       assert run.question(1) == question
       _assert_kept(run, parked)
   ```

   In that file's docstring, add to the list: "- An answer archived before its plan was committed never makes the writer write the plan again."

The two new cases were written from the suites' helpers and were not run. Leave the watcher's archiving on a stop or a failure as it is: it is the same for every row of the driver.

**Verify:** `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_entry.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_fix_plan_interruptions.py`
