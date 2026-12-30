"""The per-set safety contract: `clear_set`, checked before anything of a set goes out.

The rule: `clear_set` asks `stop_requested` once per member, dispatch or call, before anything
else; then `pause_requested(members)` once, handed the set itself, unless `pause_exempt`; then
checks the set's dispatches against
`ExecutionLimits.dispatch_cap`, halting when `counter.total()` plus the number of `Dispatch`
members would pass it. A `Call` is never counted against the cap, and a set with no dispatch skips
the cap check. The first check that fails returns its `Halt`, and `None` means the set may go
out. This is the order of `docs/flow-graph-walker.md` → `### Item 4` → **On the script-driven
path.** No halt ever sends part of a set. `clear_set` only checks and never calls
`DispatchCounter.increment`. A STOP or PAUSE raised while a set is out is honoured by the next
`clear_set`, so a running set is never cancelled. A retry pass is a set like any other. An empty
set is refused with `ValueError`.

Deliberately not covered:

- Counting each launch and taking its number as the `Launch.seq`: `execute_set`'s.
- Where STOP and PAUSE live and where the counter is kept: the host's, through `RunSignals` and
  `DispatchCounter`.
- Which set is exempt from PAUSE: the caller's (graphscene.engine.run_loop).
"""

from collections.abc import Sequence

from graphscene.model.run_control import DispatchCounter, ExecutionLimits, Halt, RunSignals
from graphscene.model.walk_actions import Call, Dispatch


def clear_set(
    members: Sequence[Dispatch | Call],
    signals: RunSignals,
    counter: DispatchCounter,
    limits: ExecutionLimits,
    *,
    pause_exempt: bool = False,
) -> Halt | None:
    n = len(members)
    if n == 0:
        raise ValueError("clear_set: a set holds at least one dispatch")
    stop = False
    for _ in members:
        if signals.stop_requested():
            stop = True
    if stop:
        return Halt("stop", f"stop requested before a set of {n}")
    if not pause_exempt and signals.pause_requested(members):
        return Halt("pause", f"pause requested before a set of {n}")
    dispatches = [m for m in members if isinstance(m, Dispatch)]
    cap = limits.dispatch_cap
    if cap is not None and dispatches:
        total = counter.total()
        k = len(dispatches)
        if total + k > cap:
            nodes = ", ".join(d.node for d in dispatches)
            return Halt(
                "cap", f"{total} dispatched; a set of {k} ({nodes}) would pass the cap {cap}"
            )
    return None
