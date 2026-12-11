"""The rule this file exists to enforce: `read_gate_lane` answers a gate round's lane as
`run-test-suite.sh` → `wait_for_verdict` does on one pass — a verdict first, then a heartbeat no
older than 30 seconds as `pending`, then the verdict once more, else `no_run` — and
`gate_lane_dir` composes the lane as `hr_test_run_lane_dir` does; `gate_log_path` is
`run-test-suite.sh` → `THE LOG IS VERSIONED PER ROUND`'s log, and `earlier_gate_logs` keeps each
earlier round's log that exists. Its two mirrored constants equal
`harness-run-lib.sh`'s assignments.

Every lane file is planted under `tmp_path` and `now` is passed explicitly; every expected value
is a literal written from the rules in the task plan, never taken from the output of the code
under test.

Deliberately not covered:
- A `.running` whose `stat` raises other than a missing file, which propagates unwrapped: no
  portable way to plant one under `tmp_path`.
- The second verdict read after a stale heartbeat: no way to rename a file in between two reads
  without hooking the code under test.
"""

import os
import re
from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.gate_lane import (
    GATE_RUN_STALE_SECONDS,
    LANE_DIRECTORY,
    GateLane,
    earlier_gate_logs,
    gate_label,
    gate_lane_dir,
    gate_log_path,
    read_gate_lane,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_LIB = "cli/templates/scripts/lib/harness-run-lib.sh"
_NOW = 1_000_000.0


def _lane(root: Path) -> Path:
    lane = root / "harness-runs" / "test_run_logs" / "b"
    lane.mkdir(parents=True, exist_ok=True)
    return lane


def _plant_verdict(root: Path, data: bytes) -> None:
    (_lane(root) / "task_round_1.verdict").write_bytes(data)


def _plant_heartbeat(root: Path, mtime: float) -> None:
    path = _lane(root) / "task_round_1.running"
    path.write_text("4242\n", encoding="utf-8")
    os.utime(path, (mtime, mtime))


def _read(root: Path) -> GateLane:
    return read_gate_lane(root, "harness-runs", "b", "task_round_1", now=_NOW)


def test_a_pass_verdict_is_pass(tmp_path: Path) -> None:
    _plant_verdict(tmp_path, b"pass\n")
    assert _read(tmp_path) == GateLane(kind="pass", line="pass")


def test_a_fail_verdict_carries_the_whole_line(tmp_path: Path) -> None:
    _plant_verdict(tmp_path, b"fail harness-runs/test_run_logs/b/task_round_1.log\n")
    assert _read(tmp_path) == GateLane(
        kind="fail", line="fail harness-runs/test_run_logs/b/task_round_1.log"
    )


def test_a_verdict_answers_before_a_fresh_heartbeat(tmp_path: Path) -> None:
    _plant_heartbeat(tmp_path, _NOW)
    _plant_verdict(tmp_path, b"pass\n")
    assert _read(tmp_path) == GateLane(kind="pass", line="pass")


@pytest.mark.parametrize("data", [b"fail \n", b"passed\n", b"", b"PASS\n"])
def test_a_malformed_verdict_is_a_record_error(tmp_path: Path, data: bytes) -> None:
    _plant_verdict(tmp_path, data)
    path = tmp_path / "harness-runs/test_run_logs/b/task_round_1.verdict"
    with pytest.raises(RecordError) as raised:
        _read(tmp_path)
    assert str(raised.value) == f"'{path}' holds no verdict line"


def test_a_fresh_heartbeat_is_pending(tmp_path: Path) -> None:
    _plant_heartbeat(tmp_path, _NOW - 3)
    assert _read(tmp_path) == GateLane(kind="pending", line=None)


def test_a_heartbeat_in_the_future_is_pending(tmp_path: Path) -> None:
    _plant_heartbeat(tmp_path, _NOW + 100)
    assert _read(tmp_path) == GateLane(kind="pending", line=None)


def test_a_heartbeat_aged_exactly_30_is_pending(tmp_path: Path) -> None:
    _plant_heartbeat(tmp_path, _NOW - 30)
    assert _read(tmp_path) == GateLane(kind="pending", line=None)


def test_a_heartbeat_aged_31_with_no_verdict_is_no_run(tmp_path: Path) -> None:
    _plant_heartbeat(tmp_path, _NOW - 31)
    assert _read(tmp_path) == GateLane(kind="no_run", line=None)


def test_neither_file_is_no_run(tmp_path: Path) -> None:
    assert _read(tmp_path) == GateLane(kind="no_run", line=None)


def test_a_branch_with_a_slash_names_its_lane_with_a_dash(tmp_path: Path) -> None:
    assert gate_lane_dir(tmp_path, "harness-runs", "feat/x") == (
        tmp_path / "harness-runs/test_run_logs/feat-x"
    )


def test_an_empty_branch_is_a_record_error(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as raised:
        gate_lane_dir(tmp_path, "harness-runs", "")
    assert str(raised.value) == (
        f"'{tmp_path / 'harness-runs/test_run_logs'}': no branch to name a gate lane by"
    )


def test_the_label_is_the_gate_key_and_round() -> None:
    assert gate_label("task", 2) == "task_round_2"


def test_the_log_path_sanitizes_a_slash_in_the_branch() -> None:
    assert gate_log_path("state", "feat/x", "task_round_3") == (
        "state/test_run_logs/feat-x/task_round_3.log"
    )


def test_earlier_logs_keep_only_the_rounds_whose_log_exists(tmp_path: Path) -> None:
    lane = tmp_path / "state/test_run_logs/feat-x"
    lane.mkdir(parents=True)
    (lane / "task_round_1.log").write_text("round 1\n", encoding="utf-8")
    assert earlier_gate_logs(tmp_path, "state", "feat/x", "task", 3) == (
        "state/test_run_logs/feat-x/task_round_1.log",
    )


def test_round_one_has_no_earlier_log(tmp_path: Path) -> None:
    assert earlier_gate_logs(tmp_path, "state", "feat/x", "task", 1) == ()


def test_the_constants_mirror_the_bash_library() -> None:
    text = (_REPO_ROOT / _LIB).read_text(encoding="utf-8")
    stale = re.search(r"^HR_TEST_RUN_STALE_SECONDS=(\S+)$", text, re.MULTILINE)
    subdir = re.search(r"^HR_TEST_RUN_LOG_SUBDIR='([^']*)'$", text, re.MULTILINE)
    message = (
        f"{_LIB} → HR_TEST_RUN_STALE_SECONDS / HR_TEST_RUN_LOG_SUBDIR must equal "
        "devscene-flow-host/src/devscene_flow_host/records/gate_lane.py → "
        "GATE_RUN_STALE_SECONDS / LANE_DIRECTORY"
    )
    assert stale is not None and subdir is not None, message
    assert (int(stale.group(1)), subdir.group(1)) == (GATE_RUN_STALE_SECONDS, LANE_DIRECTORY), (
        message
    )
