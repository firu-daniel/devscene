"""The rule this file exists to enforce: a headless drive that takes a typed user-review round over
skips its interactive tests for good, and what went wrong in the tests is in that round's committed
observations once each, and told to the user at the end, however many sessions took part.

The takeover:
- It comes with a test ticked, one failed and a tester out. `R4` becomes `[-]` with
  `remote-skipped: qa` in one commit, no server and no tester is started, and the round goes on to
  its end.
- It does what a headless round does whose tests nobody began. Only what the session had ticked,
  committed or left on disk is there besides, and what no commit holds stays so, byte for byte.
- The command typed after it, whether the headless run stopped before or after the gates passed,
  tests nothing, leaves `R4` skipped and stops the server the first session left.

The observations, on a branch whose task run already noted the same test as blocked, of a round over
three sessions: a test blocked in two test rounds, no readable process table, three failed test
rounds, and a note the first session wrote while it had a finding to fix:
- each of the four has one entry of this round's, and the task run's entry stays as it was. The
  session that ended with a tester out adds its own entry on the work done again;
- the third session's last call prints the test still blocked and the server not checked;
- the entry on three rounds is there too when the user marks `R4` `[-]` at the question the third
  failed test round asks.

Every expected value is a literal written from the task plan's rules and the commit-message policy,
never taken from the output of the code under test.

Deliberately not covered:
- What a round shares with a task run: `test_terminal_tests_takeover.py`.
- The forms of a note that count as a report: `test_test_observations_host.py`.
- The other entries of a round's file: `test_terminal_round_observations.py`.
- The text of the run summary after a takeover, which counts the session's commits too.
"""

import re
from collections.abc import Callable
from pathlib import Path
from typing import Final, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from docs_catalog_drive_run import ScriptedAnswer
from fake_interactive_tests import UiFinding
from fake_launcher import ends
from round_fixtures import git
from round_planning_run import RoundPlanningRun, outcome_of, updates_statistics
from task_planning_run import (
    LEDGER,
    OBSERVATIONS,
    STATISTICS_WRITER,
    UI_INDEX,
    UI_TESTER,
    LandedCommit,
    answers_in_a_terminal,
    marked,
    set_aside_copies,
)
from terminal_docs_run import Action, SessionCut, drive_session

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]

_FOLDER: Final = "state/qa_reviews/feat_x_qa_review"
_BLANK: Final = UiFinding("The page is blank")
_tester = fake_interactive_tests.tester_answers


def _planted(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, observations: str | None = None
) -> RoundPlanningRun:
    """A session's round whose UI-test plan is updated, with `R4` open. `observations` is the file a
    task run committed before the round began."""
    root.mkdir()
    run = RoundPlanningRun(root, monkeypatch, qa=True, layers=True)
    if observations is not None:
        run.write(OBSERVATIONS, observations)
        run.commit(OBSERVATIONS)
    run.plant_fixed(typed=True)
    _mark(run, "RU", "x")
    run.restore_at_start()
    run.gates(ends("pass"))
    return run


def _mark(run: RoundPlanningRun, entry: str, mark: str) -> None:
    """Commits the ledger with the open `entry` at `mark`."""
    ledger = run.read(LEDGER)
    assert ledger.count(f"- [ ] {entry}. ") == 1, ledger
    run.write(LEDGER, ledger.replace(f"- [ ] {entry}. ", f"- [{mark}] {entry}. "))
    run.commit(LEDGER)


def _testers(run: RoundPlanningRun) -> int:
    return [each.agent for each in run.started].count(UI_TESTER)


# --- a takeover -----------------------------------------------------------------------------------

_TITLES: Final = ("It opens", "It lists", "It shares")
_PASSED: Final[_Commit] = (
    "chore: Mark UI test 1 passing for feat_x",
    (f"{_FOLDER}/qa_review_0_t1.md", UI_INDEX),
)
_SKIPPED: Final[_Commit] = ("chore: Add flow-progress ledger for feat_x", (LEDGER,))
_GATES_PASSED: Final[_Commit] = ("chore: Flow progress RG for feat_x", (LEDGER,))
_LEFT: Final = _tester(2, findings=[_BLANK]).writes


def _cut_in_the_test_round(run: RoundPlanningRun) -> None:
    """Test 1 passed, test 2 failed, and the tester of test 3 is out."""
    answers = answers_in_a_terminal({}, tests=[_tester(1), _tester(2, findings=[_BLANK])])
    drive_session(run, "user_review", answers, cut=SessionCut(3, wrote=False))
    assert _testers(run) == 3


def _subjects_and_files(commits: tuple[LandedCommit, ...]) -> list[_Commit]:
    return [(each.subject, each.files) for each in commits]


def _assert_skipped(ledger: str | None) -> None:
    assert ledger is not None
    assert "R4" in marked(ledger, "-")
    assert re.findall(r"^- remote-skipped: (\S+)", ledger, re.MULTILINE) == ["qa"]


def _assert_left_as_it_was(run: RoundPlanningRun) -> None:
    """What the session's tester of test 2 wrote."""
    assert {path: run.read(path) for path in _LEFT} == dict(_LEFT)
    assert outcome_of(run).uncommitted == tuple(f"?? {path}" for path in sorted(_LEFT))
    assert set_aside_copies(run) == {}


def test_a_headless_drive_skips_the_tests_a_session_began_and_ends_the_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    ended = (0, "consumed:\nnext: done\n", "")
    untouched = _planted(tmp_path / "untouched", monkeypatch)
    with untouched.with_ui_tests(_TITLES) as servers:
        planted = len(outcome_of(untouched).commits)
        untouched.script({STATISTICS_WRITER: [updates_statistics()]})
        assert untouched.drive_headless(until="R5") == ended
        assert servers.starts() == ()
    expected = outcome_of(untouched)

    run = _planted(tmp_path / "taken-over", monkeypatch)
    with run.with_ui_tests(_TITLES) as servers:
        _cut_in_the_test_round(run)
        left = outcome_of(run)
        began = servers.starts()
        assert len(began) == 1
        assert _subjects_and_files(left.commits[planted:]) == [_PASSED]
        assert "R4" in marked(left.ledger, " ")
        _assert_left_as_it_was(run)

        run.script({STATISTICS_WRITER: [updates_statistics()]})
        assert run.drive_headless(until="R5") == ended
        assert servers.starts() == began
    found = outcome_of(run)

    assert _testers(run) == 3
    assert [each.agent for each in run.started[3:]] == [each.agent for each in untouched.started]
    assert untouched.starts() == run.starts() == ["review_1_round_1"]
    assert found.commits[: len(left.commits)] == left.commits
    added = found.commits[len(left.commits) :]
    assert _subjects_and_files(added)[:2] == [_SKIPPED, _GATES_PASSED]
    for each in added:
        _assert_skipped(each.ledger)
    assert marked(found.ledger, " ") == ()

    # Not the trees: each run's configuration names its own dev server.
    assert [(each.subject, each.body, each.files, each.ledger) for each in added] == [
        (each.subject, each.body, each.files, each.ledger) for each in expected.commits[planted:]
    ]
    assert found.ledger == expected.ledger
    assert found.observations == expected.observations
    assert found.clarifications == expected.clarifications == {}

    _assert_left_as_it_was(run)
    of_the_session = {*_LEFT, *_PASSED[1]}
    assert {path: text for path, text in found.files.items() if path not in of_the_session} == {
        path: text for path, text in expected.files.items() if path != UI_INDEX
    }
    assert "1. [x] **Test 1**" in found.files[UI_INDEX]
    assert expected.files[UI_INDEX] == found.files[UI_INDEX].replace("1. [x]", "1. [ ]")


def _parks_at_the_gates(run: RoundPlanningRun) -> None:
    """No gate round is scripted, so the launcher's refusal is asked about."""
    run.gates()
    run.script({})
    assert run.drive_headless(until="RG") == (3, "stopped: park\n", "")
    assert "RG" in marked(run.read(LEDGER), " ")
    run.gates(ends("pass"))


def _stops_after_the_gates(run: RoundPlanningRun) -> None:
    run.script({})
    assert run.drive_headless(until="RG") == (3, "stopped: stop\n", "")
    assert "RG" in marked(run.read(LEDGER), "x")


@pytest.mark.parametrize(
    ("headless", "replies"),
    [(_parks_at_the_gates, ["Go on.\n"]), (_stops_after_the_gates, [])],
    ids=["before-the-gates", "after-the-gates"],
)
def test_the_command_typed_after_a_takeover_tests_nothing_and_stops_the_server_left(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    headless: Callable[[RoundPlanningRun], None],
    replies: list[str],
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path / "run", monkeypatch)
    with run.with_ui_tests(_TITLES) as servers:
        _cut_in_the_test_round(run)
        headless(run)
        _assert_skipped(git(run.copy, "show", f"HEAD:{LEDGER}"))
        assert len(servers.starts()) == 1
        assert servers.alive() == servers.starts()

        answers = answers_in_a_terminal({STATISTICS_WRITER: [updates_statistics()]})
        action = drive_session(run, "user_review", answers, replies=replies)
        assert servers.alive() == ()
        assert len(servers.starts()) == 1

    assert (action.kind, action.next_entry) == ("done", None), action
    assert _testers(run) == 3
    ledger = git(run.copy, "show", f"HEAD:{LEDGER}")
    _assert_skipped(ledger)
    assert marked(ledger, " ") == ()
    assert run.starts() == ["review_1_round_1"]
    _assert_left_as_it_was(run)


# --- the observations and the report --------------------------------------------------------------

# An entry's heading, category, evidence and cost.
_Entry: TypeAlias = tuple[str, str, str, str]

_ENTRY: Final = re.compile(
    r"^## (.+)\n- \*\*category:\*\* (.+)\n- \*\*evidence:\*\* (.+)\n- \*\*cost this run:\*\* (.+)$",
    re.MULTILINE,
)
_TASK_RUN: Final = """\
# Run driver — 2025-12-01T10:00:00Z

## UI test 1 was blocked
- **category:** tooling-gap
- **evidence:** The task run had no account.
- **cost this run:** one test without a verdict

"""
# What every round records of its agents and of its clean reviews.
_OF_EVERY_ROUND: Final = ("Agent sessions of this drive", "A phase or reviewer changed nothing")
_NOTES: Final = "state/scratch/session_observations/feat_x/user_review_1.md"

_BLOCKED: Final[_Entry] = (
    "UI test 1 was blocked in user-review round 1",
    "tooling-gap",
    "No second account.",
    "one test without a verdict",
)
_UNCHECKED: Final[_Entry] = (
    "The dev server of the interactive tests could not be checked in user-review round 1",
    "tooling-gap",
    "the process table could not be read",
    "the tests ran against a server not known to be the run's own",
)
_ROUNDS: Final[_Entry] = (
    "A unit needed three or more review rounds",
    "optimization",
    "the round's interactive tests: 3 rounds",
    "1 unit(s) with three or more rounds",
)
_NOTED: Final[_Entry] = (
    "The page had to be built twice",
    "flow-efficiency",
    "the first build kept the old page",
    "one minute",
)
# What the session that ended with a tester out adds.
_REDONE: Final[_Entry] = (
    "Work was redone after a resume",
    "flow-efficiency",
    "still running when the last drive was killed: test (qa-tester)",
    "the uncommitted work is done again",
)
_ONCE_EACH: Final = sorted([_BLOCKED, _UNCHECKED, _ROUNDS, _NOTED, _REDONE])

_BLOCKED_TOLD: Final = "interactive test 1 is still blocked: No second account."
_UNCHECKED_TOLD: Final = (
    "the dev server of the interactive tests could not be checked: the process table could not be "
    "read"
)


def _typed(
    run: RoundPlanningRun,
    *tests: ScriptedAnswer,
    fixes: int,
    cut: SessionCut | None = None,
    before_reply: Callable[[], None] | None = None,
) -> Action:
    """A session that has `fixes` findings fixed and answers one question, once `before_reply`
    acted."""
    closing = {} if cut is not None else {STATISTICS_WRITER: [updates_statistics()]}
    answers = answers_in_a_terminal(closing, tests=tests)
    action = drive_session(
        run,
        "user_review",
        answers,
        cut=cut,
        fixes=[{"src/page.txt": f"fix {_testers(run)}.{n}\n"} for n in range(fixes)],
        replies=["Go on.\n"],
        before_reply={} if before_reply is None else {1: before_reply},
    )
    assert not answers.get(UI_TESTER), "a tester was not sent out"
    return action


def _two_sessions(run: RoundPlanningRun) -> None:
    """Two failed test rounds, with the tester of the third one out."""
    blocked = _tester(1, blocked="No second account.")
    action = _typed(run, blocked, _tester(2, findings=[_BLANK]), fixes=0)
    assert (action.kind, action.next_entry) == ("done", "R4"), action
    run.notes_tests(_NOTED[0], evidence=_NOTED[2])
    _typed(
        run,
        _tester(1, findings=[_BLANK], round_number=2),
        _tester(2, round_number=2),
        fixes=2,
        # The third agent out is the third test round's tester.
        cut=SessionCut(3, wrote=False),
    )


def _assert_each_observation_once(run: RoundPlanningRun) -> None:
    text = git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    assert text.startswith(_TASK_RUN), text
    of_the_round = text.removeprefix(_TASK_RUN)
    entries: list[_Entry] = _ENTRY.findall(of_the_round)
    assert len(entries) == len(re.findall(r"^## ", of_the_round, re.MULTILINE)), text
    assert sorted(entry for entry in entries if entry[0] not in _OF_EVERY_ROUND) == _ONCE_EACH
    assert run.read(OBSERVATIONS) == text
    assert not run.exists(_NOTES)


def test_three_sessions_leave_each_observation_once_and_the_last_call_tells_the_user(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_interactive_tests.refuse_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path / "run", monkeypatch, observations=_TASK_RUN)
    with run.with_ui_tests(_TITLES[:2]):
        _two_sessions(run)
        action = _typed(
            run,
            _tester(1, findings=[_BLANK], round_number=3),
            _tester(1, blocked="No second account."),
            fixes=1,
        )

    assert (action.kind, action.next_entry) == ("done", None), action
    told = [note for note in action.notes if note.startswith(("interactive test ", "the dev "))]
    assert told == [_BLOCKED_TOLD, _UNCHECKED_TOLD]
    assert "R4" in marked(run.read(LEDGER), "x")
    _assert_each_observation_once(run)


def test_three_failed_test_rounds_are_noted_when_the_user_skips_the_tests_at_the_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_interactive_tests.refuse_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path / "run", monkeypatch, observations=_TASK_RUN)
    with run.with_ui_tests(_TITLES[:2]):
        _two_sessions(run)
        action = _typed(
            run,
            _tester(1, findings=[_BLANK], round_number=3),
            fixes=0,
            before_reply=lambda: _mark(run, "R4", "-"),
        )

    assert (action.kind, action.next_entry) == ("done", None), action
    assert "3 rounds of the interactive tests failed" in run.question(1)
    assert "R4" in marked(run.read(LEDGER), "-")
    _assert_each_observation_once(run)
