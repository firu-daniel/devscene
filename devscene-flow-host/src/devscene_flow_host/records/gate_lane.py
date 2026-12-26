"""Reads a gate round's lane as `run-test-suite.sh --wait` answers from it.

The rule: `read_gate_lane` answers as `cli/templates/scripts/run-test-suite.sh` → `wait_for_verdict`
does on one pass, with `run_alive` and `emit_verdict`. A `.verdict` present answers first: `pass`
is `pass`, `fail ` followed by at least one character is `fail`, and any other text is a
`RecordError`. Else a `.running` whose heartbeat age is at most `GATE_RUN_STALE_SECONDS` is
`pending`. Else `.verdict` is read once more, because the worker renames it into place before it
removes `.running`, and with none the answer is `no_run`. The age is `hr_heartbeat_age`'s, clamped
at 0 for an mtime in the future. `gate_lane_dir` composes the lane as `hr_test_run_lane_dir` with
`hr_sanitize_branch` does (`cli/templates/scripts/lib/harness-run-lib.sh`). `gate_log_path` is the
repo-relative `<label>.log` in that lane for label `gate_label(gate_key, j)`, the shape
`run-test-suite.sh`'s header comment opening `THE LOG IS VERSIONED PER ROUND` states, and
`gate_commit_path` and `gate_verdict_path` are the repo-relative `<label>.commit` and
`<label>.verdict` in the same lane for the same label. A verdict file is judged as bytes with every
trailing newline removed, as `$(cat …)` removes them.
These functions return values and decide nothing about the walk.

Deliberately not covered:
- The wait slice: the caller polls, so one call is one pass of `wait_for_verdict`'s loop.
- The `.commit` reuse (`verdict_reusable`): that is the launcher's, never the wait form's.
- The NUL bytes `$(cat …)` drops from a verdict file.
"""

import math
import os
from dataclasses import dataclass
from pathlib import Path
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
    return lanes / branch.replace("/", "-")


def gate_label(gate_key: str, gate_round: int) -> str:
    return f"{gate_key}_round_{gate_round}"


def gate_log_path(state_dir: str, branch: str, gate_key: str, j: int) -> str:
    # An empty root keeps `gate_lane_dir`'s composition while leaving the path repo-relative.
    return (gate_lane_dir(Path(), state_dir, branch) / f"{gate_label(gate_key, j)}.log").as_posix()


def gate_commit_path(state_dir: str, branch: str, gate_key: str, j: int) -> str:
    return (
        gate_lane_dir(Path(), state_dir, branch) / f"{gate_label(gate_key, j)}.commit"
    ).as_posix()


def gate_verdict_path(state_dir: str, branch: str, gate_key: str, j: int) -> str:
    return (
        gate_lane_dir(Path(), state_dir, branch) / f"{gate_label(gate_key, j)}{VERDICT_SUFFIX}"
    ).as_posix()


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
