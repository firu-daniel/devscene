"""Reads a gate round's lane as `run-test-suite.sh --wait` answers from it.

The rule: `read_gate_lane` answers as `cli/templates/scripts/run-test-suite.sh` → `wait_for_verdict`
does on one pass, with `run_alive` and `emit_verdict`. A `.verdict` present answers first: `pass`
is `pass`, `fail ` followed by at least one character is `fail`, and any other text is a
`RecordError`. Else a `.running` whose heartbeat age is at most `GATE_RUN_STALE_SECONDS` is
`pending`. Else `.verdict` is read once more, because the worker renames it into place before it
removes `.running`, and with none the answer is `no_run`. The age is `hr_heartbeat_age`'s, clamped
at 0 for an mtime in the future. `gate_lane_dir` composes the lane as `hr_test_run_lane_dir` with
`hr_sanitize_branch` does (`cli/templates/scripts/lib/harness-run-lib.sh`). `gate_log_path` is the
repo-relative `<state_dir>/test_run_logs/<sanitized branch>/<label>.log` that
`cli/templates/scripts/run-test-suite.sh` → `THE LOG IS VERSIONED PER ROUND` names and
`plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` binds as `<log>`; both
paths sanitize the branch through `_sanitized_branch`. `earlier_gate_logs` is G.2's `Earlier logs:`:
the log of each round 1 to `j - 1`, ascending, kept only where it is a file. A verdict file is
judged as bytes with every trailing newline removed, as `$(cat …)` removes them. These functions
return values and decide nothing about the walk.

Deliberately not covered:
- The wait slice: the caller polls, so one call is one pass of `wait_for_verdict`'s loop.
- The `.commit` reuse (`verdict_reusable`): that is the launcher's, never the wait form's.
- The NUL bytes `$(cat …)` drops from a verdict file.
- An empty branch in `gate_log_path` and `earlier_gate_logs`: only `gate_lane_dir` refuses one.
"""

import math
import os
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final, Literal

from devscene_flow_host.records.errors import RecordError

# `HR_TEST_RUN_LOG_SUBDIR` and `HR_TEST_RUN_STALE_SECONDS` in `harness-run-lib.sh`.
LANE_DIRECTORY: Final = "test_run_logs"
GATE_RUN_STALE_SECONDS: Final = 30
RUNNING_SUFFIX: Final = ".running"
VERDICT_SUFFIX: Final = ".verdict"
PASS_LINE: Final = "pass"
FAIL_PREFIX: Final = "fail "

_PASS_BYTES: Final = PASS_LINE.encode()
_FAIL_BYTES: Final = FAIL_PREFIX.encode()

GateLaneKind = Literal["pass", "fail", "pending", "no_run"]


@dataclass(frozen=True)
class GateLane:
    kind: GateLaneKind
    line: str | None


def gate_lane_dir(repo_root: Path, state_dir: str, branch: str) -> Path:
    lanes = repo_root / state_dir / LANE_DIRECTORY
    if not branch:
        raise RecordError(f"'{lanes}': no branch to name a gate lane by")
    return lanes / _sanitized_branch(branch)


def _sanitized_branch(branch: str) -> str:
    return branch.replace("/", "-")


def gate_label(gate_key: str, gate_round: int) -> str:
    return f"{gate_key}_round_{gate_round}"


def gate_log_path(state_dir: str, branch: str, label: str) -> str:
    return PurePosixPath(
        state_dir, LANE_DIRECTORY, _sanitized_branch(branch), f"{label}.log"
    ).as_posix()


def earlier_gate_logs(
    repo_root: Path, state_dir: str, branch: str, gate_key: str, j: int
) -> tuple[str, ...]:
    logs = (gate_log_path(state_dir, branch, gate_label(gate_key, i)) for i in range(1, j))
    return tuple(log for log in logs if (repo_root / log).is_file())


def _verdict(path: Path) -> GateLane | None:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return None
    line = raw.rstrip(b"\n")
    if line == _PASS_BYTES:
        return GateLane(kind="pass", line=PASS_LINE)
    if line.startswith(_FAIL_BYTES) and len(line) > len(_FAIL_BYTES):
        return GateLane(kind="fail", line=line.decode("utf-8", errors="backslashreplace"))
    raise RecordError(f"'{path}' holds no verdict line")


def _heartbeat_fresh(path: Path, now: float) -> bool:
    try:
        mtime = os.stat(path).st_mtime
    except FileNotFoundError:
        return False
    return max(0, math.floor(now - mtime)) <= GATE_RUN_STALE_SECONDS


def read_gate_lane(
    repo_root: Path, state_dir: str, branch: str, label: str, *, now: float
) -> GateLane:
    lane = gate_lane_dir(repo_root, state_dir, branch)
    verdict_path = lane / f"{label}{VERDICT_SUFFIX}"
    found = _verdict(verdict_path)
    if found is not None:
        return found
    if _heartbeat_fresh(lane / f"{label}{RUNNING_SUFFIX}", now):
        return GateLane(kind="pending", line=None)
    found = _verdict(verdict_path)
    if found is not None:
        return found
    return GateLane(kind="no_run", line=None)
