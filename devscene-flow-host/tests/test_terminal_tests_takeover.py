"""The rule this file exists to enforce: a headless drive that takes a typed task run over skips the
interactive tests for good, and what went wrong in the tests is in the committed observations once
each, however many sessions took part.

The takeover:
- It comes in round 1, with a test ticked, one failed and a tester out, or with the implementer of
  the round's second finding out, which has written. `E` becomes `[-]` with `remote-skipped: qa` in
  one commit, no server, no tester and no implementer is started, and the run goes on to its gates.
- It does what a headless run does whose tests nobody began. Only what the session had ticked,
  committed or left on disk is there besides, and what no commit holds stays so, byte for byte.
- The command typed after it tests and fixes nothing, leaves `E` skipped and what no commit holds as
  it is, and stops the server the first session left.

The observations, of a run over three sessions with a test blocked in two rounds, no readable
process table, three failed rounds, a note the first session wrote, and a finding closed without a
fix in the first session, which noted it, and one in the third, which did not:
- each of the six has one entry, and each finding's gives its cause. A session that ended with a
  tester out adds its own entry on the work done again;
- where the first session ran the tests from its instructions, and noted the blocked test and the
  unverified server under headings of its own, its two notes stand and the flow host adds neither.

Every expected value is a literal written from the task plan's rules and the commit-message policy,
never taken from the output of the code under test.

Deliberately not covered:
- The forms of a note that count as a report: `test_test_observations_host.py`.
- The question a session begun from its instructions gets about changed graphs:
  `test_terminal_tests_interruptions.py`.
- A takeover of a user-review round, whose tests the session runs itself.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Final, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
from docs_catalog_drive_run import ScriptedAnswer
from fake_interactive_tests import DevServers, UiFinding
from fake_launcher import ends
from round_fixtures import commit, git
from task_planning_run import (
    IMPLEMENTER,
    LEDGER,
    OBSERVATIONS,
    STATISTICS_WRITER,
    UI_INDEX,
    UI_TESTER,
    AgentAnswer,
    LandedCommit,
    Outcome,
    TaskPlanningRun,
    answers_in_a_terminal,
    implements,
    marked,
    outcome_of,
    set_aside_copies,
    writes_statistics,
)
from terminal_docs_run import Action, SessionCut, drive_session

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]

_PAGE: Final = "app/page.txt"
_FOLDER: Final = "state/qa_reviews/feat_x_qa_review"
_MERGED: Final = f"{_FOLDER}/qa_review_0.md"
_NOTES: Final = "state/scratch/session_observations/feat_x.md"
_BLANK: Final = UiFinding("The page is blank")
_EMPTY: Final = UiFinding("The list is empty")

_tester = fake_interactive_tests.tester_answers


def _planted(root: Path, monkeypatch: pytest.MonkeyPatch, *, closes: bool) -> TaskPlanningRun:
    root.mkdir()
    run = TaskPlanningRun(root, monkeypatch, closes=closes)
    run.restore_at_start()
    run.commit_reviews(tests_open=True)
    run.gates(ends("pass"))
    return run


def _typed(
    run: TaskPlanningRun,
    *tests: ScriptedAnswer,
    cut: SessionCut | None = None,
    replies: Sequence[str] = (),
    fixes: Sequence[Mapping[str, str]] = (),
    refused: Sequence[AgentAnswer] = (),
) -> Action:
    """`refused` is what the implementers after those of `fixes` answer."""
    script = {STATISTICS_WRITER: [writes_statistics()], IMPLEMENTER: refused}
    answers = answers_in_a_terminal(script, tests=tests)
    action = drive_session(run, "task", answers, cut=cut, replies=replies, fixes=fixes)
    assert not answers.get(UI_TESTER), "a tester was not sent out"
    assert not answers[IMPLEMENTER], "an implementer was not sent out"
    return action


def _sent(run: TaskPlanningRun) -> tuple[int, int]:
    """The number of testers and of implementers sent out."""
    agents = [each.agent for each in run.started]
    return agents.count(UI_TESTER), agents.count(IMPLEMENTER)


# --- a takeover -----------------------------------------------------------------------------------

_TITLES: Final = ("It opens", "It lists", "It shares")
_SKIPPED: Final[_Commit] = ("chore: Add flow-progress ledger for feat_x", (LEDGER,))
_GATES_PASSED: Final[_Commit] = ("chore: Flow progress G for feat_x", (LEDGER,))
_PASSED: Final[_Commit] = (
    "chore: Mark UI test 1 passing for feat_x",
    (f"{_FOLDER}/qa_review_0_t1.md", UI_INDEX),
)
_FOUND: Final[_Commit] = (
    "chore: add code review for feat_x",
    (
        f"{_FOLDER}/finding_t2_1.md",
        f"{_FOLDER}/finding_t3_1.md",
        _MERGED,
        f"{_FOLDER}/qa_review_0_t2.md",
        f"{_FOLDER}/qa_review_0_t3.md",
    ),
)
_FIXED: Final[_Commit] = ("fix: QA finding 1 — The page is blank", (_PAGE, _MERGED))
# What the interrupted implementer leaves.
_HALF_MADE: Final = {_PAGE: "half made\n", "app/left.txt": "left behind\n"}


def _cut_in_the_round(run: TaskPlanningRun) -> None:
    cut = SessionCut(3, wrote=False)
    _typed(run, _tester(1), _tester(2, findings=[_BLANK]), cut=cut)


def _cut_in_the_fixes(run: TaskPlanningRun) -> None:
    _typed(
        run,
        _tester(1),
        _tester(2, findings=[_BLANK]),
        _tester(3, findings=[_EMPTY]),
        # The fifth agent out is the second implementer.
        cut=SessionCut(5, wrote=True),
        fixes=[{_PAGE: "fix 1\n"}, _HALF_MADE],
    )


def _source_files(run: TaskPlanningRun) -> dict[str, str]:
    return {path: run.read(path) for path in _HALF_MADE if run.exists(path)}


def _subjects_and_files(commits: Sequence[LandedCommit]) -> list[_Commit]:
    return [(each.subject, each.files) for each in commits]


def _after_the_plan(outcome: Outcome) -> tuple[LandedCommit, ...]:
    assert [each.subject for each in outcome.commits[:3]] == ["fixture", "reviews", "ui tests"]
    return outcome.commits[3:]


def _assert_skipped(ledger: str | None) -> None:
    assert ledger is not None
    assert "E" in marked(ledger, "-")
    assert re.findall(r"^- remote-skipped: (\S+)", ledger, re.MULTILINE) == ["qa"]


@pytest.mark.parametrize(
    ("leave", "sessions", "uncommitted", "source", "agents"),
    [
        (
            _cut_in_the_round,
            [_PASSED],
            [f"?? {_FOLDER}/finding_t2_1.md", f"?? {_FOLDER}/qa_review_0_t2.md"],
            {},
            (3, 0),
        ),
        (
            _cut_in_the_fixes,
            [_PASSED, _FOUND, _FIXED],
            [f" M {_PAGE}", "?? app/left.txt"],
            _HALF_MADE,
            (3, 2),
        ),
    ],
    ids=["a-round-open", "a-fix-open"],
)
def test_a_headless_drive_skips_the_tests_a_session_began(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    leave: Callable[[TaskPlanningRun], None],
    sessions: Sequence[_Commit],
    uncommitted: Sequence[str],
    source: Mapping[str, str],
    agents: tuple[int, int],
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    untouched = _planted(tmp_path / "untouched", monkeypatch, closes=False)
    with untouched.with_ui_tests(_TITLES) as servers:
        untouched.script({})
        answered = untouched.drive(until="G")
        assert servers.starts() == ()
    expected = outcome_of(untouched)

    run = _planted(tmp_path / "taken-over", monkeypatch, closes=False)
    with run.with_ui_tests(_TITLES) as servers:
        leave(run)
        left = outcome_of(run)
        began = servers.starts()
        assert _sent(run) == agents
        assert _subjects_and_files(_after_the_plan(left)) == list(sessions)
        assert left.uncommitted == tuple(uncommitted)
        assert _source_files(run) == source

        run.script({})
        assert run.drive(until="G") == answered
        assert servers.starts() == began
    found = outcome_of(run)

    assert _sent(run) == agents
    assert found.commits[: len(left.commits)] == left.commits
    added = found.commits[len(left.commits) :]
    assert _subjects_and_files(added) == [_SKIPPED, _GATES_PASSED]
    assert "E" in marked(left.ledger, " ")
    for each in added:
        _assert_skipped(each.ledger)
    assert run.starts() == ["task_round_1"]

    # Not the trees: each run's configuration names its own dev server.
    nobodys = _after_the_plan(expected)
    assert [(each.subject, each.body, each.files, each.ledger) for each in added] == [
        (each.subject, each.body, each.files, each.ledger) for each in nobodys
    ]
    assert found.ledger == expected.ledger
    # The planted ledger has `Do` ticked, so each typed call commits its own observations.
    assert found.observations[len(left.observations) :] == expected.observations
    assert found.clarifications == expected.clarifications
    assert found.summary == expected.summary
    assert untouched.starts() == run.starts()

    # Nothing of the session's is changed, committed or moved.
    assert found.files == left.files
    assert found.uncommitted == left.uncommitted
    assert _source_files(run) == source
    assert set_aside_copies(run) == {}
    began_files = {path for path in found.files if path.startswith(_FOLDER)}
    assert began_files == {path for _, files in sessions for path in files if _FOLDER in path} | {
        line.removeprefix("?? ") for line in uncommitted if _FOLDER in line
    }
    assert {p: t for p, t in found.files.items() if p not in {*began_files, UI_INDEX}} == {
        p: t for p, t in expected.files.items() if p != UI_INDEX
    }
    assert "1. [x] **Test 1**" in found.files[UI_INDEX]
    assert expected.files[UI_INDEX] == found.files[UI_INDEX].replace("1. [x]", "1. [ ]")


@pytest.mark.parametrize(
    ("leave", "until", "sessions", "agents"),
    [
        (_cut_in_the_round, "E", [_PASSED], (3, 0)),
        (_cut_in_the_round, "G", [_PASSED], (3, 0)),
        (_cut_in_the_fixes, "E", [_PASSED, _FOUND, _FIXED], (3, 2)),
    ],
    ids=["a-round-before-the-gates", "a-round-after-the-gates", "a-fix-before-the-gates"],
)
def test_the_command_typed_after_a_takeover_tests_and_fixes_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    leave: Callable[[TaskPlanningRun], None],
    until: str,
    sessions: Sequence[_Commit],
    agents: tuple[int, int],
) -> None:
    fake_interactive_tests.plant_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path / "run", monkeypatch, closes=False)
    with run.with_ui_tests(_TITLES) as servers:
        leave(run)
        left = outcome_of(run)
        source = _source_files(run)
        run.script({})
        run.drive(until=until)
        (run.copy / "state" / "STOP").unlink(missing_ok=True)
        assert run.starts() == ([] if until == "E" else ["task_round_1"])
        # The server is stopped once a round ends, so none is left while its findings are fixed.
        _assert_the_first_is(servers, alive=leave is _cut_in_the_round)

        action = _typed(run)
        assert servers.alive() == ()
        assert len(servers.starts()) == 1

    assert (action.kind, action.next_entry) == ("done", None), action
    assert _sent(run) == agents
    outcome = outcome_of(run)
    commits = _after_the_plan(outcome)
    assert _subjects_and_files(commits) == [*sessions, _SKIPPED, _GATES_PASSED]
    for each in commits[len(sessions) :]:
        _assert_skipped(each.ledger)
    _assert_skipped(outcome.ledger)
    assert run.starts() == ["task_round_1"]
    assert outcome.uncommitted == left.uncommitted
    assert _source_files(run) == source
    assert set_aside_copies(run) == {}


def _assert_the_first_is(servers: DevServers, *, alive: bool) -> None:
    assert len(servers.starts()) == 1
    assert servers.alive() == (servers.starts() if alive else ())


# --- the observations -----------------------------------------------------------------------------

# An entry's heading, category, evidence and cost.
_Entry: TypeAlias = tuple[str, str, str, str]

_ENTRY: Final = re.compile(
    r"^## (.+)\n- \*\*category:\*\* (.+)\n- \*\*evidence:\*\* (.+)\n- \*\*cost this run:\*\* (.+)$",
    re.MULTILINE,
)
# What every run records of its agents and of its clean reviews.
_OF_EVERY_RUN: Final = ("Agent sessions of this drive", "A phase or reviewer changed nothing")

# What each session that ends with a tester out adds.
_REDONE: Final[_Entry] = (
    "Work was redone after a resume",
    "flow-efficiency",
    "still running when the last drive was killed: test (qa-tester)",
    "the uncommitted work is done again",
)
_BLOCKED: Final[_Entry] = (
    "UI test 2 was blocked",
    "tooling-gap",
    "No second account.",
    "one test without a verdict",
)
_UNCHECKED: Final[_Entry] = (
    "The dev server of the interactive tests could not be checked",
    "tooling-gap",
    "the process table could not be read",
    "the tests ran against a server not known to be the run's own",
)
_ROUNDS: Final[_Entry] = (
    "The interactive tests needed three or more QA rounds",
    "optimization",
    "3 failed rounds",
    "3 rounds of fixes and repeated tests",
)
_NOTED_BY_THE_SESSION: Final[_Entry] = (
    "The page had to be built twice",
    "tooling-gap",
    "the first build kept the old page",
    "one minute",
)
_BLOCKED_BY_THE_SESSION: Final[_Entry] = (
    "The login test could not run",
    "tooling-gap",
    "test 2 was blocked: there is no second account",
    "one test without a verdict",
)
_UNCHECKED_BY_THE_SESSION: Final[_Entry] = (
    "The server was used without a check",
    "tooling-gap",
    "the dev server's liveness was not verified",
    "none",
)

# Why the first and the third session's finding was closed without a fix.
_REFUSED: Final = "the write is refused"
_GENERATED: Final = "the page is generated"


def _closed_without_a_fix(sha: str, evidence: str) -> _Entry:
    return (
        f"QA finding 1 was closed without a fix ({sha})",
        "agent-contract",
        evidence,
        "one finding closed without a fix",
    )


_SESSIONS_LIST: Final = """\
## Context

Round 1 of the interactive tests on feat_x.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The page is blank _(layer: app)_

## Must Fix

### 1. The page is blank
→ [finding_t1_1.md](feat_x_qa_review/finding_t1_1.md)
"""


def _note(run: TaskPlanningRun, *entries: _Entry) -> None:
    text = run.read(_NOTES) if run.exists(_NOTES) else ""
    for heading, category, evidence, cost in entries:
        text += (
            f"## {heading}\n- **category:** {category}\n- **evidence:** {evidence}\n"
            f"- **cost this run:** {cost}\n\n"
        )
    run.write(_NOTES, text)


def _disposition(round_number: int, cause: str) -> dict[str, str]:
    """The finding's file, with the record of why its fix was not made."""
    folder = _FOLDER if round_number == 1 else f"{_FOLDER}_{round_number}"
    path = f"{folder}/finding_t1_1.md"
    finding = _tester(1, findings=[_BLANK], round_number=round_number).writes[path]
    return {path: f"{finding}\n## Disposition\n\n**Cause:** {cause}\n"}


def _prohibited(round_number: int, cause: str) -> AgentAnswer:
    return implements(_disposition(round_number, cause), outcome="prohibited", cause=cause)


def _commit_of_the_fix(run: TaskPlanningRun, cause: str) -> str:
    """The short id of the one commit that records `cause`."""
    record = f"record disposition of Finding 1 — {cause}"
    listed = git(run.copy, "log", "--format=%h %s", "--fixed-strings", f"--grep={record}")
    [line] = listed.splitlines()
    sha, _, subject = line.partition(" ")
    assert subject == "fix: QA finding 1 — The page is blank"
    return sha


def _round_on_the_graph(run: TaskPlanningRun) -> None:
    _typed(
        run,
        _tester(1, findings=[_BLANK]),
        _tester(2, blocked="No second account."),
        # The fourth agent out is round 2's first tester.
        cut=SessionCut(4, wrote=False),
        refused=[_prohibited(1, _REFUSED)],
    )


def _commit_by_the_session(run: TaskPlanningRun, message: str, files: Mapping[str, str]) -> None:
    for path, text in files.items():
        run.write(path, text)
    commit(run.copy, [run.copy / path for path in files], message)


def _round_from_the_instructions(run: TaskPlanningRun) -> None:
    found = {**_tester(1, findings=[_BLANK]).writes, _MERGED: _SESSIONS_LIST}
    _commit_by_the_session(run, _FOUND[0], found)
    ticked = _SESSIONS_LIST.replace("1. [ ] **Finding 1**", "1. [x] **Finding 1**")
    _commit_by_the_session(
        run,
        f"{_FIXED[0]}\n\nrecord disposition of Finding 1 — {_REFUSED}",
        {**_disposition(1, _REFUSED), _MERGED: ticked},
    )
    _note(run, _BLOCKED_BY_THE_SESSION, _UNCHECKED_BY_THE_SESSION)


@pytest.mark.parametrize(
    ("first_session", "testers", "cuts", "blocked", "unchecked"),
    [
        (_round_on_the_graph, 9, 2, _BLOCKED, _UNCHECKED),
        (
            _round_from_the_instructions,
            6,
            1,
            _BLOCKED_BY_THE_SESSION,
            _UNCHECKED_BY_THE_SESSION,
        ),
    ],
    ids=["on-the-graph", "from-its-instructions"],
)
def test_three_sessions_leave_each_observation_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    first_session: Callable[[TaskPlanningRun], None],
    testers: int,
    cuts: int,
    blocked: _Entry,
    unchecked: _Entry,
) -> None:
    fake_interactive_tests.refuse_process_table(tmp_path, monkeypatch)
    run = _planted(tmp_path / "run", monkeypatch, closes=True)
    with run.with_ui_tests(_TITLES[:2]):
        first_session(run)
        # Worded by the session, so that it is told from the entry the flow host would add.
        noted = _closed_without_a_fix(
            _commit_of_the_fix(run, _REFUSED), f"finding 1 of round 1 stays: {_REFUSED}"
        )
        _note(run, _NOTED_BY_THE_SESSION, noted)
        _typed(
            run,
            _tester(1, findings=[_BLANK], round_number=2),
            _tester(2, blocked="No second account.", round_number=2),
            # The fourth agent out is round 3's first tester.
            cut=SessionCut(4, wrote=False),
            fixes=[{_PAGE: "fix 2\n"}],
        )
        action = _typed(
            run,
            _tester(1, findings=[_BLANK], round_number=3),
            _tester(2, round_number=3),
            _tester(1, round_number=4),
            replies=["Once more.\n"],
            refused=[_prohibited(3, _GENERATED)],
        )

    assert (action.kind, action.next_entry) == ("done", None), action
    assert _sent(run)[0] == testers
    sha = _commit_of_the_fix(run, _GENERATED)
    added = _closed_without_a_fix(
        sha, f"{sha}: QA finding 1; the cause recorded on the commit: {_GENERATED}"
    )
    text = git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    entries: list[_Entry] = _ENTRY.findall(text)
    assert len(entries) == len(re.findall(r"^## ", text, re.MULTILINE)), text
    found = sorted(entry for entry in entries if entry[0] not in _OF_EVERY_RUN)
    once = [blocked, unchecked, _ROUNDS, _NOTED_BY_THE_SESSION, noted, added]
    assert found == sorted([*once, *[_REDONE] * cuts])
    assert not run.exists(_NOTES)
