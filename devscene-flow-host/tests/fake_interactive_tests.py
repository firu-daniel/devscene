"""The rule this module exists to enforce: every suite that drives a run through its interactive
tests takes its UI-test plan, its dev server and its tester's answers from here, each in the form
the plugin's documents give, and no server outlives its case.

- `plant_ui_test_plan` writes the plan `plugin/agents/ui-tests-plan-writer.md` →
  `## Split output spec` describes, every test open, and answers the files it wrote, for the caller
  to commit.
- `plant_dev_server` plants a script whose `command` the caller sets as `commands.devServer`. The
  script and its records stand in a directory beside the repository, so they never show in its tree.
  Planted again for the same repository it changes how the next start behaves, and nothing else: the
  command and the earlier starts stay.
- A server holds a lock on a file of its own from before its start is recorded until its process is
  gone, and `alive` reads those locks. So a process nobody has collected yet is not alive, and
  neither is another program that was given the same id.
- `clean_up` ends every server, the `sleep` that `host/dev_server.py` leaves in a server's group
  included, and fails when one stays. A server that a cut call starts later ends by itself.
  `DevServers` used in a `with` cleans up however its block ends, and a server whose suite was
  killed ends by itself after `_LIFETIME_SECONDS`.
- `kill` ends the servers alone, as a crash does, and a later start works.
- `tester_answers` is what a tester writes and returns for one test, by
  `plugin/agents/qa-tester.md` → `## Output contract`, per-single-test mode. A test file imports
  this module and not that name, which pytest would collect as a test.
- `plant_process_table` lets a server be told from another program. Where a sandbox refuses `ps`, a
  `ps` planted first on `PATH` lists the processes `lsof` shows, with the time each was first seen
  as its start. `refuse_process_table` plants one that always fails.

Deliberately not covered:
- A server that takes a port somebody else holds: each fails with an error then, as one with a
  strict port does.
- A group id given to another program between a server's end and `clean_up`, which signals the
  groups of all starts.
"""

import contextlib
import fcntl
import os
import random
import shlex
import signal
import socket
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Final, Literal, TypeAlias

import pytest

from docs_catalog_drive_run import ScriptedAnswer
from session_events import return_block

# `wrapper` leaves the server behind and ends, as `cli/templates/scripts/start-dev-server.sh` does;
# `foreground` is the server itself; `failing` exits with an error; `silent` runs and never answers;
# `dying` ends once it has answered one request.
How: TypeAlias = Literal["wrapper", "foreground", "failing", "silent", "dying"]
Group: TypeAlias = Literal["Must Fix", "Should Fix", "Nice to Have"]

UI_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_UI_TEST: Final = "state/ui_test_plans/feat_x/ui_test_{test}.md"
_QA_FOLDERS: Final = "state/qa_reviews"
_LIST_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_GROUPS: Final[tuple[Group, ...]] = ("Must Fix", "Should Fix", "Nice to Have")
_FINISH_WAIT_SECONDS: Final = 30.0
_LIFETIME_SECONDS: Final = 900

_SERVER: Final = f"""\
import fcntl, os, pathlib, signal, socketserver, subprocess, sys

signal.alarm({_LIFETIME_SECONDS})
place = pathlib.Path(__file__).parent
how = (place / "how").read_text()
port = int(sys.argv[1])

class Page(socketserver.BaseRequestHandler):
    def handle(self):
        if self.request.recv(4096):
            self.request.sendall(b"HTTP/1.0 200 OK\\r\\nContent-Length: 2\\r\\n\\r\\nok")
            self.server.answered = True

class Server(socketserver.TCPServer):
    allow_reuse_address = True
    answered = False

if how == "wrapper" and len(sys.argv) == 2:
    server = subprocess.Popen(
        [sys.executable, __file__, str(port), "left-behind"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    if server.stdout.readline() != b"listening\\n":
        sys.exit("the development server exited immediately")
    print(f"STARTING: dev-server (pid {{server.pid}})")
    sys.exit()

held = open(place / f"{{os.getpid()}}.lock", "w")
fcntl.flock(held, fcntl.LOCK_EX)
with open(place / "starts", "a") as starts:
    starts.write(f"{{port}} {{os.getpid()}} {{os.getpgrp()}}\\n")
# After the start is recorded: `clean_up` then either sees this server or is seen by it.
if (place / "closed").exists():
    sys.exit("the case is over")
if how == "failing":
    sys.exit("the dev server cannot start")
if how == "silent":
    signal.pause()
server = Server(("127.0.0.1", port), Page)
print("listening", flush=True)
while not (how == "dying" and server.answered):
    server.handle_request()
"""

# It answers only the call `host/dev_server_record.py` makes, and refuses others as a sandbox does.
_PS: Final = """\
import json, pathlib, subprocess, sys, time
if sys.argv[1:] != ["-A", "-o", "pid=,ppid=,pgid=,stat=,lstart="]:
    sys.exit(1)
kept = pathlib.Path(__file__).with_name("first_seen.json")
seen = json.loads(kept.read_text()) if kept.exists() else {}
listing = subprocess.run(
    ["lsof", "-w", "-d", "cwd", "-F", "pgR"], capture_output=True, text=True
).stdout
fields = {}
for line in [*listing.splitlines(), "p0"]:
    if line[:1] == "p" and fields:
        started = time.gmtime(seen.setdefault(fields["p"], int(time.time())))
        shown = time.strftime("%a %b %d %H:%M:%S %Y", started)
        print(fields["p"], fields["R"], fields["g"], "S", shown)
    if line[:1] in ("p", "g", "R"):
        fields[line[0]] = line[1:]
kept.write_text(json.dumps(seen))
"""


def _ps_runs() -> bool:
    try:
        return subprocess.run(["ps", "-A"], capture_output=True).returncode == 0
    except OSError:
        return False


_PS_RUNS: Final = _ps_runs()


def plant_process_table(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    if not _PS_RUNS:
        _plant_ps(root, monkeypatch, _PS)


def refuse_process_table(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _plant_ps(root, monkeypatch, "raise SystemExit(1)\n")


def _plant_ps(root: Path, monkeypatch: pytest.MonkeyPatch, program: str) -> None:
    table = root / "process-table"
    table.mkdir()
    script = _write(table / "ps.py", program)
    ps = _write(
        table / "ps",
        f'#!/usr/bin/env bash\nexec {shlex.join([sys.executable, str(script)])} "$@"\n',
    )
    ps.chmod(0o755)
    monkeypatch.setenv("PATH", str(table), prepend=":")


@dataclass(frozen=True)
class DevServerStart:
    """`pid` is the server's own, never its wrapper's, and `group` its process group."""

    port: int
    pid: int
    group: int


class DevServers:
    """The servers one planted command started, `place` the directory of their records."""

    def __init__(self, place: Path) -> None:
        self._place = place
        self.command = shlex.join([sys.executable, str(place / "dev_server.py")])

    def __enter__(self) -> "DevServers":
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.clean_up()

    def starts(self) -> tuple[DevServerStart, ...]:
        """Every start, oldest first. A wrapper is none, only the server it leaves behind."""
        path = self._place / "starts"
        if not path.exists():
            return ()
        lines = path.read_text(encoding="utf-8").splitlines()
        return tuple(DevServerStart(*map(int, line.split())) for line in lines)

    def alive(self) -> tuple[DevServerStart, ...]:
        return tuple(start for start in self.starts() if self._runs(start))

    def kill(self) -> None:
        for start in self.alive():
            with contextlib.suppress(ProcessLookupError):
                os.kill(start.pid, signal.SIGKILL)
        deadline = time.monotonic() + _FINISH_WAIT_SECONDS
        while left := self.alive():
            assert time.monotonic() < deadline, f"dev servers still run: {left}"
            time.sleep(0.01)

    def clean_up(self) -> None:
        """No server starts after it."""
        (self._place / "closed").touch()
        self.kill()
        for group in {start.group for start in self.starts()} - {os.getpgrp()}:
            with contextlib.suppress(OSError):
                os.killpg(group, signal.SIGKILL)

    def _runs(self, start: DevServerStart) -> bool:
        with (self._place / f"{start.pid}.lock").open("rb") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
        return False


def plant_dev_server(root: Path, how: How) -> DevServers:
    place = root.parent / f"{root.name}-dev-server"
    place.mkdir(exist_ok=True)
    (place / "dev_server.py").write_text(_SERVER, encoding="utf-8")
    (place / "how").write_text(how, encoding="utf-8")
    return DevServers(place)


def free_port() -> int:
    """A port that was free just now, for `qa.portSeed`. It is picked at random, because the system
    picks neighbours for cases that run beside each other."""
    while True:
        port = random.randrange(10_000, 32_000)
        with socket.socket() as probe, contextlib.suppress(OSError):
            probe.bind(("127.0.0.1", port))
            return port


def plant_ui_test_plan(root: Path, titles: Sequence[str]) -> tuple[Path, ...]:
    """Tests are numbered from 1 in the order of `titles`. The answer opens with the index."""
    entries = "".join(
        f"{test}. [ ] **Test {test}** — {title} _(layer: app)_\n"
        for test, title in enumerate(titles, start=1)
    )
    texts = {
        UI_INDEX: (
            "# UI Test Plan: feat_x\n\n"
            "## Context\n\nThe branch changes one page, which these tests open.\n\n"
            f"{_LIST_HEADING}\n\n"
            "This list is the single source of truth. `[ ]` markers anywhere else are "
            "informational only.\n\n"
            f"{entries}"
        )
    }
    for test, title in enumerate(titles, start=1):
        texts[_UI_TEST.format(test=test)] = (
            f"### Test {test} — {title}\n\n"
            f"**Goal:** The user sees: {title}.\n\n"
            "**Preconditions:** Signed out, at `/`.\n\n"
            "**Capability / MCP:** Playwright (interaction + network + console)\n\n"
            "**Steps:**\n\n1. Open `/`.\n\n"
            '**Expected:**\n\n- `[data-testid="page"]` has `data-status="ready"`.\n'
            "- The console has no errors.\n\n"
            "**On failure → fix target:** app\n"
        )
    return tuple(_write(root / relative, text) for relative, text in texts.items())


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@dataclass(frozen=True)
class UiFinding:
    title: str
    group: Group = "Must Fix"
    layers: Sequence[str] = ("app",)


def tester_answers(
    test: int,
    *,
    findings: Sequence[UiFinding] = (),
    blocked: str | None = None,
    blocker: str | None = None,
    reply: str | None = None,
    round_number: int = 1,
) -> ScriptedAnswer:
    """A pass, unless one of these is given: `findings` make it a failure, `blocked` is the cause
    this test could not be driven, `blocker` the line why nothing can proceed, and `reply` the whole
    text of a tester that returns nothing."""
    given = (findings or None, blocked, blocker, reply)
    assert sum(each is not None for each in given) <= 1, "a tester has one outcome"
    if reply is not None:
        return ScriptedAnswer({}, reply)
    if blocker is not None:
        return _returns({}, outcome="blocker", blocker=blocker)
    if blocked is not None:
        return _returns({}, outcome="blocked", blocked_tests=[{"test_id": test, "cause": blocked}])
    name = "feat_x_qa_review" + ("" if round_number == 1 else f"_{round_number}")
    index = f"{_QA_FOLDERS}/{name}/qa_review_0_t{test}.md"
    if not findings:
        text = f"{_context(test, passed=True)}No findings.\n"
        return _returns({index: text}, outcome="PASS", findings_file=index)
    writes = {index: _failed_index(test, name, findings)}
    for number, finding in enumerate(findings, start=1):
        path = f"{_QA_FOLDERS}/{name}/{_finding_file(test, number)}"
        writes[path] = _finding_text(test, number, finding)
    must_fix = sum(finding.group == "Must Fix" for finding in findings)
    return _returns(writes, outcome="FAIL", findings_file=index, must_fix_count=must_fix)


def _returns(writes: Mapping[str, str], **document: object) -> ScriptedAnswer:
    return ScriptedAnswer(writes, return_block(document))


def _context(test: int, *, passed: bool) -> str:
    counts = "1 passed, 0 failed" if passed else "0 passed, 1 failed"
    return (
        f"## Context\n\nfeat_x, 2026-01-01. UI test {test} was run: {counts}, 0 blocked.\n\n"
        f"{_LIST_HEADING}\n\n"
    )


def _finding_file(test: int, number: int) -> str:
    return f"finding_t{test}_{number}.md"


def _failed_index(test: int, folder: str, findings: Sequence[UiFinding]) -> str:
    numbered = list(enumerate(findings, start=1))
    text = _context(test, passed=False) + "".join(
        f"{number}. [ ] **Finding {number}** — {finding.title} "
        f"_(layer: {', '.join(finding.layers)})_\n"
        for number, finding in numbered
    )
    for group in _GROUPS:
        listed = [(number, finding) for number, finding in numbered if finding.group == group]
        if listed:
            text += f"\n## {group}\n"
        for number, finding in listed:
            file = _finding_file(test, number)
            text += f"\n### {number}. {finding.title}\n→ [{file}]({folder}/{file})\n"
    return text


def _finding_text(test: int, number: int, finding: UiFinding) -> str:
    graded = (
        "**Class:** Wrong behaviour\n"
        "**Failure:** If the user does open `/`, then the page never reads `ready`.\n\n"
        if finding.group == "Must Fix"
        else ""
    )
    return (
        f"### {number}. {finding.title}\n\n{graded}"
        f"**UI test:** {test}\n\n"
        '**Observed:** `[data-testid="page"]` has `data-status="error"`.\n\n'
        '**Expected:** `[data-testid="page"]` has `data-status="ready"`.\n\n'
        "**Repro:**\n\n1. Open `/`.\n\n"
        f"**Fix target:** the page's code ({', '.join(finding.layers)})\n"
    )
