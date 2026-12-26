"""The rule this file exists to enforce: a docs catalog run cut at any step goes on when it is
started again, whichever way it ran before and runs next, and ends as an uninterrupted one does: the
same documents, ticks and records, each document in one commit, and every commit made before the cut
still there.

The points a run is cut at, each taken up by the command typed again and by a headless drive when a
session was cut, and by a session when a headless drive was:
- an agent handed out, and an agent that wrote its files and whose return was never handed back:
  the screen's reviewer, the writer, the reviewer, the reviser and the second reviewer of a
  document, and the writer and the reviewer of the `INDEX`. A headless screen has only the first,
  since its reviewer writes no file;
- a process killed inside a call, before and right after each commit landed: a document's, the
  `INDEX`'s, the run summary's and the end-of-run fixes'.

The stops, each with its `go_on:` line, then continued both ways:
- STOP, PAUSE and the kill switch placed while an agent is out, whose answer is kept;
- three overloaded returns, whose step is made again;
- a question left unanswered when the session ended.
A return handed back after a headless drive went on is refused, and that drive's files stay.

Each case runs over the run `docs_catalog_drive_run.py` plants under `tmp_path`, the session being
`terminal_docs_run.py`'s stand-in. Every expected value is a literal written from the task plan's
rules, never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered:
- A kill inside a call anywhere but at a commit, and a kill of `returned` followed by the same
  `returned`: the next `run` clears the record either way.
- STOP, PAUSE and the kill switch placed during the screen, which every `run` makes again:
  `tests/test_terminal_run.py`.
- A fresh clone, and a headless run taken up by a headless one: the
  `test_docs_catalog_*_interruptions.py` suites.
- A user's own change found on the way: `tests/test_terminal_docs_users_changes.py`.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import (
    CHECKLIST,
    DOCS_REVIEWER,
    DOCS_WRITER,
    NEEDS_REVIEW,
    PARITY_GAPS,
    SCREEN_REVIEWER,
    SUMMARY,
    DocsCatalogRun,
    Reviewer,
    Session,
    outcome_of,
    review_file,
    reviews,
)
from docs_drive_run import writes
from fix_plan_drive_run import Cut
from observed_run import PlantedCheck
from round_fixtures import commit, git
from session_events import init_event, result_event
from terminal_docs_run import (
    Action,
    SessionCut,
    drive_in_terminal,
    drive_in_terminal_until_killed,
    hand_back,
    overload,
)

_DONE: Final = (0, "consumed:\nnext: done\n", "")
_CONSUMED_DONE: Final = (0, "consumed: 1\nnext: done\n", "")
_TYPED: Final = "/devscene:branch-start-docs-autonomous"

_SOURCE: Final = "src/app.py"
_UNFIXED: Final = 'STATE = "UNFIXED"\n'
_FIXED: Final = 'STATE = "FIXED"\n'
_CHECK: Final = f"if grep -nw UNFIXED {_SOURCE}; then exit 1; fi\n"
_FIX: Final = f'sed "s/UNFIXED/FIXED/" {_SOURCE} >fixed.tmp && mv fixed.tmp {_SOURCE}\n'

_SEARCH_PATH: Final = "docs/features/search.md"
_INDEX_PATH: Final = "docs/INDEX.md"
_REVISED: Final = "# Search\n\nFinds a note by its title.\n"
_INDEX_TEXT: Final = "# Acme Docs Index\n\n- [Search](features/search.md)\n"

# Every step of an uninterrupted run after its screen, in order, with its agent's answer.
_ANSWERS: Final[Mapping[str, dict[str, object]]] = {
    "write search": writes(_SEARCH_PATH, "# Search\n\nFinds a note.\n"),
    "review search 0": reviews("search", 0, outcome="FAIL", summary="one wrong claim"),
    "revise search": writes(_SEARCH_PATH, _REVISED),
    "review search 1": reviews("search", 1),
    "write index": writes(_INDEX_PATH, _INDEX_TEXT),
    "review index 0": reviews("index"),
}
_STEPS: Final = tuple(_ANSWERS)
_INDEX_STEPS: Final = _STEPS[4:]

_FIXTURE: Final = "fixture"
_COMMITS: Final = (
    ("docs: Search", (_SEARCH_PATH, CHECKLIST, review_file("search", 0), review_file("search", 1))),
    ("docs: Acme Docs Index", (_INDEX_PATH, CHECKLIST, review_file("index"))),
    ("chore: Add run summary for feat_x", (SUMMARY,)),
    ("chore: Apply end-of-run fixes for feat_x", (_SOURCE,)),
)


def _checklist(mark: str) -> str:
    return (
        f"- [{mark}] `search` · feature · docs/features/search.md\n"
        "      title: Search\n"
        "      entry: usecases: search\n"
        f"- [{mark}] `index` · concept · docs/INDEX.md\n"
        "      title: Docs Index\n"
        "      entry: every document above\n"
    )


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, fix: str = _FIX) -> DocsCatalogRun:
    return DocsCatalogRun(
        tmp_path.resolve(),
        monkeypatch,
        checklist=_checklist(" "),
        documents={_SOURCE: _UNFIXED},
        check=PlantedCheck("words", _CHECK, fix),
        summary_script=True,
    )


def _step(session: Session) -> str:
    """What the agent was started for: `screen`, or a key of `_ANSWERS`."""
    if session.agent == SCREEN_REVIEWER:
        return "screen"
    if session.agent == DOCS_REVIEWER:
        found = re.search(
            r"^findings_path: .*/reviews/(\w+)/review_(\d+)\.md$", session.prompt, re.M
        )
        assert found is not None, session.prompt
        return f"review {found[1]} {found[2]}"
    slug = re.search(r"^doc_slug: (\w+)$", session.prompt, re.M)
    assert slug is not None, session.prompt
    return f"{'revise' if 'findings_file: ' in session.prompt else 'write'} {slug[1]}"


def _of(steps: Sequence[str], agent: str) -> list[dict[str, object]]:
    """The answers of `agent` in `steps`."""
    return [_ANSWERS[each] for each in steps if each.startswith("review") == (agent != DOCS_WRITER)]


def _shas(run: DocsCatalogRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _files(run: DocsCatalogRun) -> dict[str, bytes]:
    """Every file of the run copy outside `.git`, and `HEAD`."""
    files = {
        path.relative_to(run.copy).as_posix(): path.read_bytes()
        for path in run.copy.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(run.copy).parts
    }
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


# --- going on, and the end every case shares ------------------------------------------------------


def _typed_again(run: DocsCatalogRun, left: Sequence[str]) -> None:
    action = drive_in_terminal(
        run, docs_writer=_of(left, DOCS_WRITER), docs_reviewer=_of(left, DOCS_REVIEWER)
    )
    assert action.kind == "done", action
    assert action.summary == run.copy / SUMMARY


def _headless(run: DocsCatalogRun, left: Sequence[str]) -> None:
    drive = run.drive(docs_writer=_of(left, DOCS_WRITER), docs_reviewer=_of(left, DOCS_REVIEWER))
    assert drive.answer == _DONE, run.check_lines()


_GoOn: TypeAlias = Callable[[DocsCatalogRun, Sequence[str]], None]
_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)


def _assert_ended_whole(run: DocsCatalogRun) -> None:
    # `outcome_of` fails on a commit that ticks a box without its document.
    outcome = outcome_of(run)
    assert [(each.subject, each.files) for each in outcome.commits[1:]] == list(_COMMITS)
    assert outcome.commits[0].subject == _FIXTURE
    assert outcome.checklist == run.committed(CHECKLIST) == _checklist("x")
    assert outcome.documents == {_SEARCH_PATH: _REVISED, _INDEX_PATH: _INDEX_TEXT}
    assert run.committed(_SEARCH_PATH) == _REVISED
    assert run.committed(_INDEX_PATH) == _INDEX_TEXT
    assert outcome.registers == {NEEDS_REVIEW: None, PARITY_GAPS: None}
    assert outcome.summary == (
        "# Run summary — feat_x\n\n## Docs catalog run\n\n**Outcome:** every document written\n"
    )
    assert outcome.progress is None
    assert run.committed(_SOURCE) == _FIXED
    assert git(run.copy, "status", "--porcelain", "--untracked-files=all") == ""
    assert run.questions() == []


def _goes_on(run: DocsCatalogRun, go_on: _GoOn, left: Sequence[str]) -> None:
    """Goes on to the end, `left` being the steps not finished by the cut."""
    before, started = _shas(run), len(run.started)
    go_on(run, left)
    assert [_step(each) for each in run.started[started:]] == ["screen", *left]
    assert _shas(run)[: len(before)] == before
    _assert_ended_whole(run)


@_both_ways
def test_an_uninterrupted_run_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    _goes_on(_run(tmp_path, monkeypatch), go_on, _STEPS)


# --- a cut at an agent ----------------------------------------------------------------------------

_at_every_agent: Final = pytest.mark.parametrize(
    "at", range(len(_STEPS) + 1), ids=["screen", *(each.replace(" ", "-") for each in _STEPS)]
)


def _done_before(at: int) -> tuple[str, ...]:
    """The steps finished when agent `at`, the screen's being 0, was handed out."""
    return _STEPS[: max(0, at - 1)]


def _assert_cut_at(run: DocsCatalogRun, at: int, *, wrote: bool) -> None:
    assert [_step(each) for each in run.started] == ["screen", *_STEPS[:at]]
    # The document is committed once its second review, the fourth step, was taken.
    assert len(_shas(run)) == (2 if at > 4 else 1)
    if at:
        written = _ANSWERS[_STEPS[at - 1]]["writes"]
        assert isinstance(written, dict)
        for relative, text in written.items():
            assert (run.exists(relative) and run.read(relative) == text) == wrote


@_both_ways
@pytest.mark.parametrize("wrote", [False, True], ids=["handed-out", "wrote"])
@_at_every_agent
def test_a_session_cut_at_an_agent_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: int, wrote: bool, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    action = drive_in_terminal(
        run,
        docs_writer=_of(_STEPS, DOCS_WRITER),
        docs_reviewer=_of(_STEPS, DOCS_REVIEWER),
        cut=SessionCut(at + 1, wrote),
    )
    assert action.kind == "dispatch"
    assert [each.return_file.exists() for each in action.agents] == [wrote]
    _assert_cut_at(run, at, wrote=wrote)

    _goes_on(run, go_on, _STEPS[len(_done_before(at)) :])


@pytest.mark.parametrize(
    ("at", "wrote"),
    [
        pytest.param(0, False, id="screen-handed-out"),
        *(
            pytest.param(n, wrote, id=f"{step.replace(' ', '-')}-{'wrote' if wrote else 'out'}")
            for n, step in enumerate(_STEPS, start=1)
            for wrote in (False, True)
        ),
    ],
)
def test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: int, wrote: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    if at == 0:
        run.killed_drive()
    else:
        step, before = _STEPS[at - 1], _done_before(at)
        agent = DOCS_REVIEWER if step.startswith("review") else DOCS_WRITER
        written = _ANSWERS[step]["writes"]
        assert isinstance(written, dict)
        run.drive_until_killed(
            Cut(agent, call=len(_of(before, agent)) + 1, leaving=written if wrote else {}),
            docs_writer=_of(before, DOCS_WRITER),
            docs_reviewer=_of(before, DOCS_REVIEWER),
        )
    _assert_cut_at(run, at, wrote=wrote)

    _goes_on(run, _typed_again, _STEPS[len(_done_before(at)) :])


# --- a kill inside a call -------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """`commits` is how many of `_COMMITS` landed before the one the kill is at; `left` is the steps
    after the kill."""

    arm: Callable[[DocsCatalogRun, bool], None]
    commits: int
    left: tuple[str, ...] = ()


def _at_document(call: int) -> Callable[[DocsCatalogRun, bool], None]:
    return lambda run, landed: run.kill_at_document_commit(call, landed=landed)


_KILLS: Final = {
    "document": _Kill(_at_document(1), 0, _INDEX_STEPS),
    "index": _Kill(_at_document(2), 1),
    "summary": _Kill(lambda run, landed: run.kill_at_summary_commit(1, landed=landed), 2),
    "end-of-run-fixes": _Kill(lambda run, landed: run.kill_at_fix_commit(landed=landed), 3),
}
_at_every_commit: Final = pytest.mark.parametrize("kill", _KILLS.values(), ids=_KILLS.keys())
_around_it: Final = pytest.mark.parametrize("landed", [False, True], ids=["before", "after"])


def _assert_killed(run: DocsCatalogRun, kill: _Kill, *, landed: bool) -> None:
    subjects = git(run.copy, "log", "--reverse", "--format=%s").splitlines()
    made = [subject for subject, _ in _COMMITS[: kill.commits + landed]]
    assert subjects == [_FIXTURE, *made]
    done = _STEPS[: len(_STEPS) - len(kill.left)]
    assert [_step(each) for each in run.started] == ["screen", *done]


@_both_ways
@_around_it
@_at_every_commit
def test_a_call_killed_at_a_commit_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, landed: bool, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    kill.arm(run, landed)
    drive_in_terminal_until_killed(
        run, docs_writer=_of(_STEPS, DOCS_WRITER), docs_reviewer=_of(_STEPS, DOCS_REVIEWER)
    )
    _assert_killed(run, kill, landed=landed)

    _goes_on(run, go_on, kill.left)


@_around_it
@_at_every_commit
def test_a_headless_drive_killed_at_a_commit_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, landed: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    kill.arm(run, landed)
    run.drive_until_killed(
        docs_writer=_of(_STEPS, DOCS_WRITER), docs_reviewer=_of(_STEPS, DOCS_REVIEWER)
    )
    _assert_killed(run, kill, landed=landed)

    _goes_on(run, _typed_again, kill.left)


# --- the stops ------------------------------------------------------------------------------------


@_both_ways
@pytest.mark.parametrize("at", [1, 2, 3], ids=["write", "review", "revise"])
@pytest.mark.parametrize(
    ("name", "reason"),
    [("STOP", "stop"), ("PAUSE", "pause"), ("AUTONOMOUS_STOP", "kill-switch")],
)
def test_a_signal_placed_while_an_agent_is_out_keeps_its_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, reason: str, at: int, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    signal = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    signal.parent.mkdir(exist_ok=True)

    action = drive_in_terminal(
        run,
        docs_writer=_of(_STEPS, DOCS_WRITER),
        docs_reviewer=_of(_STEPS, DOCS_REVIEWER),
        while_out={at + 1: signal.touch},
    )

    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {signal}, then type {_TYPED} to go on."
    assert [_step(each) for each in run.started] == ["screen", *_STEPS[:at]]
    signal.unlink()

    _goes_on(run, go_on, _STEPS[at:])


_SCREEN_OVERLOADED: Final = Reviewer(
    (
        {"stdout": init_event(("Read", "Grep", "Glob"))},
        {"stdout": result_event("API Error: 529 Overloaded", is_error=True)},
    )
)


@_both_ways
@pytest.mark.parametrize("at", [0, 1, 2, 3], ids=["screen", "write", "review", "revise"])
def test_three_overloaded_returns_stop_the_run_and_the_step_is_made_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: int, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    before = _done_before(at)
    overloads = [overload({_SEARCH_PATH: "# Search\n\nHalf a"} if at in (1, 3) else {})] * 3
    writer, reviewer = _of(before, DOCS_WRITER), _of(before, DOCS_REVIEWER)

    if at == 0:
        action = drive_in_terminal(run, _SCREEN_OVERLOADED)
    elif at == 2:
        action = drive_in_terminal(run, docs_writer=writer, docs_reviewer=[*reviewer, *overloads])
    else:
        action = drive_in_terminal(run, docs_writer=[*writer, *overloads], docs_reviewer=reviewer)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    steps = ["screen", *_STEPS[:at]]
    assert [_step(each) for each in run.started] == [*steps, steps[-1], steps[-1]]

    _goes_on(run, go_on, _STEPS[len(before) :])


# --- a question -----------------------------------------------------------------------------------

_QUESTION: Final = "state/clarifications/feat_x/question_1.md"
_ANSWER: Final = "state/clarifications/feat_x/answer_1.md"


def _left_with_a_question(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> DocsCatalogRun:
    """A run whose session ended at question 1, about a check its fix does not help."""
    run = _run(tmp_path, monkeypatch, fix="exit 0\n")
    action = drive_in_terminal(
        run, docs_writer=_of(_STEPS, DOCS_WRITER), docs_reviewer=_of(_STEPS, DOCS_REVIEWER)
    )
    _assert_asks(run, action)
    assert run.read(_QUESTION).startswith("# End-of-run check words still fails\n")
    return run


def _assert_asks(run: DocsCatalogRun, action: Action) -> None:
    assert action.kind == "ask"
    assert action.questions == ((run.copy / _QUESTION, run.copy / _ANSWER),)


def _correct(run: DocsCatalogRun) -> None:
    run.write(_SOURCE, _FIXED)
    commit(run.copy, [run.copy / _SOURCE], "correct the source file")


def _assert_corrected(run: DocsCatalogRun, started: int) -> None:
    assert [_step(each) for each in run.started[started:]] == ["screen"]
    outcome = outcome_of(run)
    subjects = [subject for subject, _ in _COMMITS[:3]]
    assert [each.subject for each in outcome.commits] == [
        _FIXTURE,
        *subjects,
        "correct the source file",
    ]
    assert outcome.checklist == _checklist("x")
    assert git(run.copy, "status", "--porcelain", "--untracked-files=all") == ""


def test_a_question_left_unanswered_is_asked_again_and_then_gone_on_from(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _left_with_a_question(tmp_path, monkeypatch)
    started, files = len(run.started), _files(run)

    _assert_asks(run, drive_in_terminal(run))
    assert len(run.started) == started
    # `run` clears the terminal record, an aid no answer depends on.
    files.pop("state/.flow_walker_state/terminal_runs/feat_x.json", None)
    assert _files(run) == files

    _correct(run)
    action = drive_in_terminal(run, replies=["Corrected.\n"])

    assert action.kind == "done"
    _assert_corrected(run, started)
    assert run.questions() == ["question_1.md"]
    answered = run.copy / "state/clarifications/feat_x/answered"
    assert sorted(path.name for path in answered.iterdir()) == ["answer_1.md", "question_1.md"]


def test_a_question_a_session_left_is_answered_for_a_headless_drive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _left_with_a_question(tmp_path, monkeypatch)
    started = len(run.started)
    _correct(run)
    run.answer(1, "Corrected.\n")

    assert run.drive().answer == _CONSUMED_DONE

    _assert_corrected(run, started)


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "killed-at-the-revision"])
def test_a_return_handed_back_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, finished: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    out = drive_in_terminal(
        run, docs_writer=_of(_STEPS, DOCS_WRITER), cut=SessionCut(2, wrote=True)
    )
    if finished:
        _headless(run, _STEPS)
    else:
        run.drive_until_killed(
            Cut(DOCS_WRITER, call=2, leaving={_SEARCH_PATH: "# Search\n\nHalf a"}),
            docs_writer=_of(_STEPS[:2], DOCS_WRITER),
            docs_reviewer=_of(_STEPS[:2], DOCS_REVIEWER),
        )
    files = _files(run)

    assert hand_back(run, out) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )

    assert _files(run) == files
    if finished:
        _assert_ended_whole(run)
    else:
        assert run.read(_SEARCH_PATH) == "# Search\n\nHalf a"
        _goes_on(run, _typed_again, _STEPS[2:])
