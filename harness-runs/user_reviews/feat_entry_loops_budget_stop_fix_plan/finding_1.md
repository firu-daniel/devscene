### 1. A resumed `commit` park can tick a loop unit `[x]` with none of its work committed

**File:** `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` (`EntryLoopFunctions._commit`) — "result = await commit_unit("; also `devscene-flow-host/src/devscene_flow_host/host/commit_points.py` (`commit_unit`, `_run_wrapper`) — "if rc in (COMMITTED_EXIT, NOTHING_TO_COMMIT_EXIT):"; `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` (`EntryLoopExecutor._note`) — "self._notes.add(item)"; `devscene-flow-host/tests/entry_loop_graph.py` (`entry_loop_document`) — "nodes[COMMIT_NODE] = {".

**Class:** Wrong behaviour
**Failure:** If the run driver resumes an answered `commit` park on a loop row in a new GitHub job, then `decide_loop_entry` returns `ContinueLoop("answered")`, `commit_entry` calls `commit_unit` without `--require-work` over a tree that no longer holds the unit's work, and the wrapper lands a commit of the readiness index alone with the entry ticked `[x]`. `unit_landed_wrong_reason` accepts it, and the loop moves to the next entry with the unit's work lost.

#### What the code does today (verified in the working tree)

- `host/loop_entry.py` → `decide_loop_entry`: when `answered_park` holds, it returns `ContinueLoop(parked.resume_outcome)`, so the drive re-runs the parked node alone. For the `commit` node that is `commit_entry`.
- `host/drive_start.py` → `prepare_drive`: with `keep_walk` (an answered function-node park) it skips the restore. On a local run the implementer's uncommitted work is therefore still in the tree. In a GitHub job, the new job's checkout never had it, because the remote bundle carries only the planning paths (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_remote_planning_paths`).
- `host/commit_points.py` → `commit_unit` builds `--unit … --plan … --id … [--findings …]` and never passes `--require-work`. `_run_wrapper` maps only exits 0 and 3 to a `CommitResult`, exit 4 to `CommitRefLockError`, and anything else to `CommitPointError`. Exit 5 is not mapped on its own.
- The wrapper already has the guard. `cli/templates/scripts/commit-on-branch.sh` → THE STAGE SET / THE RETURN: "`--require-work` with no work file is exit 5, before either tick", and it prints `error: --require-work: no work file in the stage set — <set> was the whole diff`. Without the flag, an index-only stage set commits and adds only the notice `staged: index-only — …`.
- `host/commit_points.py` → `unit_landed_wrong_reason` checks only `commit_sha:` and `plan_flipped:`, so an index-only tick passes. `host/entry_loop.py` → `_commit` narrates the `staged:` line as a clause and returns `committed`.
- GraphScene's `WalkState` is "a position, never a history" (`graphscene/src/graphscene/model/walk_state.py`). A new drive cannot learn from the saved walk whether a layer of the unit returned `implemented`. Within one drive, the only record is the in-memory `EntryLoopExecutor` / `UnitNotes`, and that is lost with the job.

#### The decided route

Keep the existing resume rule: an answered function-node park still re-runs that node alone (`harness-runs/lessons.md` → *"A failed deterministic step … parks so that answering it re-runs that step alone"*). Change what the commit does:

1. It **requires work unless it knows the unit legitimately has none**.
2. It routes the wrapper's work refusal to a **new `no_work` outcome whose edge returns to `pick`**, so the unit is redone (its implementers re-run). It never goes to `<ask>`, so no park resumes at the same refused commit.

The tick then never lands without the work, on a local run and in a job alike. On a local run the work is still in the tree, `--require-work` passes, and the commit lands as today.

**The require-work rule.** `commit_entry` passes `--require-work` unless the current drive saw **every** layer of this unit return `prohibited` or `already_passing`. In detail:
- Any layer that returned `implemented` → required.
- The drive entered past `pick`, so the unit's layer outcomes are unknown → required. This covers a `ContinueLoop` at `commit` or at `advance`.
- Only `prohibited` / `already_passing` seen since `pick` → not passed. These legitimately commit index-only (`docs/run-phases-graph-research/03-commit-push-tick.md` → **`--require-work` (defence in depth)**).

A dispositioned unit whose commit park was resumed is refused once. It goes back to `pick`, its implementers return `prohibited` again in this drive, and the next commit runs without the flag. It converges.

#### Fix

1. **`host/commit_points.py`**
   - Add `NO_WORK_EXIT: Final = 5`.
   - Add `class CommitNoWorkError(CommitPointError)`, with the docstring "The wrapper exited `5`: `--require-work` found no work file; nothing was ticked or committed."
   - `commit_unit` gains a keyword `require_work: bool = False`, which appends `--require-work` after the `--findings` pair when true.
   - `_run_wrapper` raises `CommitNoWorkError(message)` on exit 5, with the same one-line message shape as the other errors. That gives `commit-on-branch.sh --unit <unit> exited 5: --require-work: no work file in the stage set — <set> was the whole diff`.
   - Update the module docstring's **The rule:** bullets for `commit_unit` and the exit mapping.
   - `commit_artifact` is unchanged.

2. **`host/entry_loop.py`**
   - Add `NO_WORK_OUTCOME: Final = "no_work"` and `REDO_COUNTER: Final = "redo"`.
   - `UnitNotes` gains the unit's work state, and nothing else changes in it:
     - `begin_unit()`: clears the clauses and sets the state to "known, no work reported".
     - `report_implemented()`: marks that a layer returned `implemented`.
     - A read-only `require_work` property: true unless `begin_unit()` was called and `report_implemented()` was not since.
     - A fresh `UnitNotes` (a new drive) answers `require_work` true.
   - `_pick` calls `self._notes.begin_unit()` when it answers `NEXT_OUTCOME`.
   - `_commit` passes `require_work=self._notes.require_work` to `commit_unit`.
   - `EntryLoopFunctions.run` catches `CommitNoWorkError` **before** the generic `(CommitPointError, RecordError)` arm. It then:
     - Leaves `_committed_since_pick` unset. The refusal ticked nothing, so `pick`'s "still [ ] after its commit" guard must not fire on the redo.
     - Discards `self._notes.drain()`.
     - Narrates `<unit label> not committed: no work file in the tree — redoing the unit from pick`, held in a `Final` constant.
     - Returns `Completed(NO_WORK_OUTCOME, <the error's message>)`.
   - Update the module docstring's `commit_entry` bullet, and the `pick_entry` guard sentence ("Any completed call marks the guard's commit" becomes "any call that reached a commit or exit 3").

3. **`host/loop_prompts.py`**
   - In `EntryLoopExecutor`, after a `layer-implementer` `Completed("implemented")`, call `self._notes.report_implemented()`.
   - The executor's one-clause memory (`_clause_unit` / `_clause`) must not carry a clause across a redo of the same unit. Reset it when `UnitNotes.begin_unit()` has been called since the clause was recorded, for example with a generation number `UnitNotes` exposes.
   - Add one bullet to the docstring's rule.

4. **`tests/entry_loop_graph.py` (the canonical loop block)**
   - Add `NO_WORK_OUTCOME: {}` to `vocabulary.outcomes`.
   - Add `NO_WORK_OUTCOME` to `<escalate>`'s `reasons`.
   - Add the counter `REDO_COUNTER: {"cap": REDO_CAP}`, with `REDO_CAP: Final = 2`. GraphScene increments and then takes `onCap` when the counter reaches the cap (`graphscene/src/graphscene/engine/transitions.py`). So the first refusal redoes the unit, and a second refusal in a row escalates instead of looping.
   - In `nodes[COMMIT_NODE]["outcomes"]`, add `NO_WORK_OUTCOME: {"to": PICK_NODE, "increment": REDO_COUNTER, "onCap": {"binding": ESCALATE, "reason": NO_WORK_OUTCOME, "summary": "the unit's commit found no work file {cap} times"}}`.
   - Reset the counter once per landed unit: `nodes[PUSH_NODE]["outcomes"][PUSHED_OUTCOME]` becomes `{"to": PICK_NODE, "reset": REDO_COUNTER}`. An edge resets at most one counter, and this edge resets none today.
   - Update the docstring's rule: `commit`'s `no_work` goes to `pick` under `redo` (cap 2, `<escalate>` reason `no_work` at the cap), and `push`'s `pushed` resets `redo`.
   - The `landed_wrong` and `error` edges stay `<ask>` resuming at `commit`.

5. **Tests (the files this unit edits)**
   - `tests/test_commit_points.py`:
     - `commit_unit(..., require_work=True)` puts `--require-work` on the argv. Without it, the argv carries no `--require-work`.
     - A planted wrapper exiting 5 with the `error: --require-work: …` line raises `CommitNoWorkError`, with the exact message written as a literal.
   - `tests/test_entry_loop.py`:
     - A fresh `UnitNotes` answers `require_work` true.
     - After `begin_unit()` it answers false, and after `report_implemented()` true again.
     - A `commit_entry` whose wrapper exits 5 returns `Completed("no_work", …)` and does not trip the `pick` guard on the next `pick` of the same entry.
   - `tests/test_entry_loop_graph.py`:
     - Teach the fake `tick.py` `--require-work`: with the flag and no work file present, print the `error: --require-work: no work file in the stage set — <plan> was the whole diff` line, exit 5 and tick nothing. The work file is one the scripted implementer writes under the planted root on `implemented`.
     - Add the case the user asked for. Walk the canonical graph with one open entry:
       1. The implementer returns `implemented` and writes the work file.
       2. The wrapper fails the first commit (status 1), so the walk parks at `commit`.
       3. Remove the work file and set the wrapper's status to 0. This is the new job's tree.
       4. Continue the walk with `continue_run(…, outcome="answered")` over a **fresh** `EntryLoopFunctions`, `UnitNotes` and `EntryLoopExecutor` set. This is the new job's host.
       5. Assert that the resumed commit call carries `--require-work` and exits 5, with the entry still `[ ]` right after it.
       6. Assert that the implementer is dispatched again for the unit, and that the next commit lands with the entry `[x]`, so the work and its tick land in one commit.
       7. Assert that the walk ends at `End`.
     - Add a case for two refusals in a row (an implementer that returns `implemented` but never writes the work file): the walk ends in a `Stop` with reason `no_work`.
     - Extend the existing `test_prohibited_skips_review_and_still_commits` assertion: its commit call carries no `--require-work`.
   - Every expected value is a literal written from this finding, as `.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here` requires.
   - Update each touched suite's header rule.

6. **Documents (`general` layer, after the code)**
   - `docs/flow-graph-walker.md`: the bullet **"The resume rule is `decide_loop_entry`'s"** gains one sentence. A resumed commit requires work unless the drive saw every layer of the unit close without any, and a `--require-work` refusal (`no_work`) sends the unit back to `pick` under the `redo` cap of 2. Its **Reason:** is that a tick never lands without its work, in a job whose checkout lost the uncommitted work as on a local run. Add the same clause to the bullet **"The loop's shape and routes"**.
   - `devscene-flow-host/README.md` → **The per-entry loop.**: add the `no_work` route and the `redo` counter beside the existing `review` / `FAIL` cap sentence. This file is in the `devscene-flow-host` layer.

#### Deliberately not taken

- **Carrying the unit's uncommitted work in the remote bundle.** That changes `hr_remote_planning_paths` and the bundle's trust surface in the `cli` layer. The flow-host route already makes the tick impossible without the work, in every mode.
- **Starting at `pick` on every answered `commit` park.** That contradicts the ledger rule that an answered deterministic step re-runs alone. On a local run it would re-dispatch implementers over work already in the tree.
- **No change to `decide_loop_entry`.** Its existing case `test_an_answered_commit_park_is_continued_with_every_entry_ticked` stays as it is.

**Deviations from plan:**
- (`devscene-flow-host` layer) `CommitNoWorkError` is caught in `EntryLoopFunctions._commit`, around the `commit_unit` call, not in `run`: the narration needs the entry's unit label, which only `_commit` holds. The generic `(CommitPointError, RecordError)` arm in `run` never sees it, so the behaviour is the one Fix 2 specifies.
- (`devscene-flow-host` layer) `IMPLEMENTED_OUTCOME` now lives in `host/loop_prompts.py`, which needs it for `report_implemented`; `tests/entry_loop_graph.py` imports it from there instead of defining its own.
- (`devscene-flow-host` layer) Two test files outside Fix 5's list also changed because the commit argv changed. `tests/test_loop_run.py` → `_commit` now expects ` --require-work`, because its implementer returns `implemented`. In `tests/test_entry_loop_graph.py` → `test_no_counter_leaks_into_the_next_unit`, each counter map also gains `"redo": 0`, because the graph now declares that counter. The two-layer finding case's expected argv also gains ` --require-work`.
- (`devscene-flow-host` layer) Fix 6's `docs/flow-graph-walker.md` sentence is in the `general` layer, so this dispatch did not write it. Only `devscene-flow-host/README.md` was edited.
