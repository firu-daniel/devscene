"""A row's opening, run before its walk is entered: publish a landed commit, then restore the run
copy to its last commit. The restore may run once per row, so more than once in a drive.

The rule:
- `prepare_drive` publishes first, through `publish_landed`, which a row that never restores calls
  alone. It runs `push_points.push_branch`, the callable the push nodes use: `pushed` narrates
  `publish: pushed`; `failed` narrates `publish: <line>` and adds a `silent-failure` observation;
  `held` narrates `publish: push held — <paths>` and raises `HeldPushError` with those paths before
  any restore; `gone` and `refused` raise `PushPointError` before any restore, `gone` naming the
  remote's deletion of the branch.
- Then, unless `keep_walk` — the saved walk sits at an answered function-node park — it restores.
  A restore that changed anything narrates its line and returns `discard_walk=True`, so the entry
  is rebuilt from the ledger; any other restore returns `False`. With `keep_walk` it narrates
  `restore: kept for an answered function-node park` and never runs the restore script.
- Every call that gets past the publish and does not raise calls `Observations.note_restore`: with
  the restore's line when it changed something, with `None` when it changed nothing or was skipped
  for `keep_walk`. `Observations.start` runs before any row, so the sessions a killed drive left
  running are known by then.
- `restore_script_path` is the one place the main checkout's restore script is resolved:
  `<main_repo>/<scriptsDir>/restore-run-copy.sh`, `scriptsDir` read through `read_config`.
- `restore_run_copy` runs `bash <script> <worktree>`, or `bash <script> --job <worktree>` with
  `job_checkout`, one fixed argument vector with no shell, its working directory the worktree,
  stdin from `DEVNULL`, stdout and stderr captured; on `asyncio.CancelledError` the child is
  killed and awaited, and the cancellation re-raised. Exit `0` with the one stdout
  line `restored: none` or `restored: not a run copy` is `changed=False`, `restored: <t> tracked,
  <u> untracked` is `changed=True`; any other exit or stdout raises `RestoreError` naming the exit
  and the script's last `restore-run-copy.sh: ` line. The line shapes are owned by
  `restore-run-copy.sh`'s header.
- `job_checkout` only asks for a job's own checkout, which is the main one, to be restored: the
  script decides from the run registry, and refuses when no running record names that checkout.
- `RestoreError` is a `CommitPointError`, which the planning driver already reports as a fault.

Deliberately not covered:
- Whether the saved walk is at an answered function-node park: `host/planning_entry.py`'s,
  passed in as `keep_walk`.
- The pin and the rebuild-from-ledger rule, which belong to the Driver-shape item.
- A target that is not a run copy: `restore-run-copy.sh` judges it and answers
  `restored: not a run copy`; nothing here runs git or a removal against the run copy.
"""

import asyncio
import contextlib
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.host.commit_points import CommitPointError
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import (
    PUBLISH_GONE,
    PUBLISH_REFUSED,
    HeldPushError,
    PushPointError,
    push_branch,
)
from devscene_flow_host.records.config import read_config

RESTORE_SCRIPT: Final = "restore-run-copy.sh"
_JOB_FLAG: Final = "--job"
_LINE_PREFIX: Final = "restore-run-copy.sh: "
_UNCHANGED: Final = ("restored: none", "restored: not a run copy")
_CHANGED: Final = re.compile(r"restored: [0-9]+ tracked, [0-9]+ untracked")
KEPT_LINE: Final = "restore: kept for an answered function-node park"


class RestoreError(CommitPointError):
    """The restore failed or answered outside its stated lines; the message is one line."""


@dataclass(frozen=True)
class RestoreResult:
    changed: bool
    line: str


@dataclass(frozen=True)
class DriveStart:
    discard_walk: bool


def restore_script_path(main_repo: Path) -> Path:
    return main_repo / read_config(main_repo).scripts_dir / RESTORE_SCRIPT


async def restore_run_copy(
    script: Path, worktree: Path, *, job_checkout: bool = False
) -> RestoreResult:
    process = await asyncio.create_subprocess_exec(
        "bash",
        str(script),
        *((_JOB_FLAG,) if job_checkout else ()),
        str(worktree),
        cwd=worktree,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, stderr = await process.communicate()
    except asyncio.CancelledError:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
        await process.wait()
        raise
    rc = 0 if process.returncode is None else process.returncode
    out = stdout.decode("utf-8", errors="replace").splitlines()
    if rc == 0 and len(out) == 1:
        if out[0] in _UNCHANGED:
            return RestoreResult(False, out[0])
        if _CHANGED.fullmatch(out[0]):
            return RestoreResult(True, out[0])
    own = [
        line
        for line in out + stderr.decode("utf-8", errors="replace").splitlines()
        if line.startswith(_LINE_PREFIX)
    ]
    cause = own[-1] if own else "no restore-run-copy.sh: line"
    if rc == 0:
        raise RestoreError(f"{RESTORE_SCRIPT} exited 0 with no result line it states: {cause}")
    raise RestoreError(f"{RESTORE_SCRIPT} exited {rc}: {cause}")


async def publish_landed(
    push_script: Path,
    worktree: Path,
    narrate: Callable[[str], None],
    observations: Observations,
) -> None:
    pushed = await push_branch(push_script, worktree)
    if pushed.kind == "pushed":
        narrate("publish: pushed")
    elif pushed.kind == "failed":
        narrate(f"publish: {pushed.line}")
        observations.add(
            "silent-failure",
            "The drive start could not publish a landed commit",
            pushed.line,
            "the landed commit stays unpushed until the walk's next push",
        )
    elif pushed.kind == "held":
        narrate(f"publish: push held — {', '.join(pushed.held_paths)}")
        raise HeldPushError(pushed.held_paths)
    elif pushed.kind == "gone":
        raise PushPointError(PUBLISH_GONE.format(line=pushed.line))
    else:
        raise PushPointError(PUBLISH_REFUSED.format(line=pushed.line))


async def prepare_drive(
    *,
    push_script: Path,
    restore_script: Path,
    worktree: Path,
    keep_walk: bool,
    narrate: Callable[[str], None],
    observations: Observations,
    job_checkout: bool = False,
) -> DriveStart:
    await publish_landed(push_script, worktree, narrate, observations)
    if keep_walk:
        narrate(KEPT_LINE)
        observations.note_restore(None)
        return DriveStart(discard_walk=False)
    restored = await restore_run_copy(restore_script, worktree, job_checkout=job_checkout)
    observations.note_restore(restored.line if restored.changed else None)
    if restored.changed:
        narrate(restored.line)
        return DriveStart(discard_walk=True)
    return DriveStart(discard_walk=False)
