# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- **`task_11_plan.md`: the step-mode rule for a saved pending `Call` is placed in the `commands` layer.** In Task 11, `commands/flow_walker.py` → `_step` gets a branch: when `current_step` returns a `Call`, the command calls `record_outcome(..., step_mode_outcome(call), node=call.node, carried_in=call.passed)`. `_step` then decides how the walk moves on, not just which verb maps to which host entry point. `.claude/context/devscene-flow-host.md` → `## The internal layers` gives "the harness's rules over its records" to `host`. It gives `commands` "locating and loading the graph file, rendering a `Step` or a refusal, and the exit status", and says a new piece of work "lands in the layer its work belongs to". The import direction is still correct: `commands` → `host.calls` / `host.round_gates`. The plan also keeps `current_step` lock-free for `planning_entry`, which is why this goes in the command. But the pass-through rule now sits in two layers: `pass_calls` in `host` for `start`/`next`, and the command for `current`. Put a host entry point beside `current_step` (for example in `host/re_entry.py` or `host/calls.py`) that does "current, passing a saved `Call` through under `record_outcome`'s locks". The command's `current` verb then calls that one function. `current_step` stays as Task 10 needs it.

## Incidental findings (not gating)
- Round 1's Should Fix on `current_step` taking locks no longer applies. The revised Task 11 keeps `re_entry.current_step` lock-free and write-free. So `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` (*"`current_step` takes neither"*) stays true, and the new `git grep` verification in Task 11 checks it.
