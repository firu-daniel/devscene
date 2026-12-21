"""`start_round_fixes`: the start of a drive of a user-review round's test fixes, entering the fix
loop from the round's Run gates row.

The rule: the start is `host/loop_run.py` → `start_fix_drive`, called with `fix_unfinished` as
its `unfinished`, and its answer is returned unchanged: `True` when it restored the run copy and
the fix's files, so the caller starts the walk again rather than continuing a saved step; `False`
when it only published what landed. `parked_node` is the node of the answered park the drive goes
on from, `None` when there is none.

Deliberately not covered:
- Whether a drive enters the fix loop at all, and the node it enters at: the caller's.
- Whether an earlier drive left a fix unfinished: the caller's, in `fix_unfinished`.
"""

from collections.abc import Callable, Mapping
from pathlib import Path

from devscene_flow_host.host.loop_run import start_fix_drive
from devscene_flow_host.host.observations import Observations


async def start_round_fixes(
    *,
    parked_node: str | None,
    fix_unfinished: bool,
    worktree: Path,
    main_repo: Path,
    state_dir: str,
    branch: str,
    environ: Mapping[str, str],
    narrate: Callable[[str], None],
    observations: Observations,
) -> bool:
    return await start_fix_drive(
        parked_node=parked_node,
        unfinished=fix_unfinished,
        worktree=worktree,
        main_repo=main_repo,
        state_dir=state_dir,
        branch=branch,
        environ=environ,
        narrate=narrate,
        observations=observations,
    )
