"""The rule this file exists to enforce: through a whole task run typed in a terminal, the dev
server of the interactive tests lives only while tests run, every stop and every question finds it
gone, and a process the run did not start is never touched.

- One server serves every test of a round, and the next round has a new one.
- A server outlives its call only when the session is cut while a tester is out. The next `run`
  stops it, whatever that `run` then does.
- A listener that is not the run's keeps its port and answers to the end.
- Each case ends with no server alive but a listener it started itself.

The servers are real, planted by `fake_interactive_tests.py`. Where a sandbox refuses `ps`, a `ps`
planted first on `PATH` lists the processes `lsof` shows, with the time each was first seen as its
start. Every expected value is a literal written from the task plan's rules, never taken from the
output of the code under test. No case asserts a duration.

Deliberately not covered:
- The start, the record and each end of a single call: `test_dev_server.py`,
  `test_dev_server_record.py` and `test_interactive_tests_row.py`.
- The commits and files of these runs: `test_terminal_tests_agreement.py` and
  `test_terminal_tests_interruptions.py`.
- A run without a process table, which can stop no server.
"""

import contextlib
import http.client
import json
import re
import shlex
import subprocess
import sys
import time
from collections.abc import Iterator, Sequence
from functools import partial
from pathlib import Path
from typing import Any, Final

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from devscene_flow_host.host.gate_round import run_gate_round
from docs_catalog_drive_run import ScriptedAnswer
from fake_interactive_tests import DevServers, How, UiFinding, plant_dev_server
from fake_launcher import ends
from round_fixtures import commit
from task_planning_run import (
    LEDGER,
    PAIRS,
    UI_TESTER,
    TaskPlanningRun,
    answers_in_a_terminal,
    outcome_of,
)
from terminal_docs_run import Action, SessionCut, drive_session, overload

_TYPED: Final = "/devscene:branch-start-plan-autonomous"
_TITLES: Final = ("It opens", "It lists", "It shares")
_MERGED: Final = "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
_BLANK: Final = UiFinding("The page is blank")
_WAIT_SECONDS: Final = 30.0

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

_tester = fake_interactive_tests.tester_answers


# --- the run --------------------------------------------------------------------------------------


@pytest.fixture
def run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
    if not _PS_RUNS:
        table = tmp_path / "process-table"
        table.mkdir()
        (table / "ps.py").write_text(_PS, encoding="utf-8")
        ps = table / "ps"
        command = shlex.join([sys.executable, str(table / "ps.py")])
        ps.write_text(f'#!/usr/bin/env bash\nexec {command} "$@"\n', encoding="utf-8")
        ps.chmod(0o755)
        monkeypatch.setenv("PATH", str(table), prepend=":")
    planted = TaskPlanningRun(tmp_path, monkeypatch)
    planted.commit_reviews(tests_open=True)
    planted.gates(ends("pass"))
    return planted


@contextlib.contextmanager
def _tests(run: TaskPlanningRun, count: int, how: How = "wrapper") -> Iterator[DevServers]:
    """`count` open tests, and no server of the run's alive once the case is over."""
    with run.with_ui_tests(_TITLES[:count], how) as servers:
        yield servers
        assert servers.alive() == ()


def _drive(run: TaskPlanningRun, *tests: ScriptedAnswer, **options: Any) -> Action:
    return drive_session(run, "task", answers_in_a_terminal({}, tests=tests), **options)


def _tested(run: TaskPlanningRun) -> list[tuple[int, int]]:
    """The test of each tester sent out, and the port it was given."""
    sent = []
    for each in run.started:
        if each.agent == UI_TESTER:
            test = re.search(r"^test_ids: (\d+)$", each.prompt, re.MULTILINE)
            url = re.search(r"^base_url: http://localhost:(\d+)$", each.prompt, re.MULTILINE)
            assert test is not None and url is not None, each.prompt
            sent.append((int(test[1]), int(url[1])))
    return sent


def _ports(servers: DevServers) -> list[int]:
    return [start.port for start in servers.starts()]


def _only_start_alive(servers: DevServers, number: int) -> None:
    """The start `number`, from 1, is the last one and the one server alive."""
    starts = servers.starts()
    assert len(starts) == number
    assert servers.alive() == starts[-1:]


def _is_whole(action: Action) -> None:
    assert (action.kind, action.next_entry) == ("done", None), action


# --- a round and the next -------------------------------------------------------------------------


def test_each_round_has_one_server_and_the_fixes_and_the_gates_find_none(
    run: TaskPlanningRun, monkeypatch: pytest.MonkeyPatch
) -> None:
    at_the_gates: list[int] = []
    with _tests(run, 3) as servers:

        async def gates(*arguments: Any, **named: Any) -> Any:
            at_the_gates.append(len(servers.alive()))
            return await run_gate_round(*arguments, **named)

        monkeypatch.setattr("devscene_flow_host.host.run_gates.run_gate_round", gates)
        first = partial(_only_start_alive, servers, 1)
        action = _drive(
            run,
            _tester(1),
            _tester(2, findings=[_BLANK]),
            _tester(3, findings=[_BLANK]),
            while_out={1: first, 2: first, 3: first},
        )
        assert (action.kind, action.next_entry) == ("done", "E"), action
        assert servers.alive() == ()

        second = partial(_only_start_alive, servers, 2)
        action = _drive(
            run,
            _tester(2, round_number=2),
            _tester(3, round_number=2),
            while_out={1: second, 2: second},
            fixes=[{"app/page.txt": "fix 1\n"}, {"app/page.txt": "fix 2\n"}],
        )
        one, two = _ports(servers)

    _is_whole(action)
    assert _tested(run) == [(1, one), (2, one), (3, one), (2, two), (3, two)]
    assert at_the_gates == [0]


# --- a session cut while a tester is out ----------------------------------------------------------


def _cut_with_a_tester_out(run: TaskPlanningRun, servers: DevServers) -> None:
    _drive(run, _tester(1), cut=SessionCut(1, wrote=False))
    _only_start_alive(servers, 1)


def test_the_next_run_stops_a_cut_sessions_server_before_it_starts_another(
    run: TaskPlanningRun,
) -> None:
    with _tests(run, 1) as servers:
        _cut_with_a_tester_out(run, servers)
        action = _drive(run, _tester(1), while_out={1: partial(_only_start_alive, servers, 2)})
        first, second = _ports(servers)
        # The first free port from the seed on: another one if the first server still held it.
        assert second == first
    _is_whole(action)


@pytest.mark.parametrize("found", ["question", "STOP", "skipped"])
def test_a_run_that_sends_no_tester_stops_a_cut_sessions_server(
    run: TaskPlanningRun, found: str
) -> None:
    with _tests(run, 1) as servers:
        _cut_with_a_tester_out(run, servers)
        if found == "question":
            run.write(f"{PAIRS}/question_1.md", "# Which page?\n\nRaised by: the user\n")
        elif found == "STOP":
            run.write("state/STOP", "")
        else:
            ledger = run.read(LEDGER)
            assert ledger.count("- [ ] E. ") == 1
            run.write(LEDGER, ledger.replace("- [ ] E. ", "- [-] E. "))
            commit(run.copy, [run.copy / LEDGER], "skipped")

        action = _drive(run)
        assert servers.alive() == ()
        assert len(servers.starts()) == 1

    assert action.kind == {"question": "ask", "STOP": "stopped", "skipped": "done"}[found]
    assert len(_tested(run)) == 1


# --- a listener that is not the run's -------------------------------------------------------------


def _answers(port: int) -> bool:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=_WAIT_SECONDS)
    try:
        connection.request("GET", "/")
        return connection.getresponse().read() == b"ok"
    except OSError:
        return False
    finally:
        connection.close()


class _Stranger:
    """A server of somebody else's, planted apart from the run's."""

    def __init__(self, root: Path) -> None:
        self._servers = plant_dev_server(root, "foreground")
        self._process: subprocess.Popen[bytes] | None = None
        self.port = 0

    def __enter__(self) -> "_Stranger":
        return self

    def __exit__(self, *_error: object) -> None:
        self._servers.clean_up()
        if self._process is not None:
            self._process.wait(_WAIT_SECONDS)

    def takes(self, port: int) -> None:
        self.port = port
        self._process = subprocess.Popen(
            [*shlex.split(self._servers.command), str(port)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        deadline = time.monotonic() + _WAIT_SECONDS
        while not _answers(port):
            assert self._process.poll() is None and time.monotonic() < deadline
            time.sleep(0.05)

    def still_answers(self) -> bool:
        return len(self._servers.alive()) == 1 and _answers(self.port)


def test_a_listener_on_the_first_port_is_left_alone(run: TaskPlanningRun, tmp_path: Path) -> None:
    with _Stranger(tmp_path / "other") as stranger, _tests(run, 2) as servers:
        seed = json.loads(run.read("devscene.config.json"))["qa"]["portSeed"]
        stranger.takes(seed)
        action = _drive(run, _tester(1), _tester(2))
        [port] = _ports(servers)
        assert port > seed
        assert stranger.still_answers()
    _is_whole(action)
    assert _tested(run) == [(1, port), (2, port)]


def test_a_listener_that_takes_a_dead_servers_port_is_left_alone(
    run: TaskPlanningRun, tmp_path: Path
) -> None:
    with _Stranger(tmp_path / "other") as stranger, _tests(run, 2) as servers:

        def port_changes_hands() -> None:
            servers.kill()
            stranger.takes(servers.starts()[0].port)

        action = _drive(run, _tester(1), _tester(2), while_out={1: port_changes_hands})
        first, second = _ports(servers)
        assert second > first
        assert stranger.still_answers()
    _is_whole(action)
    assert _tested(run) == [(1, first), (2, second)]


# --- a server or a tester that fails --------------------------------------------------------------


def test_a_server_that_dies_between_two_tests_is_started_again_on_its_port(
    run: TaskPlanningRun,
) -> None:
    with _tests(run, 2) as servers:
        action = _drive(
            run,
            _tester(1),
            _tester(2),
            while_out={1: servers.kill, 2: partial(_only_start_alive, servers, 2)},
        )
        first, second = _ports(servers)
        assert second == first
    _is_whole(action)
    assert _tested(run) == [(1, first), (2, first)]


def test_a_server_that_does_not_start_is_asked_about_and_the_session_goes_on(
    run: TaskPlanningRun,
) -> None:
    with _tests(run, 1, "failing") as servers:

        def repaired() -> None:
            assert len(servers.starts()) == 3
            assert servers.alive() == ()
            plant_dev_server(run.copy, "wrapper")

        action = _drive(run, _tester(1), replies=["Repaired.\n"], before_reply={1: repaired})
        assert len(servers.starts()) == 4
    _is_whole(action)
    question = outcome_of(run).clarifications["question_1.md"]
    assert "\nRaised by: task_interactive_tests server " in question
    assert "the command exited with status 1" in question
    assert [test for test, _ in _tested(run)] == [1]


@pytest.mark.parametrize(
    "failures",
    [
        [_tester(2, blocker="No browser.")],
        [_tester(2, reply="I ran the test.")] * 3,
    ],
    ids=["blocker", "unreadable"],
)
def test_a_tester_that_fails_is_asked_about_and_the_results_so_far_are_kept(
    run: TaskPlanningRun, failures: Sequence[ScriptedAnswer]
) -> None:
    with _tests(run, 2) as servers:

        def none_is_alive() -> None:
            assert len(servers.starts()) == 1
            assert servers.alive() == ()

        action = _drive(
            run,
            _tester(1, findings=[_BLANK]),
            *failures,
            _tester(2),
            replies=["Go on.\n"],
            before_reply={1: none_is_alive},
        )
        assert len(servers.starts()) == 2
    question = outcome_of(run).clarifications["question_1.md"]
    assert "\nRaised by: task_interactive_tests test " in question
    # Test 1 is not run again, and its finding is in the round's list.
    assert [test for test, _ in _tested(run)] == [1, *[2] * len(failures), 2]
    assert (action.next_entry, action.findings) == ("E", run.copy / _MERGED), action
    assert "1. [ ] **Finding 1** — The page is blank" in run.read(_MERGED)


# --- a halt ---------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "reason"),
    [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch"), ("PAUSE", "pause")],
)
def test_a_halt_between_two_testers_stops_the_server_until_its_file_is_gone(
    run: TaskPlanningRun, name: str, reason: str
) -> None:
    checkout = run.main_repo if name == "AUTONOMOUS_STOP" else run.copy
    signal = checkout / "state" / name
    with _tests(run, 2) as servers:
        action = _drive(run, _tester(1), while_out={1: signal.touch})
        assert (action.kind, action.reason) == ("stopped", reason), action
        assert action.go_on == f"Delete {signal}, then type {_TYPED} to go on."
        assert servers.alive() == ()
        assert len(servers.starts()) == 1

        signal.unlink()
        action = _drive(run, _tester(2))
    _is_whole(action)
    assert [test for test, _ in _tested(run)] == [1, 2]


def test_three_overloaded_returns_stop_the_server_until_the_command_is_typed(
    run: TaskPlanningRun,
) -> None:
    with _tests(run, 2) as servers:
        action = _drive(run, _tester(1), *[overload()] * 3)
        assert (action.kind, action.reason) == ("stopped", "undelivered"), action
        assert action.go_on == f"Type {_TYPED} to go on."
        assert servers.alive() == ()
        assert len(servers.starts()) == 1

        action = _drive(run, _tester(2))
    _is_whole(action)
    assert [test for test, _ in _tested(run)] == [1, 2, 2, 2, 2]
