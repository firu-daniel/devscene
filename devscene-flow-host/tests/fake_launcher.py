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

`plant_rounds` plants a `run-test-suite.sh` that also decides, as the real one does, whether a call
starts a round. The caller names its scripts directory, and `play`, which holds the record and the
steps, so that nothing but the script is in the tree it gates.
- A call for a round still running answers `pending`. A finished verdict is answered without a run
  only when nothing outside the state directory is uncommitted and the lane's `.commit` names a
  commit with `HEAD`'s files outside it. Neither call takes a step.
- Any other call takes the next step: `refuse(reason)`, or a round. `ends(verdict)` is over when the
  call returns. `runs_on()` runs until `finish_round`, and its `.running` never goes stale, however
  slow the machine; removing that file makes the round a dead one. With `kills_driver`, the process
  that started the round is ended with `SIGKILL` once the round runs.
- The end writes `.commit` before `.verdict`, and only when nothing outside the state directory was
  uncommitted at the start nor at the end.
- The record holds one line per round started, its label: a refusal starts none. Planted again, the
  script takes its new steps from the first one and the record goes on.
- An earlier run of the label is dropped, where the real script keeps it under `replaced/`.
`plant_standing_launcher` plants a `launch-sandboxed-gates.sh` in the same two places, which plays
`script` and then answers `in-session` to every later call.
"""

import json
import os
import signal
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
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
_LAUNCHER_SCRIPT: Final = "launch-sandboxed-gates.sh"
_SUITE_SCRIPT: Final = "run-test-suite.sh"
_COUNTER: Final = "next"
_SPEC: Final = "spec.json"
# How far ahead the heartbeat of a round that runs on is set; one in the future reads as fresh.
_HEARTBEAT_AHEAD_SECONDS: Final = 3600.0

StepKind = Literal["pending", "pending_dead", "in_session", "reused", "refuse", "round"]
Verdict = Literal["pass", "fail"]


@dataclass(frozen=True)
class LauncherStep:
    kind: StepKind
    line: str | None = None
    after: int = 0
    reason: str | None = None
    kills_driver: bool = False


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


def ends(verdict: Verdict) -> LauncherStep:
    return LauncherStep(kind="round", line=verdict)


def runs_on(*, kills_driver: bool = False) -> LauncherStep:
    return LauncherStep(kind="round", kills_driver=kills_driver)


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
    launcher = launcher_of(main_repo)
    return _plant(launcher, launcher.parent / ".fake_launcher", lane, script)


def plant_suite(
    worktree: Path, state_dir: str, branch: str, script: Sequence[LauncherStep]
) -> Path:
    lane = gate_lane_dir(worktree, state_dir, branch)
    suite = suite_of(worktree)
    return _plant(suite, suite.parent / ".fake_suite", lane, script)


def plant_rounds(
    scripts: Path,
    play: Path,
    worktree: Path,
    state_dir: str,
    branch: str,
    script: Sequence[LauncherStep],
) -> Path:
    lane = gate_lane_dir(worktree, state_dir, branch)
    tree = {"root": str(worktree), "state_dir": state_dir}
    (play / _COUNTER).unlink(missing_ok=True)
    return _plant(scripts / _SUITE_SCRIPT, play, lane, script, tree=tree)


def plant_standing_launcher(
    scripts: Path,
    play: Path,
    worktree: Path,
    state_dir: str,
    branch: str,
    script: Sequence[LauncherStep],
) -> Path:
    lane = gate_lane_dir(worktree, state_dir, branch)
    (play / _COUNTER).unlink(missing_ok=True)
    return _plant(scripts / _LAUNCHER_SCRIPT, play, lane, script, then=in_session())


def finish_round(record: Path, label: str, verdict: Verdict) -> None:
    """Ends a round that runs on; `record` is what `plant_rounds` returned."""
    spec: object = json.loads(record.with_name(_SPEC).read_text(encoding="utf-8"))
    assert isinstance(spec, dict)
    tree = _tree(spec)
    assert tree is not None, "only a script plant_rounds planted has rounds to end"
    _finish(spec, tree, label, verdict)


def finish_once_joined(monkeypatch: "pytest.MonkeyPatch", line: str) -> None:
    """Writes verdict `line` right after each `pending` read the driver makes of a lane."""

    def read(repo_root: Path, state_dir: str, branch: str, label: str, *, now: float) -> GateLane:
        lane = read_gate_lane(repo_root, state_dir, branch, label, now=now)
        if lane.kind == "pending":
            verdict = gate_lane_dir(repo_root, state_dir, branch) / f"{label}.verdict"
            _write_whole(verdict, f"{line}\n")
        return lane

    monkeypatch.setattr("devscene_flow_host.host.gate_round.read_gate_lane", read)


def _plant(
    path: Path,
    play: Path,
    lane: Path,
    script: Sequence[LauncherStep],
    *,
    then: LauncherStep | None = None,
    tree: Mapping[str, str] | None = None,
) -> Path:
    """`then` is the step of every call past `script`, and `tree` is `plant_rounds`' alone."""
    for directory in (path.parent, play):
        directory.mkdir(parents=True, exist_ok=True)
    record = play / "argv.log"
    if tree is None or not record.exists():
        record.write_text("", encoding="utf-8")
    spec = play / _SPEC
    spec.write_text(
        json.dumps(
            {
                "name": path.name,
                "lane": str(lane),
                "record": str(record),
                "counter": str(play / _COUNTER),
                "steps": [asdict(step) for step in script],
                "then": None if then is None else asdict(then),
                "tree": None if tree is None else dict(tree),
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
    return main_repo / SCRIPTS_DIR / _LAUNCHER_SCRIPT


def suite_of(worktree: Path) -> Path:
    return worktree / SCRIPTS_DIR / _SUITE_SCRIPT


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


# --- the rounds of `plant_rounds` -----------------------------------------------------------------


def _tree(spec: Mapping[str, object]) -> dict[str, str] | None:
    tree = spec["tree"]
    if not isinstance(tree, dict):
        return None
    return {str(name): str(value) for name, value in tree.items()}


def _git(tree: Mapping[str, str], *arguments: str) -> subprocess.CompletedProcess[str]:
    """`git` over what lies outside the state directory."""
    return subprocess.run(
        [
            *("git", "--no-optional-locks", *arguments),
            *("--", ".", f":(exclude){tree['state_dir']}"),
        ],
        cwd=tree["root"],
        capture_output=True,
        text=True,
        check=False,
    )


def _clean_head(tree: Mapping[str, str]) -> str:
    """`HEAD`'s commit, or nothing when a file outside the state directory is uncommitted."""
    status = _git(tree, "status", "--porcelain", "--untracked-files=all")
    if status.returncode != 0 or status.stdout:
        return ""
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=tree["root"], capture_output=True, text=True, check=True
    )
    return head.stdout.strip()


def _same_files(tree: Mapping[str, str], one: str, other: str) -> bool:
    if not one or not other:
        return False
    return _git(tree, "diff-tree", "-r", "--quiet", one, other).returncode == 0


def _settled(spec: Mapping[str, object], tree: Mapping[str, str], label: str) -> str | None:
    """The answer of a call that starts nothing."""
    lane = Path(str(spec["lane"]))
    if (lane / f"{label}.running").exists():
        return "pending"
    verdict, commit = lane / f"{label}.verdict", lane / f"{label}.commit"
    if not verdict.exists() or not commit.exists():
        return None
    if not _same_files(tree, commit.read_text(encoding="utf-8").strip(), _clean_head(tree)):
        return None
    return verdict.read_text(encoding="utf-8").rstrip("\n")


def _start(spec: Mapping[str, object], tree: Mapping[str, str], label: str) -> None:
    record, lane = Path(str(spec["record"])), Path(str(spec["lane"]))
    with record.open("a", encoding="utf-8") as started:
        started.write(f"{label}\n")
    record.with_name(f"{label}.started").write_text(_clean_head(tree), encoding="utf-8")
    for suffix in ("verdict", "commit"):
        (lane / f"{label}.{suffix}").unlink(missing_ok=True)
    running = lane / f"{label}.running"
    _claim(running, os.getpid())
    ahead = time.time() + _HEARTBEAT_AHEAD_SECONDS
    os.utime(running, (ahead, ahead))
    (lane / f"{label}.log").write_text(f"the gates of {label}\n", encoding="utf-8")


def _finish(spec: Mapping[str, object], tree: Mapping[str, str], label: str, verdict: str) -> None:
    lane = Path(str(spec["lane"]))
    running = lane / f"{label}.running"
    assert running.exists(), f"{label} is not running"
    started = Path(str(spec["record"])).with_name(f"{label}.started").read_text(encoding="utf-8")
    if _same_files(tree, started, _clean_head(tree)):
        _write_whole(lane / f"{label}.commit", f"{started}\n")
    log = (lane / f"{label}.log").relative_to(tree["root"]).as_posix()
    _write_whole(lane / f"{label}.verdict", "pass\n" if verdict == "pass" else f"fail {log}\n")
    running.unlink()


# --- one call -------------------------------------------------------------------------------------


def _answer(line: str) -> int:
    print(line)
    return {"pending": 3, "pass": 0}.get(line, 1)


def _play(spec: dict[str, object], arguments: list[str]) -> int:
    label = arguments[-1]
    tree = _tree(spec)
    if tree is None:
        with open(str(spec["record"]), "a", encoding="utf-8") as record:
            record.write(" ".join(arguments) + "\n")
    else:
        settled = _settled(spec, tree, label)
        if settled is not None:
            return _answer(settled)
    _write_whole(_environ_file(Path(str(spec["record"]))), json.dumps(dict(os.environ)))
    counter = Path(str(spec["counter"]))
    index = int(counter.read_text(encoding="utf-8")) if counter.exists() else 0
    counter.write_text(str(index + 1), encoding="utf-8")
    steps = spec["steps"]
    assert isinstance(steps, list)
    step: object = steps[index] if index < len(steps) else spec["then"]
    if not isinstance(step, dict):
        print(f"{spec['name']}: {NO_STEP_REASON}", file=sys.stderr)
        return 2
    kind = step["kind"]
    lane = Path(str(spec["lane"]))
    running = lane / f"{label}.running"
    verdict = lane / f"{label}.verdict"
    if kind == "round":
        assert tree is not None, "a round is a step of plant_rounds alone"
        _start(spec, tree, label)
        if step["line"] is not None:
            _finish(spec, tree, label, str(step["line"]))
        if step["kills_driver"]:
            os.kill(os.getppid(), signal.SIGKILL)
        return _answer("pending")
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
        return _answer("pending")
    if kind == "pending_dead":
        return _answer("pending")
    if kind == "in_session":
        print("in-session")
        return 4
    if kind == "reused":
        return _answer(verdict.read_text(encoding="utf-8").rstrip("\n"))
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
