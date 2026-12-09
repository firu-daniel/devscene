# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix

1. **Story index (`feat_run_gates_round_driver_story_plan.md`) — Scope register, disposition (i): D6 still reaches a ledger rule that has no row (carried from round 1).** The revision changed the register (the reason cells of rows 51 and 52), so the derivation duty was run in full this round. D1–D5, re-run verbatim, reach no site outside the register. Re-walking D6 under its *"a port's outputs"* surface still reaches `harness-runs/lessons.md` → `## Ports and parallel implementations` → *"A client-visible divergence from the implementation being ported is justified only by a task-prompt exclusion or an entry-point deferred-work marker naming what reverts it …"*. One divergence this rule covers: on a launcher refusal the driver parks a function failure at `gates`, where G.1 in the session takes the no-verdict-line `<escalate>` naming `Phase G gates`. Add the row with its `no-change` reason. No narrower or wider derivation entry is needed: D6 as stated reaches the site.

## Incidental findings (not gating)

- `task_10_plan.md`, **Names and tables.**: says the five outcomes are imported *"as `host/setup_functions.py` imports them"*. That module imports only `COMMITTED_OUTCOME` and `LANDED_WRONG_OUTCOME` (`from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME`). The import source the task names, `host/planning_functions.py`, is correct, so no implementer is misled.
- `task_12_plan.md`'s `consumed` rule uses `function_origin`, which falls back to the bare first word of `Raised by:` when that word is not `task_run_gates`. A pair raised under a bare node id equal to one of this graph's function nodes (`push`, for example) would also be consumed. `host/planning_entry.py` → `function_origin(graph, pair) is not None` is the existing precedent for exactly this filter, so this is a lead for the end-of-branch reviewers, not a finding.
