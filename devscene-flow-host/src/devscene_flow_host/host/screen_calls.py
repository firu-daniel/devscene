"""The prompt-injection screen script's `plan`, `park` and `verdict` verbs, run for one branch and
engine and read fail-closed.

The rule: each verb's output is read as `prompt-injection-screen.sh`'s header states it — its
**PLAN**, **PARK**, **VERDICT** and **EXIT CODES** sections — and every outcome those sections do
not document, a missing script and output cut short included, is one `ScreenCallError`, which halts
the screen and is never read as a pass:
- `screen_script_path` is the main checkout's `<scriptsDir>/prompt-injection-screen.sh`,
  `scriptsDir` read through `read_config`, never the run copy's.
- Each call runs `bash <script> <verb> --repo <worktree> --branch <branch> --engine <engine> …` as
  one fixed argument vector with no shell, its working directory the worktree, stdout and stderr
  both captured. On `asyncio.CancelledError` the child is killed and awaited, and the
  cancellation re-raised. An `OSError` launching `bash` propagates.
- `run_plan` accepts exit `0` or `1` whose last line is `plan: clear`, `plan: screen <k>` or
  `plan: unsafe <k>`; every earlier line is a `safe`, `unsafe … recorded question_<n>.md`,
  `unsafe … prescan`, `screen` or `hit` line, each sha 64 lowercase hex. `hit` lines are skipped.
  Exit `0` with `unsafe`, exit `1` with anything else, and a `<k>` other than the count of its
  kind's lines (`clear`: no `screen` or `unsafe` line) are errors.
- `run_park` accepts exit `0` whose lines are only `discarded: <path>` and `parked: <path>`, at
  least one.
- `run_verdict` accepts exit `0` whose last line is exactly `verdict: SAFE <path> sha256 <hex>` for
  the `path` it was given, and exit `1` whose first line is `verdict: UNSAFE` and whose last line
  is `parked: <question>` or `discarded: <answer>`.
- A `ScreenCallError`'s message is one line: the script, the verb, the exit status, then the last
  stdout line or, with no stdout, the first stderr line less its `prompt-injection-screen: `
  prefix, else `no message`.
- `SCREEN_ORIGIN` is the park's `Raised by:` value (the script's `PIS_RAISED`) and
  `verdict_file_path` the file holding the reviewer's reply, which `run_verdict` hands the script;
  both are owned here.

Deliberately not covered:
- Which graph outcome a result becomes: `host/screen_functions.py`'s.
- Writing the verdict file: `host/screen_dispatch.py`'s, at `verdict_file_path`.
- The `prescan` verb, which the driver never runs, and the script's own hit, park and verdict
  rules, which its own suites hold.
"""

import asyncio
import contextlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

from devscene_flow_host.records.branch_artifacts import SCRATCH_DIRECTORY
from devscene_flow_host.records.config import read_config

SCREEN_SCRIPT: Final = "prompt-injection-screen.sh"
SCREEN_ORIGIN: Final = "prompt-injection-reviewer (prompt-injection screen)"
SCREEN_AGENT: Final = "prompt-injection-reviewer"

_PLAN: Final = "plan"
_PARK: Final = "park"
_VERDICT: Final = "verdict"
_CLEAR_EXIT: Final = 0
_UNSAFE_EXIT: Final = 1
_SUMMARY_PREFIX: Final = "plan: "
_SAFE_PREFIX: Final = "safe "
_SCREEN_PREFIX: Final = "screen "
_UNSAFE_PREFIX: Final = "unsafe "
_HIT_PREFIX: Final = "hit "
_PRESCAN_SUFFIX: Final = " prescan"
_RECORDED_INFIX: Final = " recorded "
_PARKED_PREFIX: Final = "parked: "
_DISCARDED_PREFIX: Final = "discarded: "
_VERDICT_UNSAFE: Final = "verdict: UNSAFE"
_STDERR_PREFIX: Final = "prompt-injection-screen: "
_NO_MESSAGE: Final = "no message"
_SHA: Final = re.compile(r"[0-9a-f]{64}")
_COUNT: Final = re.compile(r"[1-9][0-9]*")
_RECORDED_QUESTION: Final = re.compile(r"question_[0-9]+\.md")
_BRANCH_FOLD: Final = re.compile(r"[^A-Za-z0-9_-]")


class ScreenCallError(Exception):
    """A screen verb answered outside its documented outcomes; the message is one line."""


@dataclass(frozen=True)
class PlanLine:
    kind: Literal["safe", "unsafe", "screen"]
    path: str
    sha: str


@dataclass(frozen=True)
class ScreenPlan:
    summary: Literal["clear", "screen", "unsafe"]
    lines: tuple[PlanLine, ...]


@dataclass(frozen=True)
class ParkResult:
    parked: tuple[str, ...]
    discarded: tuple[str, ...]


@dataclass(frozen=True)
class VerdictResult:
    """`sha` is set only for `safe`, `question` only for `parked`."""

    kind: Literal["safe", "parked", "discarded"]
    path: str
    sha: str | None = None
    question: str | None = None


def screen_script_path(main_repo: Path) -> Path:
    return main_repo / read_config(main_repo).scripts_dir / SCREEN_SCRIPT


def branch_fold(branch: str) -> str:
    return _BRANCH_FOLD.sub("_", branch)


def verdict_file_path(state_dir: str, branch: str) -> str:
    folder = f"prompt-injection-screen-{branch_fold(branch)}"
    return f"{state_dir}/{SCRATCH_DIRECTORY}/{folder}/verdict.md"


async def run_plan(script: Path, worktree: Path, branch: str, engine: str) -> ScreenPlan:
    rc, stdout, stderr = await _run(script, worktree, _PLAN, branch, engine, ())
    lines = stdout.splitlines()

    def fail() -> ScreenCallError:
        return _error(_PLAN, rc, lines, stderr)

    if rc not in (_CLEAR_EXIT, _UNSAFE_EXIT) or not lines:
        raise fail()
    summary_line = lines[-1]
    if not summary_line.startswith(_SUMMARY_PREFIX):
        raise fail()
    words = summary_line[len(_SUMMARY_PREFIX) :].split(" ")
    read: list[PlanLine] = []
    for line in lines[:-1]:
        if line.startswith(_HIT_PREFIX):
            continue
        plan_line = _plan_line(line)
        if plan_line is None:
            raise fail()
        read.append(plan_line)
    screens = sum(1 for item in read if item.kind == "screen")
    unsafes = sum(1 for item in read if item.kind == "unsafe")
    summary: Literal["clear", "screen", "unsafe"]
    if words == ["clear"] and rc == _CLEAR_EXIT and screens == 0 and unsafes == 0:
        summary = "clear"
    elif (
        len(words) == 2
        and words[0] == "screen"
        and rc == _CLEAR_EXIT
        and _COUNT.fullmatch(words[1])
        and int(words[1]) == screens
        and unsafes == 0
    ):
        summary = "screen"
    elif (
        len(words) == 2
        and words[0] == "unsafe"
        and rc == _UNSAFE_EXIT
        and _COUNT.fullmatch(words[1])
        and int(words[1]) == unsafes
    ):
        summary = "unsafe"
    else:
        raise fail()
    return ScreenPlan(summary=summary, lines=tuple(read))


def _plan_line(line: str) -> PlanLine | None:
    kind: Literal["safe", "unsafe", "screen"]
    if line.startswith(_SAFE_PREFIX):
        kind, rest = "safe", line[len(_SAFE_PREFIX) :]
    elif line.startswith(_SCREEN_PREFIX):
        kind, rest = "screen", line[len(_SCREEN_PREFIX) :]
    elif line.startswith(_UNSAFE_PREFIX):
        kind, rest = "unsafe", line[len(_UNSAFE_PREFIX) :]
        if rest.endswith(_PRESCAN_SUFFIX):
            rest = rest[: -len(_PRESCAN_SUFFIX)]
        elif _RECORDED_INFIX in rest:
            rest, question = rest.rsplit(_RECORDED_INFIX, 1)
            if not _RECORDED_QUESTION.fullmatch(question):
                return None
        else:
            return None
    else:
        return None
    if " " not in rest:
        return None
    path, sha = rest.rsplit(" ", 1)
    if not path or not _SHA.fullmatch(sha):
        return None
    return PlanLine(kind=kind, path=path, sha=sha)


async def run_park(script: Path, worktree: Path, branch: str, engine: str) -> ParkResult:
    rc, stdout, stderr = await _run(script, worktree, _PARK, branch, engine, ())
    lines = stdout.splitlines()
    if rc != _CLEAR_EXIT or not lines:
        raise _error(_PARK, rc, lines, stderr)
    parked: list[str] = []
    discarded: list[str] = []
    for line in lines:
        if line.startswith(_PARKED_PREFIX) and len(line) > len(_PARKED_PREFIX):
            parked.append(line[len(_PARKED_PREFIX) :])
        elif line.startswith(_DISCARDED_PREFIX) and len(line) > len(_DISCARDED_PREFIX):
            discarded.append(line[len(_DISCARDED_PREFIX) :])
        else:
            raise _error(_PARK, rc, lines, stderr)
    return ParkResult(parked=tuple(parked), discarded=tuple(discarded))


async def run_verdict(
    script: Path,
    worktree: Path,
    branch: str,
    engine: str,
    *,
    path: str,
    verdict_file: str,
) -> VerdictResult:
    extra = ("--path", path, "--verdict-file", verdict_file)
    rc, stdout, stderr = await _run(script, worktree, _VERDICT, branch, engine, extra)
    lines = stdout.splitlines()
    if lines and rc == _CLEAR_EXIT:
        safe_prefix = f"verdict: SAFE {path} sha256 "
        last = lines[-1]
        if last.startswith(safe_prefix) and _SHA.fullmatch(last[len(safe_prefix) :]):
            return VerdictResult(kind="safe", path=path, sha=last[len(safe_prefix) :])
    if len(lines) >= 2 and rc == _UNSAFE_EXIT and lines[0] == _VERDICT_UNSAFE:
        last = lines[-1]
        if last.startswith(_PARKED_PREFIX) and len(last) > len(_PARKED_PREFIX):
            return VerdictResult(kind="parked", path=path, question=last[len(_PARKED_PREFIX) :])
        if last.startswith(_DISCARDED_PREFIX) and len(last) > len(_DISCARDED_PREFIX):
            return VerdictResult(kind="discarded", path=path)
    raise _error(_VERDICT, rc, lines, stderr)


async def _run(
    script: Path,
    worktree: Path,
    verb: str,
    branch: str,
    engine: str,
    extra: tuple[str, ...],
) -> tuple[int | None, str, str]:
    argv = [
        "bash",
        str(script),
        verb,
        "--repo",
        str(worktree),
        "--branch",
        branch,
        "--engine",
        engine,
        *extra,
    ]
    process = await asyncio.create_subprocess_exec(
        *argv,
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
    return (
        process.returncode,
        stdout.decode("utf-8", errors="replace"),
        stderr.decode("utf-8", errors="replace"),
    )


def _error(verb: str, rc: int | None, lines: list[str], stderr: str) -> ScreenCallError:
    if lines:
        cause = lines[-1]
    else:
        cause = _NO_MESSAGE
        for line in stderr.splitlines():
            if line.strip():
                cause = line.removeprefix(_STDERR_PREFIX)
                break
    return ScreenCallError(f"{SCREEN_SCRIPT} {verb} exited {rc}: {cause}")
