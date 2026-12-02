# Task plan review — round 2

verdict: PASS
review_mode: converging

Round 1's four Must Fix items are resolved, and I found nothing wrong in the round's changes:

1. **Resolved.** `task_11_plan.md` no longer changes `re_entry.current_step`: it stays lock-free and writes nothing. The step-mode pass-through of a saved `Call` now runs only on `commands/flow_walker.py` → `_step`'s `current` path, through `record_outcome(…, carried_in=call.passed)`.
   - I checked this against the code. `record_outcome` → `_record` over a walk awaiting `call` gets `opened is None`, so it goes through `walker.next(outcome, node, None)` and `store.clear()`.
   - `read_printed` returns `PrintedReads()` for a `Call`, so `decide_planning_entry` → `current_step` does not fault on a saved `Call`.
   - The carried prefix gives the same `carried` as the `next` path. `test_re_entry.py` and `test_planning_entry.py` each gain a byte-identical-state case.
2. **Resolved.** `test_re_entry.py` and `test_agent_prompts.py` are now Task 11 targets, with hand-written `Call` steps. Task 10 rewrites `test_planning_entry.py`'s raw-walker and convergence-entry cases.
   - I ran Task 11's closure command. `git grep -l -E 'walker\.next\('` intersected with the suites loading the shipped graph gives `test_agent_prompts.py`, `test_planning_entry.py`, `test_predicates.py`, `test_re_entry.py`, `test_round_gates.py` and `test_walking.py`. That matches the plan's list, and `test_predicates.py`'s one raw `next` is refused before any join.
   - No other flow-host suite asserts `.passed`, `RoundPassage(` or `LedgerPassage(`.
3. **Resolved.** `graphscene/tests/facade/test_walking.py` is a Task 4 target, at `test_a_round_resumed_with_recorded_gates_dispatches_the_rest_and_joins` (`assert saved["version"] == 2`).
   - Task 4 also covers the `test_walk_json.py` pins (`test_the_document_is_indented_json_with_a_trailing_newline`, `_DOCUMENT`).
   - Across `graphscene/tests` and `devscene-flow-host/tests`, the only remaining `"version": 2` hit is the `parse-failure` row of `_REFUSALS`, as Task 4's verification grep says.
4. **Resolved.** `run_loop.py` is a Task 4 target. A `Call` returns `Refused` right after `_drive`'s `if isinstance(step, Refused): return step` and before `_take`, so the final `else: return step` narrows to `Interrupt | Stop | End` again. Task 5 removes the refusal and replaces its test case.

The Scope register derivation command, run again because the target set changed, lists the same 21 files, and each is a row.

## Should Fix
- **`task_11_plan.md` — Tests → `test_flow_walker.py`, the pending-`Call` case.** The step *"The planted checkout's `git rev-parse HEAD` is the same before and after"* runs against `_repo`, whose `init_repo` only runs `git init -q` and makes no commit. The suite's `round_fixtures.git` helper runs with `check=True`, so `git rev-parse HEAD` in that repository raises `CalledProcessError` (unknown revision `HEAD`) before the assertion is reached. Either commit the planted files first (`round_fixtures.commit`), or assert the "runs no function" property another way, for example that `git log` still has no commits or that `git status --porcelain` is unchanged.
- **`task_12_plan.md` — `devscene-flow-host/README.md` → `## Differences from flow-walker.sh` does not get the new `current` behaviour.** After Task 11, `current` over a saved pending `Call` takes both locks and writes the walk, through `record_outcome`. The README's **The locks.** and **`current` re-renders.** entries describe `current` as a re-read only. Task 12's README bullet names the pass-through in general terms but not this difference. Add it under **Chosen**, naming `tests/test_flow_walker.py`'s pending-`Call` case as the suite that pins it.

## Nice to Have
- `task_10_plan.md`: `test_p1_open_keeps_a_p2_loop_step_carrying_the_p1_passage_usable` becomes a saved-`Call` case. After that, no case reaches `_usable`'s `LedgerPassage(_P1) not in action.passed` clause: a `ui_writer` `Dispatch` reached through `flip_p1` no longer carries the `P1` passage. Either say the clause is now unreachable in run mode, or keep a case that covers it.
