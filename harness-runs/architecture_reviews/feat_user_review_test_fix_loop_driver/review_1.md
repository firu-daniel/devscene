# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_10_plan.md` — the flow host's conventions document goes stale on which row takes `fix_unfinished`, and no task records that.** Raised against: "pass `fix_unfinished=request.fix_unfinished` beside `worked_in_this_drive=request.row_ran`". `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` lists the facts `run_engine` alone sets on `EngineRequest` and the row each one goes to. It says `fix_unfinished` and `fixes_planned` are "both handed the fix row". After Task 10, `fix_unfinished` also goes to the user-review Run gates row. That is still inside the rule's exception, because `fix_unfinished` is one of the facts the rule allows, so this is not a state-placement violation. But the bullet no longer lists every row that takes the fact. The last time a fact was added to this row (`row_ran`), the document was edited by hand. Task 14 still says the document "is no task's (it is recorded as stale instead)", and no task says who records it or how. This was raised in round 0 and has not been addressed. Fix: Task 10's Work should have its implementer raise a `stale-rule` flag naming that bullet, so a supervised `/devscene:analyze` re-run or a hand edit picks it up.

2. **`task_6_plan.md` — the rename to `pending_nodes` still collides with a local of the same name in `host/loop_run.py`.** Raised against: "rename `_RERUN_WHOLE_NODES` to `RERUN_WHOLE_NODES` and `_pending_nodes` to `pending_nodes`, updating their uses in the module". In `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`, the existing line `pending_nodes = await _pending_nodes(walker)` becomes a call on the local tuple once the rename is applied mechanically. Fix: have the Work bullet also rename that local (for example to `pending`). Confirmed by reading the module; no probe was run. This is outside the architecture lens, so it is not gating. It was raised in round 0 and is still open.

## Incidental findings (not gating)

- Checked by reading: the plan adds no import from `records` into `host`, and no import from `host` into `commands`. The new host-to-host imports (`open_review_gates` → `fix_loop`, `review_gates_exits` → `fix_loop`, `review_gate_fixes` → `loop_run`, `drive_start`, `fix_item_entry`) form no cycle with the current imports of `fix_loop.py`, `loop_run.py` and `layer_reviews.py`. Task 1's `TEST_FIX_POINT_REVIEWS_DIRECTORY` is the only spelling of that folder name in `devscene-flow-host/`. The shipped graph has two copies, `cli/templates/scripts/flows/` and `scripts/flows/`, and Tasks 8 and 17 each cover one.
