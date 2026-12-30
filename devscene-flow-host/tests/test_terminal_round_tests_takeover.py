"""The rule this file exists to enforce: a headless drive that takes a typed user-review round over
skips its interactive tests and their fixes for good, and what went wrong in them is in that round's
committed observations once each, however many sessions took part. The user is told at the end which
test is still blocked and that the server was not checked.

The takeover:
- It comes with a test ticked, one failed and a tester out, or with the implementer of the failed
  test round's second finding out, which has written. `R4` becomes `[-]` with `remote-skipped: qa`
  in one commit, no server, no tester and no agent of the open finding is started, and the round
  goes on to its end.
- It does what a headless round does whose tests nobody began. Only what the session had ticked,
  committed or left on disk is there besides. What a tester left stays uncommitted, byte for byte.
  What the implementer left is put back before the first gate round starts, and when that one fails,
  the commit of the test fix holds none of it.
- The command typed after it tests and fixes nothing, leaves `R4` skipped and stops a server the
  first session left. With a tester out the headless run stops before or after the gates passed,
  with an implementer out before them.

The observations, on a branch whose task run already noted the same test as blocked, of a round over
three sessions: a test blocked in two test rounds, no readable process table, three failed test
rounds, a fix with three failed reviews, a finding closed without a fix in the first session and one
in the last, and a fix whose commit holds no work. The notes file, as a session of an earlier
version wrote it, reports the finding closed in the first session and a problem of its own:
- each condition has one entry of this round's, with the cause and the test round, the note of the
  closed finding adds none, and the session's own problem has its entry. The task run's entry stays
  as it was. Each session that ended with an agent out adds its own entry on the work done again;
- the third session's last call prints the test still blocked and the server not checked, and
  nothing of the report file a session of an earlier version left, which stays as it was;
- the entries are there too when the user marks `R4` `[-]` at the question the third failed test
  round asks, the closed finding of the last session apart.

Every expected value is a literal written from the task plan's rules and the commit-message policy,
never taken from the output of the code under test.

Deliberately not covered:
- What a round shares with a task run: `test_terminal_tests_takeover.py`.
- The forms of a note that count as a report: `test_test_observations_host.py`.
- The other entries of a round's file: `test_terminal_round_observations.py`.
- The text of the run summary after a takeover, which counts the session's commits too.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from docs_catalog_drive_run import SCREEN_REVIEWER, ScriptedAnswer
from fake_interactive_tests import UiFinding
from fake_launcher import LauncherStep, ends
from round_fixtures import git
from round_planning_run import (
    LAYER_REVIEWER,
    CommitFiles,
    RoundPlanningRun,
    gate_key,
    outcome_of,
    reviews_test_fix,
    reviews_test_round_fix,
    updates_statistics,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    LEDGER,
    OBSERVATIONS,
    STATISTICS_WRITER,
    UI_INDEX,
    UI_TESTER,
    AgentAnswer,
    Finding,
    LandedCommit,
    Script,
    answers_in_a_terminal,
    checks_fix_plan,
    implements,
    marked,
    set_aside_copies,
    writes_fix_plan,
)
from terminal_docs_run import Action, SessionCut, drive_session

_PAGE: Final = "src/page.txt"
_FOLDER: Final = "state/qa_reviews/feat_x_qa_review"
_MERGED: Final = f"{_FOLDER}/qa_review_0.md"
_REVIEWS: Final = "state/qa_review_point_reviews/feat_x_qa_review"
_BLANK: Final = UiFinding("The page is blank")
_EMPTY: Final = UiFinding("The list is empty")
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


# --- a takeover -----------------------------------------------------------------------------------

_TITLES: Final = ("It opens", "It lists", "It shares")
_PASSED: Final[CommitFiles] = (
    "chore: Mark UI test 1 passing for feat_x",
    (f"{_FOLDER}/qa_review_0_t1.md", UI_INDEX),
)
_FOUND: Final[CommitFiles] = (
    "chore: add code review for feat_x",
    (
        f"{_FOLDER}/finding_t2_1.md",
        f"{_FOLDER}/finding_t3_1.md",
        _MERGED,
        f"{_FOLDER}/qa_review_0_t2.md",
        f"{_FOLDER}/qa_review_0_t3.md",
    ),
)
_FIXED: Final[CommitFiles] = (
    "fix: QA finding 1 — The page is blank",
    (_PAGE, f"{_REVIEWS}/item_1/review_0.md", _MERGED),
)
_SKIPPED: Final[CommitFiles] = ("chore: Add flow-progress ledger for feat_x", (LEDGER,))
_GATES_PASSED: Final[CommitFiles] = ("chore: Flow progress RG for feat_x", (LEDGER,))
# What the interrupted implementer leaves: a changed tracked file and a new one.
_HALF_MADE: Final[Mapping[str, str]] = {_PAGE: "half made\n", "src/left.txt": "left behind\n"}


def _cut_in_the_test_round(run: RoundPlanningRun) -> None:
    """Test 1 passed, test 2 failed, and the tester of test 3 is out."""
    answers = answers_in_a_terminal({}, tests=[_tester(1), _tester(2, findings=[_BLANK])])
    drive_session(run, "user_review", answers, cut=SessionCut(3, wrote=False))


def _cut_in_the_fixes(run: RoundPlanningRun) -> None:
    """Test 1 passed, the other two failed, the first finding is fixed, and the implementer of the
    second one is out."""
    tests = [_tester(1), _tester(2, findings=[_BLANK]), _tester(3, findings=[_EMPTY])]
    drive_session(
        run,
        "user_review",
        answers_in_a_terminal({}, tests=tests),
        cut=SessionCut(6, wrote=True),
        fixes=[{_PAGE: "fix 1\n"}, _HALF_MADE],
    )


@dataclass(frozen=True)
class _Session:
    """A session that `cut` ends: its commits, the agents it sent out, the files it left in no
    commit with git's status of them, and those a headless drive leaves of them."""

    cut: Callable[[RoundPlanningRun], None]
    commits: Sequence[CommitFiles]
    agents: Sequence[str]
    left: Mapping[str, str]
    status: tuple[str, ...]
    kept: Mapping[str, str]
    server_left: bool


_TESTERS_FILES: Final = _tester(2, findings=[_BLANK]).writes
_A_TEST_ROUND_OPEN: Final = _Session(
    cut=_cut_in_the_test_round,
    commits=(_PASSED,),
    agents=(UI_TESTER,) * 3,
    left=_TESTERS_FILES,
    status=tuple(f"?? {path}" for path in sorted(_TESTERS_FILES)),
    kept=_TESTERS_FILES,
    server_left=True,
)
_A_FIX_OPEN: Final = _Session(
    cut=_cut_in_the_fixes,
    commits=(_PASSED, _FOUND, _FIXED),
    agents=(*(UI_TESTER,) * 3, IMPLEMENTER, LAYER_REVIEWER, IMPLEMENTER),
    left=_HALF_MADE,
    status=(f" M {_PAGE}", "?? src/left.txt"),
    kept={},
    # The server is stopped once a test round ends.
    server_left=False,
)


def _agents(run: RoundPlanningRun) -> list[str]:
    return [each.agent for each in run.started]


def _subjects_and_files(commits: Sequence[LandedCommit]) -> list[CommitFiles]:
    return [(each.subject, each.files) for each in commits]


def _assert_skipped(ledger: str | None) -> None:
    assert ledger is not None
    assert "R4" in marked(ledger, "-")
    assert re.findall(r"^- remote-skipped: (\S+)", ledger, re.MULTILINE) == ["qa"]


def _assert_uncommitted(
    run: RoundPlanningRun, files: Mapping[str, str], status: Sequence[str]
) -> None:
    """`files` alone are in no commit, and none was set aside."""
    assert {path: run.read(path) for path in files} == dict(files)
    assert outcome_of(run).uncommitted == tuple(status)
    assert set_aside_copies(run) == {}


def _assert_taken_over(run: RoundPlanningRun, session: _Session) -> None:
    """What a headless drive leaves of the files no commit holds."""
    _assert_uncommitted(run, session.kept, session.status if session.kept else ())
    assert not run.exists("src/left.txt")
    if _FIXED in session.commits:
        assert run.read(_PAGE) == "fix 1\n"


_MENDED: Final = "src/mended.txt"
_GATE_ROUND: Final = "review_1_round_1"
_GATES_FIX: Final[Script] = {
    FIX_PLAN_WRITER: [writes_fix_plan([Finding(1, "Mend the test")], gate_key=gate_key())],
    ARCHITECTURE_REVIEWER: [checks_fix_plan(gate_key=gate_key())],
    IMPLEMENTER: [implements({_MENDED: "mended\n"})],
    LAYER_REVIEWER: [reviews_test_fix(1)],
}
_GATES_FIXED: Final[Sequence[CommitFiles]] = (
    (
        "chore: add code review for feat_x",
        (
            f"state/test_fix_plan_reviews/feat_x_{_GATE_ROUND}/review_0.md",
            f"state/test_fix_plans/feat_x_{_GATE_ROUND}.md",
            f"state/test_fix_plans/feat_x_{_GATE_ROUND}/finding_1.md",
        ),
    ),
    (
        "fix: Test fix 1 — Mend the test",
        (
            _MENDED,
            f"state/test_fix_plans/feat_x_{_GATE_ROUND}.md",
            f"state/test_fix_point_reviews/feat_x_{_GATE_ROUND}/item_1/review_0.md",
        ),
    ),
)


@pytest.mark.parametrize(
    ("session", "gates", "of_the_gates", "gate_commits"),
    [
        (_A_TEST_ROUND_OPEN, [ends("pass")], {}, ()),
        (_A_FIX_OPEN, [ends("pass")], {}, ()),
        (_A_FIX_OPEN, [ends("fail"), ends("pass")], _GATES_FIX, _GATES_FIXED),
    ],
    ids=["a-test-round-open", "a-fix-open", "a-fix-open-and-a-failed-gate-round"],
)
def test_a_headless_drive_skips_the_tests_a_session_began_and_ends_the_round(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    session: _Session,
    gates: Sequence[LauncherStep],
    of_the_gates: Script,
    gate_commits: Sequence[CommitFiles],
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    script = {STATISTICS_WRITER: [updates_statistics()], **of_the_gates}
    ended = (0, "consumed:\nnext: done\n", "")
    untouched = _planted(tmp_path / "untouched", monkeypatch)
    untouched.gates(*gates)
    with untouched.with_ui_tests(_TITLES) as servers:
        planted = len(outcome_of(untouched).commits)
        untouched.script(script)
        assert untouched.drive_headless(until="R5") == ended
        assert servers.starts() == ()
    expected = outcome_of(untouched)

    run = _planted(tmp_path / "taken-over", monkeypatch)
    run.gates(*gates)
    with run.with_ui_tests(_TITLES) as servers:
        session.cut(run)
        left = outcome_of(run)
        began = servers.starts()
        assert len(began) == 1
        assert _agents(run) == list(session.agents)
        assert _subjects_and_files(left.commits[planted:]) == list(session.commits)
        assert "R4" in marked(left.ledger, " ")
        _assert_uncommitted(run, session.left, session.status)

        run.script(script)
        assert run.drive_headless(until="R5") == ended
        assert servers.starts() == began
    found = outcome_of(run)

    assert _agents(run) == [*session.agents, *_agents(untouched)]
    rounds = [f"review_1_round_{n}" for n in range(1, 1 + len(gates))]
    assert untouched.starts() == run.starts() == rounds
    # A gate round records its commit only when no file outside the state directory was uncommitted
    # at its start.
    assert run.exists(f"state/test_run_logs/feat_x/{_GATE_ROUND}.commit")
    assert found.commits[: len(left.commits)] == left.commits
    added = found.commits[len(left.commits) :]
    until_the_gates_passed = [_SKIPPED, *gate_commits, _GATES_PASSED]
    assert _subjects_and_files(added)[: len(until_the_gates_passed)] == until_the_gates_passed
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

    _assert_taken_over(run, session)
    of_the_session = {*session.kept, *(path for _, files in session.commits for path in files)}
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
    ("session", "headless", "replies"),
    [
        (_A_TEST_ROUND_OPEN, _parks_at_the_gates, ["Go on.\n"]),
        (_A_TEST_ROUND_OPEN, _stops_after_the_gates, []),
        (_A_FIX_OPEN, _parks_at_the_gates, ["Go on.\n"]),
    ],
    ids=["a-test-round-before-the-gates", "a-test-round-after-the-gates", "a-fix-before-the-gates"],
)
def test_the_command_typed_after_a_takeover_tests_and_fixes_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    session: _Session,
    headless: Callable[[RoundPlanningRun], None],
    replies: list[str],
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path / "run", monkeypatch)
    with run.with_ui_tests(_TITLES) as servers:
        session.cut(run)
        headless(run)
        _assert_skipped(git(run.copy, "show", f"HEAD:{LEDGER}"))
        _assert_taken_over(run, session)
        assert len(servers.starts()) == 1
        assert servers.alive() == (servers.starts() if session.server_left else ())

        answers = answers_in_a_terminal({STATISTICS_WRITER: [updates_statistics()]})
        action = drive_session(run, "user_review", answers, replies=replies)
        assert servers.alive() == ()
        assert len(servers.starts()) == 1

    assert action.kind == "done", action
    # Each answer is screened before it is used.
    of_the_call = [SCREEN_REVIEWER] * len(replies) + [STATISTICS_WRITER]
    assert _agents(run) == [*session.agents, *of_the_call]
    ledger = git(run.copy, "show", f"HEAD:{LEDGER}")
    _assert_skipped(ledger)
    assert marked(ledger, " ") == ()
    assert run.starts() == [_GATE_ROUND]
    _assert_taken_over(run, session)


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
# What a session of an earlier version had the user told at the round's end.
_REPORT: Final = "state/scratch/session_report/feat_x/user_review_1.md"
_REPORT_TEXT: Final = "The empty page has no title.\n"

# Why the first and the last session's finding was closed without a fix.
_REFUSED: Final = "the write is refused"
_GENERATED: Final = "the page is generated"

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
    "Finding 2 of round 1 of the interactive tests: 3 rounds; "
    "the round's interactive tests: 3 rounds",
    "2 unit(s) with three or more rounds",
)
_NOTED: Final[_Entry] = (
    "The page had to be built twice",
    "flow-efficiency",
    "the first build kept the old page",
    "one minute",
)


def _redone(agent: str) -> _Entry:
    """What a session that ended with `agent` out adds."""
    return (
        "Work was redone after a resume",
        "flow-efficiency",
        f"still running when the last drive was killed: {agent}",
        "the uncommitted work is done again",
    )


_BLOCKED_TOLD: Final = "interactive test 1 is still blocked: No second account."
_UNCHECKED_TOLD: Final = (
    "the dev server of the interactive tests could not be checked: the process table could not be "
    "read"
)


def _typed(
    run: RoundPlanningRun,
    *tests: ScriptedAnswer,
    implementers: Sequence[AgentAnswer] = (),
    reviewers: Sequence[AgentAnswer] = (),
    cut: SessionCut | None = None,
    before_reply: Callable[[], None] | None = None,
) -> Action:
    """A session that answers one question, once `before_reply` acted. Every answer scripted is
    given."""
    script: dict[str, Sequence[AgentAnswer]] = {
        IMPLEMENTER: implementers,
        LAYER_REVIEWER: reviewers,
    }
    if cut is None:
        script[STATISTICS_WRITER] = [updates_statistics()]
    answers = answers_in_a_terminal(script, tests=tests)
    action = drive_session(
        run,
        "user_review",
        answers,
        cut=cut,
        replies=["Go on.\n"],
        before_reply={} if before_reply is None else {1: before_reply},
    )
    for agent in (UI_TESTER, IMPLEMENTER, LAYER_REVIEWER):
        assert not answers.get(agent), f"{agent} was not sent out"
    return action


def _prohibited(test: int, folder: int, cause: str) -> AgentAnswer:
    """The implementer's answer about the finding of `test` in test round `folder`, whose file then
    has the record of why the fix was not made."""
    name = _FOLDER if folder == 1 else f"{_FOLDER}_{folder}"
    path = f"{name}/finding_t{test}_1.md"
    finding = _tester(test, findings=[_BLANK], round_number=folder).writes[path]
    record = {path: f"{finding}\n## Disposition\n\n**Cause:** {cause}\n"}
    return implements(record, outcome="prohibited", cause=cause)


def _commit_with(run: RoundPlanningRun, record: str) -> str:
    """The short id of the one commit of a finding 1 whose body opens with `record`."""
    listed = git(run.copy, "log", "--format=%h %s", "--fixed-strings", f"--grep={record}")
    [line] = listed.splitlines()
    sha, _, subject = line.partition(" ")
    assert subject == "fix: QA finding 1 — The page is blank"
    return sha


def _closed(run: RoundPlanningRun, cause: str) -> str:
    return _commit_with(run, f"record disposition of Finding 1 — {cause}")


def _two_sessions(run: RoundPlanningRun) -> None:
    """Two failed test rounds with their fixes, and the tester of the third one out."""
    _typed(
        run,
        _tester(1, blocked="No second account."),
        _tester(2, findings=[_BLANK, _EMPTY]),
        implementers=[_prohibited(2, 1, _REFUSED)],
        # The fourth agent out is the second finding's implementer.
        cut=SessionCut(4, wrote=False),
    )
    run.notes_tests(
        f"QA finding 1 was closed without a fix ({_closed(run, _REFUSED)})",
        evidence=f"finding 1 of round 1 stays: {_REFUSED}",
    )
    run.notes_tests(_NOTED[0], evidence=_NOTED[2])
    run.write(_REPORT, _REPORT_TEXT)
    _typed(
        run,
        _tester(1, findings=[_BLANK], round_number=2),
        _tester(2, round_number=2),
        implementers=[
            *(implements({_PAGE: f"fix {n}\n"}) for n in range(4)),
            # The one end of a fix that commits no work.
            implements(outcome="park_point_landed", cause="0a1b2c3 ci: Add the job"),
        ],
        reviewers=[reviews_test_round_fix(2, i, passed=i == 3, layer="app") for i in range(4)],
        # Eight agents of the second finding, two testers and an implementer, then the third test
        # round's tester.
        cut=SessionCut(12, wrote=False),
    )


def _assert_each_observation_once(run: RoundPlanningRun, *closed: str) -> None:
    """`closed` is the causes of the findings closed without a fix, oldest first."""
    without_work = _commit_with(run, "mark Finding 1 done — ")
    once_each: list[_Entry] = [
        *(_BLOCKED, _UNCHECKED, _ROUNDS, _NOTED),
        (
            "A unit's commit changed only its index",
            "optimization",
            f"QA finding 1 ({without_work}): {_FOLDER}_2/qa_review_0.md, {_REVIEWS}_2/item_1",
            "1 commit(s) with no work file",
        ),
        (
            "A unit was closed without a fix",
            "agent-contract",
            "; ".join(f"QA finding 1 ({_closed(run, cause)}): {cause}" for cause in closed),
            f"{len(closed)} unit(s) closed without a fix",
        ),
        *(_redone("implement (layer-implementer)"), _redone("test (qa-tester)")),
    ]
    text = git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    assert text.startswith(_TASK_RUN), text
    of_the_round = text.removeprefix(_TASK_RUN)
    entries: list[_Entry] = _ENTRY.findall(of_the_round)
    assert len(entries) == len(re.findall(r"^## ", of_the_round, re.MULTILINE)), text
    found = sorted(entry for entry in entries if entry[0] not in _OF_EVERY_ROUND)
    assert found == sorted(once_each)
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
            implementers=[_prohibited(1, 3, _GENERATED)],
        )

    assert action.kind == "done", action
    told = [note for note in action.notes if note.startswith(("interactive test ", "the dev "))]
    assert told == [_BLOCKED_TOLD, _UNCHECKED_TOLD]
    assert _REPORT_TEXT.strip() not in "\n".join(action.notes)
    assert run.read(_REPORT) == _REPORT_TEXT
    assert "R4" in marked(run.read(LEDGER), "x")
    _assert_each_observation_once(run, _REFUSED, _GENERATED)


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
            before_reply=lambda: _mark(run, "R4", "-"),
        )

    assert action.kind == "done", action
    assert "3 rounds of the interactive tests failed" in run.question(1)
    assert "R4" in marked(run.read(LEDGER), "-")
    _assert_each_observation_once(run, _REFUSED)
