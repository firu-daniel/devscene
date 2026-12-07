### 1. A loop drive reports an answered escalation as consumed when it builds the prompt, so an undelivered halt inside the unit archives a ruling the unit's re-run never gets

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py` (`UnitAnswers.notes_for`) — "self._consumed.append(pair.index)"; `devscene-flow-host/src/devscene_flow_host/host/loop_run.py` (`run_entry_loop`) — "consumed=answers.consumed()"
**Class:** Wrong behaviour
**Failure:** Suppose a unit is handed an answered escalation, and one of its `layer-implementer` dispatches then goes undelivered `UNDELIVERED_LIMIT` times. That dispatch can be the one carrying the notes, or a later layer's. The drive ends `Halt("undelivered")` before the unit commits, but `run_entry_loop` still reports the pair's index on the `consumed:` line. The watcher archives the pair (`archive_driver_consumed`). After the pause resumes, the next drive re-runs that unit whole, and its implementer prompt has no `context_notes:` line.

**The problem.** `UnitAnswers.notes_for` appends a pair's index to `_consumed` when it **builds the prompt**, and `run_entry_loop` returns `consumed=answers.consumed()` on every `run` outcome. Its docstring says *"whatever the exit, so a pair delivered before a park or stop is still reported"*. Nothing ties consumption to an implementer having received the prompt, or to the unit landing.

The loop row never keeps a unit's partial work across drives. `act_on_loop_exit` makes no partial commit; `host/loop_exits.py` → *"Deliberately not covered"* says *"a STOP … or an undelivered halt can fall inside a unit, and the next drive's restore … removes that unit's uncommitted work before the walk starts again at `pick`, so the unit re-runs whole"*. A `Halt("undelivered")` is `undelivered`, which writes the pause. In the watcher, `planning_driver_run` archives the pairs the driver's second `consumed:` line names *before* the stop is classified. `classify_run_exit` then takes the pause branch and archives nothing more (`cli/templates/scripts/autonomous-watcher.sh` → `archive_driver_consumed`, `planning_driver_run`'s header). So the pair is archived only because the loop reported it. On resume, `read_answered_pairs` no longer sees it, `UnitAnswers` keeps nothing for the unit, and `LoopPromptBuilder` renders the bare `implement.md` prompt. Two outcomes follow: the re-run implementer meets the same gap without the ruling, or it returns `blocker` on the same question and the person is asked it a second time.

This is net-new, and it diverges from the precedent on this driver. The planning row reports a pair only once a dispatch carrying it completed: `host/planning_run.py` → *"`consumed` is the entry's pairs only when the dispatch `CorePromptBuilder` appended them to returned a `Completed` result, else `()`"* (`consumed=builder.consumed if executor.delivered else ()`). The loop row dropped that guard. Because the loop row re-runs a whole unit after any stop inside it, the boundary that matches its resume rule is the unit's commit. That also matches the task prompt's *"Units already committed stay done"* and *"a crash or kill re-runs the interrupted unit, meaning that one readiness entry with all its layers"*. Code-review Finding 1 made repeated builds within one drive return the same text. It did not change when a pair counts as consumed.

**Confirmed by a probe, in part.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_loop_consumed_probe.py` drove `run_entry_loop` over `entry_loop_graph(review=False, already_passing_closes=False)`. It used the suite's `loop_plants` checkout with one open `Task 1`, the fake `claude` session, and one answered pair `question_1.md` / `answer_1.md` raised by `implement` on `Task 1`. Output:

```
--- blocker after delivery
kind: run exit: Stop blocker
implementer sessions: 1 each carried the answer: [True]
commit wrapper calls: []
consumed: (1,)
--- session errors on every attempt
kind: run exit: Stop error
implementer sessions: 3 each carried the answer: [True, True, True]
commit wrapper calls: []
consumed: (1,)
```

So the pair is reported as consumed with no commit, and in the second case with no implementer session completing at all. The probe did **not** execute the `Halt("undelivered")` exit: the fake session has no overload or no-result mode (`tests/fake_planning_agent.py`). That path, and the watcher's archiving on it, were established by reading `host/session_stream.py` → `_classify` (`Failed("undelivered", …)`), `host/loop_exits.py` → `Halt("undelivered")`, and `autonomous-watcher.sh` → `archive_driver_consumed` / `planning_driver_run` / `classify_run_exit`'s pause branch.

**Scope of this fix.** On a **park** exit (`blocker` or `error` at `implement`, as in the probe), `classify_run_exit` archives every pair in `launch_answered_set` whatever the driver reported. The pair is lost there even with this fix. That part is a decision, raised as a question beside this review rather than fixed here.

**Fix.** Count a kept pair as consumed when its unit's `commit_entry` commits in this drive, not when the prompt is built.

1. `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`:
   - In `notes_for`, change `if kept.unit != label or pair.index in self._consumed:` to `if kept.unit != label:`, and delete the line `self._consumed.append(pair.index)`. The `_rendered` cache stays.
   - Add this method between `notes_for` and `consumed`:

     ```python
         def unit_committed(self, label: str) -> None:
             for kept in self._kept:
                 index = kept.pair.index
                 if kept.unit == label and index not in self._consumed:
                     self._consumed.append(index)
     ```

   - In the module docstring's `notes_for(label)` bullet, replace *"the blocks joined by a newline, and marks them delivered; `""` when there are none."* with *"the blocks joined by a newline; `""` when there are none."* Replace the `consumed()` bullet with:

     ```
     - `unit_committed(label)` marks every kept pair naming that unit consumed, once; `consumed()` is
       those indices, in the order they were marked. A pair whose unit does not commit in this drive is
       never in it, so a pause-type stop inside the unit leaves it at the top level for the unit's
       whole re-run on the next drive.
     ```

2. `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`:
   - Add a keyword parameter to `EntryLoopFunctions.__init__`, after `notes: UnitNotes,`: `on_committed: Callable[[str], None] = lambda _label: None,`. Store it as `self._on_committed = on_committed`.
   - In `_commit`, make `self._on_committed(unit_label(row, entry))` the first statement inside `if outcome.outcome == COMMITTED_OUTCOME:`.
   - In the module docstring's `commit_entry` bullet, append: *"A `committed` outcome first calls the `on_committed` callback with the unit's label, a no-op by default."*
   `entry_loop.py` must not import `loop_answers.py`, because `loop_answers` → `loop_prompts` → `entry_loop` would form a cycle. That is why the hook is a callable.

3. `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`:
   - In `run_entry_loop`, pass `on_committed=answers.unit_committed,` to the `EntryLoopFunctions(...)` call, after `notes=notes,`. `answers` is already built above it.
   - In the module docstring, replace *"The `run` outcome's `consumed` is its `consumed()` whatever the exit, so a pair delivered before a park or stop is still reported; every other kind's is `()`."* with *"`EntryLoopFunctions`' `on_committed` is `UnitAnswers.unit_committed`, so the `run` outcome's `consumed` is the pairs of every unit that committed in this drive, whatever the exit; every other kind's is `()`."*

4. `devscene-flow-host/README.md`, the **The per-entry loop.** paragraph: replace *"The delivered indices are `LoopOutcome.consumed`, reported on the command's `consumed:` line whatever the exit; a pair whose unit is never dispatched is not consumed."* with *"A kept pair's index is in `LoopOutcome.consumed`, reported on the command's `consumed:` line, once its unit's `commit_entry` commits in that drive; a pair whose unit does not commit in it is not consumed."*

5. Tests:
   - `devscene-flow-host/tests/test_loop_prompts.py`:
     - In `test_an_answered_implement_escalation_reaches_every_build_of_the_units_implement_prompt`, replace `assert answers.consumed() == (1,)` with `assert answers.consumed() == ()`, then add `answers.unit_committed("Task 2")` and `assert answers.consumed() == (1,)`.
     - Make the same replacement and additions in `test_a_pair_carrying_the_end_marker_is_named_by_path_alone`.
     - Add `test_committing_another_unit_consumes_nothing`. Plant an `implement` pair naming `Task 2` as the neighbouring tests do (`_plant`, `_plant_pair`, `_escalation`, `_answers`), call `answers.unit_committed("Task 7")`, and assert `answers.consumed() == ()`.
     - In the module docstring, directly after the sentence ending *"a pair carrying the end marker is named by path alone."*, add: *"A pair's index is in `consumed()` only once `unit_committed` names its unit; building its prompt marks nothing, and committing another unit consumes nothing."* Rewrap the paragraph to the file's line width.
   - `devscene-flow-host/tests/test_loop_run.py`:
     - Give `_request` a keyword parameter `returns: dict[str, object] | None = None`, used in place of `_IMPLEMENTED` when given.
     - Add `test_an_answered_escalation_whose_unit_does_not_commit_is_not_consumed`. Plant the answered pair exactly as `test_an_answered_implement_escalation_is_delivered_and_reported_consumed` does, and run with `returns={"layer-implementer": [{"return": {"outcome": "blocker", "blocker": "another gap"}}]}`. Assert that `outcome.exit` is a `Stop` whose `reason` is `"blocker"`, that `outcome.consumed == ()`, and that `wrapper_calls(root) == []`.
     - The existing `test_an_answered_implement_escalation_is_delivered_and_reported_consumed` keeps its `(1,)`, because its unit commits.
     - In the module docstring, replace *"and its index is the outcome's `consumed`, which is `()` with none"* (it spans a line break in the file) with *"and its index is the outcome's `consumed` only once that unit commits in the drive, `()` when the unit stops before its commit and `()` with none"*. Rewrap the paragraph to the file's line width.

Verification: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_run.py`, the two test files this fix edits. `tests/test_engine_run.py` → `test_an_answered_implement_park_is_in_the_engines_consumed` still expects `(1,)`, because its unit commits. The full suite runs in the Run gates phase.
