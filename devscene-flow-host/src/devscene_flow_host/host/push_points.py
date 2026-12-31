"""The push a planning node runs apart from its commit: the main checkout's
`push-branch.sh`, its stdout read into one of five kinds.

The rule:
- `push_script_path` is the one place the main checkout's push script is resolved:
  `<main_repo>/<scriptsDir>/push-branch.sh`, `scriptsDir` read through `read_config`.
- `push_branch` runs `bash <script> [--hold-workflows] <worktree>`, one fixed argument vector with
  no shell, its working directory the worktree, stdin from `DEVNULL`, stdout and stderr both
  captured. The flag is passed unless `in_job()`: a push that changes a workflow file is `held` in a
  local run and `refused` in a GitHub job. On `asyncio.CancelledError` the child is
  killed and awaited, and the cancellation re-raised.
- It mirrors `commit-on-branch.sh` → `fe_push`; the line shapes are owned by `push-branch.sh`'s
  header. Each `push-branch.sh: ` stdout line is read, and the first rule that matches any line
  decides, in this order: `holding the push:` is `held`, carrying every `held workflow path:`
  value; `refusing to push: ` naming `commits to send` is `refused`; `no longer has` is `gone`;
  any other `refusing to push`, `— nothing to push`, `push failed for <branch>: …` or
  `push failed for <branch> after <n> attempts (see output above)` — never the
  `(attempt <k> of <n>); retrying` line, which a later `pushed` line may follow — or a non-zero
  exit, is `failed`; otherwise `pushed`. `line` is the first line the deciding rule matched — for a
  non-zero exit with no such line, `push-branch.sh exited <rc>`; for `pushed`, the last stdout
  line, or empty.
- `push_waiting_commits` calls `push_branch` once when `has_unpushed_commits` holds, and drops the
  result. No `Exception` leaves it and it reports nothing, because the caller's next push meets the
  same trouble and reports it.
- `HeldPushError` carries a held push out of a row, with the workflow files in `paths`. No function
  node raises it: an exception out of `FunctionHost.run` is a defect.
- `HeldPushLatch` is how a function node reports a held push of its landed commit: it calls `note`
  and returns its outcome. The row's runner creates one per drive of the row, hands it to its
  function host and its signals (`host/row_walk.py` → `HeldPushSignals`), and raises the error
  itself once the walk has paused. `held` never goes back to false.
- `HELD_PUSH_RAISER` is here, not in `host/held_push.py`: that module imports `host/run_exits.py`,
  which imports `host/planning_entry.py`, a reader of the name.

Deliberately not covered:
- Which outcome a `PushResult` routes to: `host/planning_functions.py`'s.
- Asking for the push by hand: `host/held_push.py`'s.
- The push itself, its retries, its credential scan and the refusal record: `push-branch.sh`'s.
- stderr, where git's own ref-status lines go: captured and never read.
"""

import asyncio
import contextlib
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

from devscene_flow_host.host.commit_points import HOLD_FLAG, CommitPointError
from devscene_flow_host.host.run_control import in_job
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.git_tracked import has_unpushed_commits

PUSH_SCRIPT: Final = "push-branch.sh"
HELD_PUSH_RAISER: Final = "held-push"
PUBLISH_GONE: Final = "publish: the remote deleted this run's branch: {line}"
PUBLISH_REFUSED: Final = "publish: refused: {line}"
_LINE_PREFIX: Final = "push-branch.sh: "
_HOLDING: Final = "holding the push:"
_HELD_PATH: Final = "held workflow path: "
_REFUSING: Final = "refusing to push"
_REFUSING_WITH_REASON: Final = "refusing to push: "
_SEND_SET: Final = "commits to send"
_GONE: Final = " no longer has "
_NOTHING_TO_PUSH: Final = " — nothing to push"
_PUSH_FAILED: Final = "push failed for "
_PUSH_FAILED_CAUSE: Final = ": "
_ATTEMPTS_EXHAUSTED: Final = " attempts (see output above)"

PushKind = Literal["pushed", "failed", "held", "gone", "refused"]


class PushPointError(CommitPointError):
    """A push point's call failed; the message is one line naming the call and its cause."""


class HeldPushError(Exception):
    """The run's commits change these workflow files, so only a push by hand can publish them."""

    def __init__(self, paths: tuple[str, ...] = ()) -> None:
        super().__init__(paths)
        self.paths = paths


class HeldPushLatch:
    def __init__(self) -> None:
        self._held = False

    @property
    def held(self) -> bool:
        return self._held

    def note(self) -> None:
        self._held = True


@dataclass(frozen=True)
class PushResult:
    kind: PushKind
    held_paths: tuple[str, ...]
    line: str


def push_script_path(main_repo: Path) -> Path:
    return main_repo / read_config(main_repo).scripts_dir / PUSH_SCRIPT


async def push_branch(script: Path, worktree: Path) -> PushResult:
    process = await asyncio.create_subprocess_exec(
        "bash",
        str(script),
        *([] if in_job() else [HOLD_FLAG]),
        str(worktree),
        cwd=worktree,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, _ = await process.communicate()
    except asyncio.CancelledError:
        with contextlib.suppress(ProcessLookupError):
            process.kill()
        await process.wait()
        raise
    rc = process.returncode
    return _classify(stdout.decode("utf-8", errors="replace").splitlines(), 0 if rc is None else rc)


async def push_waiting_commits(main_repo: Path, worktree: Path) -> None:
    """Best effort and silent: the caller's next push reports the same trouble."""
    with contextlib.suppress(Exception):
        if await asyncio.to_thread(has_unpushed_commits, worktree):
            await push_branch(push_script_path(main_repo), worktree)


def _classify(lines: list[str], rc: int) -> PushResult:
    own = [line for line in lines if line.startswith(_LINE_PREFIX)]

    def body(line: str) -> str:
        return line[len(_LINE_PREFIX) :]

    holding = next((line for line in own if body(line).startswith(_HOLDING)), None)
    if holding is not None:
        held = tuple(
            body(line)[len(_HELD_PATH) :] for line in own if body(line).startswith(_HELD_PATH)
        )
        return PushResult("held", held, holding)
    refused = next(
        (
            line
            for line in own
            if body(line).startswith(_REFUSING_WITH_REASON) and _SEND_SET in line
        ),
        None,
    )
    if refused is not None:
        return PushResult("refused", (), refused)
    gone = next((line for line in own if _GONE in body(line)), None)
    if gone is not None:
        return PushResult("gone", (), gone)
    failed = next(
        (
            line
            for line in own
            if _REFUSING in body(line)
            or line.endswith(_NOTHING_TO_PUSH)
            or (
                body(line).startswith(_PUSH_FAILED)
                and (_PUSH_FAILED_CAUSE in body(line) or line.endswith(_ATTEMPTS_EXHAUSTED))
            )
        ),
        None,
    )
    if failed is not None:
        return PushResult("failed", (), failed)
    if rc != 0:
        return PushResult("failed", (), f"{PUSH_SCRIPT} exited {rc}")
    return PushResult("pushed", (), lines[-1] if lines else "")
