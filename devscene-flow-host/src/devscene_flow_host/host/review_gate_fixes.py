"""`start_round_fixes`: the start of a drive of a user-review round's test fixes, entering the fix
loop from the round's Run gates row, by `host/loop_run.py`'s rules for the round's fixes.

The rule: an untracked file may be a person's, so the run copy is restored only after an
interrupted fix or before a fix runs again whole. `parked_node` is the node of the answered park
the drive goes on from, `None` when there is none:
- `parked_node` set and not in `loop_run.RERUN_WHOLE_NODES`: `publish_landed` alone, every file
  left as it is, then `Observations.note_restore(None)`; `False`.
- otherwise, with `fix_unfinished` or `parked_node` in `RERUN_WHOLE_NODES`: `prepare_drive` with
  `keep_walk=False`, `job_checkout` when `HARNESS_JOB_MODE` is `1`, then
  `host/fix_item_entry.py` → `restore_fix_files`, narrated as `loop_run.RESTORED_FIX_FILES` when
  it changed a file; `True`. The fix's untracked review files stay, so its layer's review count
  holds.
- otherwise: `publish_landed` alone and `note_restore(None)`; `False`.
`True` means the caller starts the walk again rather than continuing a saved step.
The push and restore scripts are the main checkout's, never the run copy's.

Deliberately not covered:
- Whether a drive enters the fix loop at all, and the node it enters at: the caller's.
- Whether an earlier drive left a fix unfinished: the caller's, in `fix_unfinished`.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path

from devscene_flow_host.host.drive_start import (
    prepare_drive,
    publish_landed,
    restore_script_path,
)
from devscene_flow_host.host.fix_item_entry import restore_fix_files
from devscene_flow_host.host.loop_run import JOB_MODE_ENV, RERUN_WHOLE_NODES, RESTORED_FIX_FILES
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import push_script_path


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
    push_script = push_script_path(main_repo)
    rerun_whole = parked_node is not None and parked_node in RERUN_WHOLE_NODES
    if rerun_whole or (parked_node is None and fix_unfinished):
        await prepare_drive(
            push_script=push_script,
            restore_script=restore_script_path(main_repo),
            worktree=worktree,
            keep_walk=False,
            narrate=narrate,
            observations=observations,
            job_checkout=environ.get(JOB_MODE_ENV) == "1",
        )
        restored = await asyncio.to_thread(restore_fix_files, worktree, state_dir, branch)
        if restored:
            narrate(RESTORED_FIX_FILES.format(count=len(restored), state_dir=state_dir))
        return True
    await publish_landed(push_script, worktree, narrate, observations)
    observations.note_restore(None)
    return False
