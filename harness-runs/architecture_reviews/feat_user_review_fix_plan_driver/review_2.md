# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix

- **`task_18_plan.md` — the decision to widen GraphScene's check 9 has no place in the developer documents.** Task 19 changes a rule of the generic library so that function nodes may stand between a review loop's writer and its round. Task 18 records "the decisions behind driven fix planning with their reasons", but its **Depends on** still reads "Tasks 1 to 17" and its **Cover** list does not name this decision. Source: `.claude/context/conventions.md` → `### Where a new responsibility goes`, the row "a measured fact or a decision of record", which goes in `docs/`. Add Task 19 to **Depends on**, and add the widened check with its reason (the draft is committed before its review) to the **Cover** list. Gate 3's paragraph in `docs/development.md` stays true as it is.

## Incidental findings (not gating)

- `graphscene/src/graphscene/engine/static_check.py` → `_stray_edges` reports a skip into a review loop's round only when the skipping node is a `DispatchNode`. A function node's skip into the round is not reported, although `_walked` counts a function node's skips. The gap exists today, and Task 19 does not mention it while its goal says the check keeps "refusing every other way into the round". Found by reading the code, not by running a graph.
