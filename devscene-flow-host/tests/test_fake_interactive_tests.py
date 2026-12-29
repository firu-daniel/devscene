"""The rule this file exists to enforce: each dev server `fake_interactive_tests.py` plants behaves
as it is named and is gone after its case, and its plan and its tester's answers have the form the
plugin's documents, the product's readers and the tester's return schema ask for.

The servers are real, each run by a shell with its port appended, as `commands.devServer` is. Every
expected value is a literal written from the plugin's documents. No case asserts a duration.

Deliberately not covered:
- The start of a planted server by the product: `test_dev_server.py` has its own servers for that.
- The texts inside a test's file and a finding's file, which no program reads.
"""

import http.client
import subprocess
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from graphscene import Completed, Failed

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests as fake
from devscene_flow_host.host.agent_reply import judge_agent_result
from devscene_flow_host.host.test_findings import read_test_findings
from devscene_flow_host.records.plugin_contracts import read_agent_contract
from docs_catalog_drive_run import ScriptedAnswer

_PLUGIN = Path(__file__).resolve().parents[2] / "plugin"
_WAIT_SECONDS = 30.0
_FOLDER = "state/qa_reviews/feat_x_qa_review"


class _Case:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.port = fake.free_port()
        self.servers = fake.plant_dev_server(root, "foreground")
        self.commands: list[subprocess.Popen[str]] = []

    def start(self, how: fake.How) -> subprocess.Popen[str]:
        fake.plant_dev_server(self.root, how)
        command = subprocess.Popen(
            ["bash", "-c", f"{self.servers.command} {self.port}"],
            cwd=self.root,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        self.commands.append(command)
        return command

    def answers(self) -> bool:
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=_WAIT_SECONDS)
        try:
            connection.request("GET", "/")
            return connection.getresponse().read() == b"ok"
        except OSError:
            return False
        finally:
            connection.close()

    def answers_in_time(self) -> bool:
        deadline = time.monotonic() + _WAIT_SECONDS
        while not self.answers():
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.05)
        return True


@pytest.fixture
def case(tmp_path: Path) -> Iterator[_Case]:
    root = tmp_path / "repo"
    root.mkdir()
    planted = _Case(root)
    with planted.servers:
        yield planted
    for command in planted.commands:
        command.communicate(timeout=_WAIT_SECONDS)
    assert planted.servers.alive() == ()
    assert list(root.iterdir()) == []


def _ports(servers: fake.DevServers) -> list[int]:
    return [start.port for start in servers.starts()]


def test_a_wrapper_ends_and_leaves_its_server_behind(case: _Case) -> None:
    assert case.start("wrapper").wait(_WAIT_SECONDS) == 0
    (server,) = case.servers.alive()
    assert (server,) == case.servers.starts()
    assert server.port == case.port
    assert case.answers() and case.answers()


def test_a_foreground_command_is_the_server(case: _Case) -> None:
    command = case.start("foreground")
    assert case.answers_in_time() and case.answers()
    assert command.poll() is None
    assert case.servers.alive() == case.servers.starts()
    assert _ports(case.servers) == [case.port]


def test_a_failing_command_exits_with_an_error(case: _Case) -> None:
    _, stderr = case.start("failing").communicate(timeout=_WAIT_SECONDS)
    assert (case.commands[0].returncode, stderr) == (1, "the dev server cannot start\n")
    assert _ports(case.servers) == [case.port]
    assert case.servers.alive() == ()


def test_a_silent_server_runs_and_does_not_answer(case: _Case) -> None:
    command = case.start("silent")
    deadline = time.monotonic() + _WAIT_SECONDS
    while not case.servers.starts():
        assert time.monotonic() < deadline
        time.sleep(0.05)
    assert not case.answers()
    assert command.poll() is None
    assert case.servers.alive() == case.servers.starts()


def test_a_dying_server_answers_once(case: _Case) -> None:
    command = case.start("dying")
    assert case.answers_in_time()
    assert command.wait(_WAIT_SECONDS) == 0
    assert not case.answers()
    assert _ports(case.servers) == [case.port]
    assert case.servers.alive() == ()


def test_after_a_kill_the_next_start_is_listed_after_the_first(case: _Case) -> None:
    case.start("foreground")
    assert case.answers_in_time()
    case.servers.kill()
    assert case.servers.alive() == ()
    assert case.start("wrapper").wait(_WAIT_SECONDS) == 0
    first, second = case.servers.starts()
    assert case.servers.alive() == (second,)
    assert first.port == second.port == case.port


def test_a_failed_case_leaves_no_server_and_a_late_start_ends_by_itself(case: _Case) -> None:
    with pytest.raises(RuntimeError, match="the case failed"), case.servers:
        assert case.start("wrapper").wait(_WAIT_SECONDS) == 0
        raise RuntimeError("the case failed")
    assert case.servers.alive() == ()
    assert case.start("foreground").wait(_WAIT_SECONDS) == 1
    assert len(case.servers.starts()) == 2
    assert case.servers.alive() == ()


def test_the_plan_has_an_open_entry_and_a_file_for_each_title(tmp_path: Path) -> None:
    index, *files = fake.plant_ui_test_plan(tmp_path, ["The list opens", "A note is saved"])
    assert index == tmp_path / "state/ui_test_plans/feat_x_ui_test_plan.md"
    _, entries = index.read_text(encoding="utf-8").split(
        "\n## Phase 2 Readiness — Ordered Fix List\n"
    )
    assert entries.endswith(
        "\n\n1. [ ] **Test 1** — The list opens _(layer: app)_\n"
        "2. [ ] **Test 2** — A note is saved _(layer: app)_\n"
    )
    assert {path: path.read_text(encoding="utf-8").split("\n")[0] for path in files} == {
        tmp_path / "state/ui_test_plans/feat_x/ui_test_1.md": "### Test 1 — The list opens",
        tmp_path / "state/ui_test_plans/feat_x/ui_test_2.md": "### Test 2 — A note is saved",
    }


@pytest.mark.parametrize(
    ("answer", "document"),
    [
        (
            fake.tester_answers(3),
            {"outcome": "PASS", "findings_file": f"{_FOLDER}/qa_review_0_t3.md"},
        ),
        (
            fake.tester_answers(3, findings=[fake.UiFinding("Slow", "Should Fix")], round_number=2),
            {
                "outcome": "FAIL",
                "findings_file": f"{_FOLDER}_2/qa_review_0_t3.md",
                "must_fix_count": 0,
            },
        ),
        (
            fake.tester_answers(3, blocked="No account."),
            {"outcome": "blocked", "blocked_tests": [{"test_id": 3, "cause": "No account."}]},
        ),
        (
            fake.tester_answers(3, blocker="No browser."),
            {"outcome": "blocker", "blocker": "No browser."},
        ),
    ],
    ids=["pass", "failure", "blocked", "blocker"],
)
def test_a_return_is_valid_against_the_testers_schema(
    tmp_path: Path, answer: ScriptedAnswer, document: dict[str, object]
) -> None:
    contract = read_agent_contract(_PLUGIN, "qa-tester")
    reading = judge_agent_result(answer.reply, contract, tmp_path)
    assert isinstance(reading.result, Completed), reading.result
    assert reading.return_document == document
    named = document.get("findings_file")
    assert (named in answer.writes) if named else (answer.writes == {})


def test_a_text_that_holds_no_return_is_no_result(tmp_path: Path) -> None:
    answer = fake.tester_answers(3, reply="I ran the test.")
    contract = read_agent_contract(_PLUGIN, "qa-tester")
    reading = judge_agent_result(answer.reply, contract, tmp_path)
    assert reading.result == Failed("infra", "the result carries no return block")
    assert answer.writes == {}


def test_a_failures_findings_are_read_with_their_group_and_layers(tmp_path: Path) -> None:
    findings = [
        fake.UiFinding("Slow", "Should Fix"),
        fake.UiFinding("Lost note", layers=("app", "general")),
        fake.UiFinding("Uneven", "Nice to Have"),
    ]
    answer = fake.tester_answers(3, findings=findings)
    for relative, text in answer.writes.items():
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    read = read_test_findings(tmp_path, f"{_FOLDER}/qa_review_0_t3.md")
    assert [(finding.title, finding.entry, finding.group, finding.file) for finding in read] == [
        ("Slow", "Slow _(layer: app)_", "should", f"{_FOLDER}/finding_t3_1.md"),
        ("Lost note", "Lost note _(layer: app, general)_", "must", f"{_FOLDER}/finding_t3_2.md"),
        ("Uneven", "Uneven _(layer: app)_", "nice", f"{_FOLDER}/finding_t3_3.md"),
    ]
    assert '"must_fix_count": 1' in answer.reply
