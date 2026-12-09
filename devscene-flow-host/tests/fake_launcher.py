"""The rule this module exists to enforce: it stands in for the main checkout's
`launch-sandboxed-gates.sh`, played one scripted step per invocation, and writes a gate lane's
`.running` and `.verdict` exactly as `run-test-suite.sh`'s worker does — `.running` holding the
writer's PID, `.verdict` renamed into place whole from `.verdict.tmp`, then `.running` removed.

`plant_launcher` writes the main checkout's `devscene.config.json` and an executable
`<scriptsDir>/launch-sandboxed-gates.sh` that runs this file under `sys.executable`. Each
invocation appends its argument vector, space-joined, as one line of the record file
`plant_launcher` returns, then plays the next step:
- `pending(line, after)`: `.running` now and `pending` with exit 3; with a `line`, `.verdict`
  holding it after `after` of `POLL_SLICE_SECONDS` slices — at once when `after` is 0, else from a
  detached writer. The fake cannot see the driver's reads, so a poll here is one slice.
- `pending_dead()`: `pending` with exit 3 and no `.running`.
- `in_session()`: `in-session` with exit 4.
- `refuse(reason)`: nothing on stdout, `launch-sandboxed-gates.sh: <reason>` on stderr, exit 2.
With no step left it refuses with `NO_STEP_REASON`.

The planted launcher answers `--supervise` itself, as a `bash` loop that exits on `TERM`, so a
process `start_supervisor` starts carries the exact `args` the real launch form gives its
supervisor.
"""

import json
import os
import subprocess
import sys
import time
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, Literal

from devscene_flow_host.records.gate_lane import gate_lane_dir

SCRIPTS_DIR: Final = "scripts"
POLL_SLICE_SECONDS: Final = 0.05
NO_STEP_REASON: Final = "fake_launcher: no step left"
_DELIVER: Final = "--deliver"

StepKind = Literal["pending", "pending_dead", "in_session", "refuse"]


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
    scripts = main_repo / SCRIPTS_DIR
    scripts.mkdir(parents=True, exist_ok=True)
    play = scripts / ".fake_launcher"
    play.mkdir(exist_ok=True)
    record = play / "argv.log"
    record.write_text("", encoding="utf-8")
    spec = play / "spec.json"
    spec.write_text(
        json.dumps(
            {
                "lane": str(gate_lane_dir(worktree, state_dir, branch)),
                "record": str(record),
                "counter": str(play / "next"),
                "steps": [asdict(step) for step in script],
            }
        ),
        encoding="utf-8",
    )
    launcher = launcher_of(main_repo)
    launcher.write_text(
        "#!/usr/bin/env bash\n"
        "if [ \"${1-}\" = --supervise ]; then trap 'exit 143' TERM; "
        "while :; do sleep 0.05; done; fi\n"
        f"exec {_quote(sys.executable)} {_quote(str(Path(__file__).resolve()))} "
        f'{_quote(str(spec))} "$@"\n',
        encoding="utf-8",
    )
    launcher.chmod(0o755)
    return record


def launcher_of(main_repo: Path) -> Path:
    return main_repo / SCRIPTS_DIR / "launch-sandboxed-gates.sh"


def start_supervisor(launcher: Path, worktree: Path, label: str) -> int:
    """Starts a supervisor stand-in leading its own process group and returns its PID.

    The double fork reparents the stand-in, so this process never holds it as an unreaped zombie
    that `killpg(…, 0)` would still see.
    """
    program = (
        "import os, sys\n"
        "pid = os.fork()\n"
        "if pid == 0:\n"
        "    os.setsid()\n"
        "    null = os.open(os.devnull, os.O_RDWR)\n"
        "    for fd in (0, 1, 2):\n"
        "        os.dup2(null, fd)\n"
        "    os.execvp('bash', ['bash', sys.argv[1], '--supervise', sys.argv[2], sys.argv[3]])\n"
        "print(pid)\n"
    )
    answer = subprocess.run(
        [sys.executable, "-c", program, str(launcher), str(worktree.resolve()), label],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        check=True,
        text=True,
    )
    return int(answer.stdout.strip())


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
    counter = Path(str(spec["counter"]))
    index = int(counter.read_text(encoding="utf-8")) if counter.exists() else 0
    counter.write_text(str(index + 1), encoding="utf-8")
    steps = spec["steps"]
    assert isinstance(steps, list)
    if index >= len(steps):
        print(f"launch-sandboxed-gates.sh: {NO_STEP_REASON}", file=sys.stderr)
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
    print(f"launch-sandboxed-gates.sh: {step['reason']}", file=sys.stderr)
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
