# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_4_plan.md` and `task_6_plan.md` — the node name `implement` still gets two owners.** Task 4's `FIX_LOOP_NODES` in `host/fix_loop.py` spells `implement`, and Task 6 adds `IMPLEMENT_NODE: Final = "implement"` to `host/gates_dispatch.py`. Task 4 forbids `fix_loop.py` from importing `gates_dispatch.py`, so it cannot take the name from there. `.claude/context/conventions.md` → `## Configuration is the source of truth, and it is read at run time` states that a shared constant's value "is imported from its owner rather than retyped", and `.claude/context/devscene-flow-host.md` → `## Shared code and constants` states the same for record literals. The loop's other node name that code reads, `PICK_NODE`, is owned by `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`.
   **Fix:** declare `IMPLEMENT_NODE` beside `PICK_NODE` in `host/entry_loop.py` (already a Task 3 target), and import it in `fix_loop.py`, `gates_dispatch.py` and `tests/core_agreement.py`. It is not a Must Fix: both spellings agree as planned, so no wrong result follows.
