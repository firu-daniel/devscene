"""The rule this module exists to enforce: it stands in for the main checkout's
`launch-sandboxed-gates.sh`, and for the run copy's `run-test-suite.sh` run form, which the driver
starts itself on `in-session`, each played one scripted step per invocation, and writes a gate
lane's `.running` and `.verdict` exactly as `run-test-suite.sh`'s worker does — `.running` holding
the writer's PID, `.verdict` renamed into place whole from `.verdict.tmp`, then `.running` removed.

`plant_launcher` writes the main checkout's `devscene.config.json` and an executable
`<scriptsDir>/launch-sandboxed-gates.sh` that runs this file under `sys.executable -I`, so
a received `PYTHONHOME` or `PYTHONPATH` is recorded rather than breaking the fake. Each
invocation appends its argument vector, space-joined, as one line of the record file
`plant_launcher` returns, writes the environment it received, as one JSON object, to `environ.json`
beside that file, and plays the next step. `received_environ` returns the last invocation's, given
the record file. `plant_suite` does the same for `<worktree>/<SCRIPTS_DIR>/run-test-suite.sh`, with
a record, environment and steps of its own, and writes no configuration. The steps:
- `pending(line, after)`: `.running` now and `pending` with exit 3; with a `line`, `.verdict`
  holding it after `after` of `POLL_SLICE_SECONDS` slices — at once when `after` is 0, else from a
  detached writer. The fake cannot see the driver's reads, so a poll here is one slice.
- `pending_dead()`: `pending` with exit 3 and no `.running`.
- `in_session()`, the launcher's: `in-session` with exit 4.
- `reused()`, the suite's: the line of the `.verdict` already in the lane, left as it is, with exit
  0 for `pass` and 1 for any other.
- `refuse(reason)`: nothing on stdout, `<script name>: <reason>` on stderr, exit 2.
With no step left it refuses with `NO_STEP_REASON`.

`finish_once_joined` ends a live round only after the driver has read it as live, so a case can show
a round joined without racing its verdict.
"""

import json
import os
import subprocess
import sys
import time
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal

from devscene_flow_host.records.gate_lane import GateLane, gate_lane_dir, read_gate_lane

if TYPE_CHECKING:
    import pytest

SCRIPTS_DIR: Final = "scripts"
POLL_SLICE_SECONDS: Final = 0.05
NO_STEP_REASON: Final = "fake_launcher: no step left"
_DELIVER: Final = "--deliver"

StepKind = Literal["pending", "pending_dead", "in_session", "reused", "refuse"]


@dataclass(frozen=True)
class LauncherStep:
    kind: StepKind
    line: str | None = None
    after: int = 0
    reason: str | None = None


def pending(line: str | None = None, after: int = 0) -> LauncherStep:
    return LauncherStep(kind="pending", line=line, after=after)


def pending_dead() -> LauncherStep:
    return LauncherStep(kind="pending_dead")


def in_session() -> LauncherStep:
    return LauncherStep(kind="in_session")


def reused() -> LauncherStep:
    return LauncherStep(kind="reused")


def refuse(reason: str) -> LauncherStep:
    return LauncherStep(kind="refuse", reason=reason)


def plant_launcher(
    main_repo: Path,
    worktree: Path,
    state_dir: str,
    branch: str,
    script: Sequence[LauncherStep],
) -> Path:
    main_repo.mkdir(parents=True, exist_ok=True)
    (main_repo / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "stateDir": state_dir, "scriptsDir": SCRIPTS_DIR}),
        encoding="utf-8",
    )
    lane = gate_lane_dir(worktree, state_dir, branch)
    return _plant(launcher_of(main_repo), ".fake_launcher", lane, script)


def plant_suite(
    worktree: Path, state_dir: str, branch: str, script: Sequence[LauncherStep]
) -> Path:
    lane = gate_lane_dir(worktree, state_dir, branch)
    return _plant(suite_of(worktree), ".fake_suite", lane, script)


def finish_once_joined(monkeypatch: "pytest.MonkeyPatch", line: str) -> None:
    """Writes verdict `line` right after each `pending` read the driver makes of a lane."""

    def read(repo_root: Path, state_dir: str, branch: str, label: str, *, now: float) -> GateLane:
        lane = read_gate_lane(repo_root, state_dir, branch, label, now=now)
        if lane.kind == "pending":
            verdict = gate_lane_dir(repo_root, state_dir, branch) / f"{label}.verdict"
            _write_whole(verdict, f"{line}\n")
        return lane

    monkeypatch.setattr("devscene_flow_host.host.gate_round.read_gate_lane", read)


def _plant(path: Path, play_directory: str, lane: Path, script: Sequence[LauncherStep]) -> Path:
    play = path.parent / play_directory
    play.mkdir(parents=True, exist_ok=True)
    record = play / "argv.log"
    record.write_text("", encoding="utf-8")
    spec = play / "spec.json"
    spec.write_text(
        json.dumps(
            {
                "name": path.name,
                "lane": str(lane),
                "record": str(record),
                "counter": str(play / "next"),
                "steps": [asdict(step) for step in script],
            }
        ),
        encoding="utf-8",
    )
    path.write_text(
        "#!/usr/bin/env bash\n"
        f"exec {_quote(sys.executable)} -I {_quote(str(Path(__file__).resolve()))} "
        f'{_quote(str(spec))} "$@"\n',
        encoding="utf-8",
    )
    path.chmod(0o755)
    return record


def received_environ(record: Path) -> dict[str, str]:
    loaded: object = json.loads(_environ_file(record).read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return {str(name): str(value) for name, value in loaded.items()}


def _environ_file(record: Path) -> Path:
    return record.with_name("environ.json")


def launcher_of(main_repo: Path) -> Path:
    return main_repo / SCRIPTS_DIR / "launch-sandboxed-gates.sh"


def suite_of(worktree: Path) -> Path:
    return worktree / SCRIPTS_DIR / "run-test-suite.sh"


def _quote(text: str) -> str:
    return "'" + text.replace("'", "'\\''") + "'"


def _write_whole(path: Path, text: str) -> None:
    temporary = path.with_name(f"{path.name}.tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def _deliver(running: Path, verdict: Path, line: str) -> None:
    _write_whole(verdict, f"{line}\n")
    if running.exists() and running.read_text(encoding="utf-8") == f"{os.getpid()}\n":
        running.unlink()


def _claim(running: Path, pid: int) -> None:
    running.parent.mkdir(parents=True, exist_ok=True)
    running.write_text(f"{pid}\n", encoding="utf-8")


def _play(spec: dict[str, object], arguments: list[str]) -> int:
    with open(str(spec["record"]), "a", encoding="utf-8") as record:
        record.write(" ".join(arguments) + "\n")
    _write_whole(_environ_file(Path(str(spec["record"]))), json.dumps(dict(os.environ)))
    counter = Path(str(spec["counter"]))
    index = int(counter.read_text(encoding="utf-8")) if counter.exists() else 0
    counter.write_text(str(index + 1), encoding="utf-8")
    steps = spec["steps"]
    assert isinstance(steps, list)
    if index >= len(steps):
        print(f"{spec['name']}: {NO_STEP_REASON}", file=sys.stderr)
        return 2
    step: dict[str, object] = steps[index]
    kind = step["kind"]
    label = arguments[-1]
    lane = Path(str(spec["lane"]))
    running = lane / f"{label}.running"
    verdict = lane / f"{label}.verdict"
    if kind == "pending":
        line = step["line"]
        after = step["after"]
        assert isinstance(after, int)
        if isinstance(line, str) and after == 0:
            _claim(running, os.getpid())
            _deliver(running, verdict, line)
        elif isinstance(line, str):
            writer = subprocess.Popen(
                [sys.executable, __file__, _DELIVER, str(running), str(verdict), line, str(after)],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            _claim(running, writer.pid)
        else:
            _claim(running, os.getpid())
        print("pending")
        return 3
    if kind == "pending_dead":
        print("pending")
        return 3
    if kind == "in_session":
        print("in-session")
        return 4
    if kind == "reused":
        kept = verdict.read_text(encoding="utf-8").rstrip("\n")
        print(kept)
        return 0 if kept == "pass" else 1
    print(f"{spec['name']}: {step['reason']}", file=sys.stderr)
    return 2


def main(arguments: list[str]) -> int:
    if arguments[0] == _DELIVER:
        running, verdict, line, after = arguments[1:5]
        time.sleep(int(after) * POLL_SLICE_SECONDS)
        _deliver(Path(running), Path(verdict), line)
        return 0
    loaded: object = json.loads(Path(arguments[0]).read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return _play(loaded, arguments[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
