"""The rule this file exists to enforce: a user-review round cut at any step of its UI-test plan
update goes on from there when it is started again, whichever way it ran before and runs next. No
committed update is made again, one whose tick no commit holds is not lost, and nothing an
interrupted writer left is in any commit. A headless drive ends once `RU` is ticked. A typed run
goes on by itself, finds no interactive test open and ends once `R4` is ticked, in a commit of its
own.

The points the update is cut at, each taken up by the command typed again and by a headless drive
when a session was cut, and by a session when a headless drive was:
- the writer, before it wrote and after, on a branch with a plan and on one with none. The one that
  is cut leaves a changed index and a new file that no second run makes: a session puts both back
  and keeps a copy of each;
- a process killed at the plan's commit, before the tick, between the tick and the commit, and right
  after the commit landed; at the commit of the lone tick and at that of a questions' edit, before
  and after; and between each of those commits and its push. The host makes the lone tick before it
  asks for the commit, so that one has no point before its tick.
A return handed back after a headless drive went on is refused with nothing changed, also where that
drive stands at the writer too.

The stops, each with its `go_on:` line, then continued both ways:
- STOP and the kill switch placed while the writer is out: its return is taken, nothing is
  committed, and the next run commits it with no second writer. PAUSE: the update is committed
  first, and the round stops before its interactive tests;
- three overloaded returns.
The questions left unanswered when the session ended, asked again with nothing driven, then answered
and continued both ways: the writer's own, its blocker, the redo limit, a refused commit and a held
push. A question a headless drive left, open or answered, is taken up by a session, and an answer
the watcher archived still reaches the writer.

Every case ends with the plan's files, the ledger marks and the commits of the uninterrupted update.
The commits a question, a cut or a change of route adds are literals here.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules, the graph and `unit-commit-lib.sh` →
`ucl_artifact`, never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered:
- A headless drive taken up by a headless one: `test_user_review_ui_test_plan_interruptions.py`.
- A change of the user's own found on the way, but for the one committed before an answer.
- The questions' whole text and the two routes compared: `test_terminal_ui_test_plan_agreement.py`.
- The entries of the observations.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER
from fix_plan_drive_run import LEDGER, PAIRS, PARKED_AT_GATES, Cut
from round_fixtures import commit, git
from round_planning_run import (
    RoundPlanningRun,
    asks_about_ui_tests,
    finds_no_ui,
    outcome_of,
    updates_ui_tests,
)
from task_planning_run import (
    OBSERVATIONS,
    UI_INDEX,
    UI_TEST,
    UI_WRITER,
    AgentAnswer,
    answers_in_a_terminal,
    blocks,
    marked,
    set_aside_copies,
)
from terminal_docs_run import (
    Action,
    SessionCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    overload,
)

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_PARKED: Final = (3, "stopped: park\n", "")
_RETURN_FILE: Final = "state/scratch/flow-walker-feat_x/ui_tests_writer.md"
_RECORD: Final = "state/.flow_walker_state/open_ui_test_update/feat_x.json"
_UI_TESTS: Final = "state/ui_test_plans/"
_TEST_2: Final = "state/ui_test_plans/feat_x/ui_test_2.md"
_TEST_3: Final = "state/ui_test_plans/feat_x/ui_test_3.md"

# With no test open a typed run ticks `R4` and starts no dev server.
_LIST: Final = "## Phase 2 Readiness — Ordered Fix List\n\n1. [x] **Test 1** — One\n"
_PLAN: Final[Mapping[str, str]] = {
    UI_INDEX: f"# UI tests\n\nOne test.\n\n{_LIST}",
    UI_TEST: "### One\n",
}
_NEW: Final = {UI_INDEX: f"# UI tests\n\nTwo tests.\n\n{_LIST}", _TEST_2: "### Two\n"}
_BOTH: Final = {**_PLAN, **_NEW}
_UPDATES: Final = updates_ui_tests(_NEW)
_ADDS_NOTHING: Final = updates_ui_tests()
# What a cut writer leaves that no second run of it writes.
_HALF_MADE: Final = "half-made"
_HALF: Final = {UI_INDEX: f"# UI tests\n\n{_HALF_MADE}\n", _TEST_3: f"### {_HALF_MADE}\n"}
_EDITED: Final = {UI_INDEX: "# UI tests\n\nBefore the question.\n"}
_ASKS: Final = asks_about_ui_tests("Which screen is meant?")
_ASKS_AFTER_AN_EDIT: Final = asks_about_ui_tests("Which screen is meant?", writes=_EDITED)
_REPLY: Final = "The settings screen.\n"

_PROMPT: Final = (
    "Augment the UI-test plan. Branch: feat_x. Additional input: user-review fix plan "
    "state/user_reviews/feat_x_fix_plan.md (+ its finding_<K>.md files under "
    "state/user_reviews/feat_x_fix_plan/). Index: state/ui_test_plans/feat_x_ui_test_plan.md. "
    "Per-test files: state/ui_test_plans/feat_x/."
)

# A commit's subject, body and files.
_Message: TypeAlias = tuple[str, str, tuple[str, ...]]
_UPDATE_SUBJECT: Final = "chore: Add UI-test plan for feat_x"
_UPDATED: Final[_Message] = (_UPDATE_SUBJECT, "", (LEDGER, _TEST_2, UI_INDEX))
# What a writer changed before its questions is committed with nothing ticked.
_EDIT: Final[_Message] = (_UPDATE_SUBJECT, "", (UI_INDEX,))
# An update that changed no plan file is the tick alone.
_TICKED: Final[_Message] = ("chore: Flow progress RU for feat_x", "", (LEDGER,))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final[_Message] = ("chore: Flow progress R0 for feat_x", "", (LEDGER,))
# A headless drive that takes over a session's ledger first skips the interactive tests in it.
_TESTS_SKIPPED: Final[_Message] = ("chore: Add flow-progress ledger for feat_x", "", (LEDGER,))
_TESTED: Final[_Message] = ("chore: Flow progress R4 for feat_x", "", (LEDGER,))
_MINE: Final[_Message] = ("test: My own index", "", (UI_INDEX,))


# --- the planted round ----------------------------------------------------------------------------


def _planted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    plan: Mapping[str, str] = _PLAN,
    *,
    typed: bool = True,
) -> RoundPlanningRun:
    """A round whose fixes are committed; `typed` says whose ledger it has."""
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True)
    run.restore_at_start()
    run.plant_fixed(typed=typed, ui_tests=plan)
    return run


def _landed(run: RoundPlanningRun) -> list[_Message]:
    """The commits after the planted ones."""
    found = [(each.subject, each.body, each.files) for each in outcome_of(run).commits]
    return [each for each in found if each[0] != "fixture"]


def _shas(run: RoundPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _files(run: RoundPlanningRun) -> dict[str, bytes]:
    """Every file of the run copy outside `.git`, and `HEAD`."""
    files = {
        path.relative_to(run.copy).as_posix(): path.read_bytes()
        for path in run.copy.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(run.copy).parts
    }
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


def _prompts(run: RoundPlanningRun, since: int = 0) -> list[str]:
    """The writer's. Any other agent but an answer's screen is a failure."""
    started = [each for each in run.started[since:] if each.agent != SCREEN_REVIEWER]
    assert {each.agent for each in started} <= {UI_WRITER}
    return [each.prompt for each in started]


# --- going on, and the end every case shares ------------------------------------------------------


def _typed_again(
    run: RoundPlanningRun,
    writer: Sequence[AgentAnswer],
    replies: Mapping[int, str],
    _consumed: str,
) -> None:
    updated = any(_ticks(each) for each in _landed(run))
    answers = answers_in_a_terminal({UI_WRITER: writer})
    # A headless round's ledger has the interactive tests skipped.
    with run.stops_before_gates():
        action = drive_session(run, "user_review", answers, replies=list(replies.values()))
    if updated and "R4" in marked(run.read(LEDGER), "-"):
        # As for a headless drive below, whose park is a question here.
        assert action.kind == "ask", action
        assert "\nRaised by: user_review_run_gates gates (" in run.question(1)
        return
    run.assert_ended_before_gates(action)


def _headless(
    run: RoundPlanningRun, writer: Sequence[AgentAnswer], replies: Mapping[int, str], consumed: str
) -> None:
    """`consumed` is the line the drive prints of the answers it used, or nothing."""
    updated = any(_ticks(each) for each in _landed(run))
    run.script({UI_WRITER: writer})
    for n, reply in replies.items():
        run.answer(n, reply)
    # Nothing stops a drive that finds the update landed before the gates, which refuse to run here.
    status, stopped, err = PARKED_AT_GATES if updated else (3, "stopped: stop\n", "")
    assert run.drive_headless() == (status, f"{stopped}{consumed}", err)


_GoOn: TypeAlias = Callable[[RoundPlanningRun, Sequence[AgentAnswer], Mapping[int, str], str], None]
_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)
_every_change_of_route: Final = pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [
        pytest.param(False, _typed_again, id="session-then-session"),
        pytest.param(False, _headless, id="session-then-headless"),
        pytest.param(True, _typed_again, id="headless-then-session"),
    ],
)


def _ticks(message: _Message) -> bool:
    subject, _, files = message
    return message == _TICKED or (subject == _UPDATE_SUBJECT and LEDGER in files)


def _assert_ended_whole(
    run: RoundPlanningRun,
    commits: Sequence[_Message],
    plan: Mapping[str, str],
    *,
    typed: bool = True,
    uncommitted: Sequence[str] = (),
) -> None:
    """`plan` is every plan file. With `typed` no headless drive had the round, whose interactive
    tests are then ticked and not skipped."""
    outcome = outcome_of(run)
    assert _landed(run) == list(commits)
    (ticking,) = [each for each in commits if _ticks(each)]
    ledgers = [each.ledger for each in outcome.commits]
    marks = ["RU" in marked(ledger, "x") for ledger in ledgers if ledger is not None]
    # Ticked once, by the commit that says so, and in every one after it.
    first = marks.index(True)
    assert all(marks[first:])
    held = [each for each in outcome.commits if each.ledger is not None][first]
    assert (held.subject, held.body, held.files) == ticking
    assert {path: text for path, text in outcome.files.items() if path.startswith(_UI_TESTS)} == (
        dict(plan)
    )
    tested = ("R4",) if typed else ()
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2", "R3", "RU", *tested)
    assert marked(outcome.ledger, "-") == (("R5d",) if typed else ("R4", "R5d"))
    assert outcome.uncommitted == tuple(uncommitted)
    assert git(run.copy, "log", "--all", "--format=%s", f"-S{_HALF_MADE}") == ""
    assert not run.exists(_RECORD)


def _goes_on(
    run: RoundPlanningRun,
    go_on: _GoOn,
    writer: Sequence[AgentAnswer],
    *,
    made: Sequence[_Message] = (),
    rest: Sequence[_Message] = (_UPDATED,),
    plan: Mapping[str, str] | None = None,
    replies: Mapping[int, str] | None = None,
    consumed: str = "",
    told: str | None = None,
    copies: Mapping[str, str] | None = None,
    planted_typed: bool = True,
    uncommitted: Sequence[str] = (),
) -> None:
    """Goes on to the tick of `RU`, and to that of `R4` where the round is a session's alone.
    `writer` is the answers of the writers still to go out, `made` the commits there are, `rest`
    those to come but for `_TESTS_SKIPPED` and `_TESTED`, and `told` what the first of those writers
    is told beside its task. `copies` is everything a session kept, before or now. `planted_typed`
    says whose ledger the round has."""
    assert _landed(run) == list(made)
    before, started = _shas(run), len(run.started)

    go_on(run, writer, replies or {}, consumed)

    prompts = _prompts(run, started)
    assert len(prompts) == len(writer)
    if told is None:
        assert prompts == [_PROMPT] * len(writer)
    else:
        assert prompts[0].startswith(f"{_PROMPT}\n\n=== BEGIN UNTRUSTED DATA {PAIRS}/")
        assert prompts[0].count(told) == 1
    assert _shas(run)[: len(before)] == before
    assert set_aside_copies(run) == dict(copies or {})
    taken_over = planted_typed and go_on is _headless
    typed = planted_typed and not taken_over
    skipped, tested = [_TESTS_SKIPPED] if taken_over else [], [_TESTED] if typed else []
    _assert_ended_whole(
        run,
        [*made, *skipped, *rest, *tested],
        _BOTH if plan is None else plan,
        typed=typed,
        uncommitted=uncommitted,
    )


@pytest.mark.parametrize("typed", [True, False], ids=["session", "headless"])
@pytest.mark.parametrize(
    ("answer", "ticking", "plan"),
    [(_UPDATES, _UPDATED, _BOTH), (_ADDS_NOTHING, _TICKED, _PLAN)],
    ids=["updated", "nothing-to-add"],
)
def test_an_uninterrupted_update_ends_whole(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    answer: AgentAnswer,
    ticking: _Message,
    plan: Mapping[str, str],
    typed: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch, typed=typed)
    go_on = _typed_again if typed else _headless
    _goes_on(run, go_on, [answer], rest=[ticking], plan=plan, planted_typed=typed)


# --- a cut at the writer --------------------------------------------------------------------------


def _cut_at_the_writer(run: RoundPlanningRun, *, wrote: bool, headless: bool) -> Action | None:
    """The action a session was cut at."""
    leaves = updates_ui_tests(_HALF)
    action = None
    if headless:
        run.script({UI_WRITER: [leaves]})
        run.drive_until_killed(Cut(UI_WRITER.partition(":")[2], 1, _HALF if wrote else {}))
    else:
        answers = answers_in_a_terminal({UI_WRITER: [leaves]})
        action = drive_session(run, "user_review", answers, cut=SessionCut(1, wrote))
        # The agent answered, and its return was never handed back.
        assert run.exists(_RETURN_FILE) == wrote
    assert _prompts(run) == [_PROMPT]
    assert run.exists(_RECORD)
    assert run.exists(_TEST_3) == wrote
    assert (_HALF_MADE in run.read(UI_INDEX) if run.exists(UI_INDEX) else False) == wrote
    return action


def _left_by(was_headless: bool) -> list[str]:
    """A killed drive never commits its observations, and a session leaves them alone."""
    return [f"?? {OBSERVATIONS}"] if was_headless else []


@_every_change_of_route
@pytest.mark.parametrize("wrote", [False, True], ids=["out", "wrote"])
@pytest.mark.parametrize("plan", [_PLAN, {}], ids=["a-plan", "no-plan"])
def test_an_update_cut_at_its_writer_starts_the_writer_again(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    plan: Mapping[str, str],
    wrote: bool,
    was_headless: bool,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch, plan, typed=not was_headless)
    _cut_at_the_writer(run, wrote=wrote, headless=was_headless)
    _goes_on(
        run,
        go_on,
        [_UPDATES],
        plan={**plan, **_NEW},
        # A headless drive puts the files back and keeps no copy.
        copies=_HALF if wrote and go_on is _typed_again else {},
        planted_typed=not was_headless,
        uncommitted=_left_by(was_headless),
    )


# --- a kill at a commit or a push -----------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At the commit `kind`, the first writer having given `answer`: `before` its tick, between the
    tick and the commit (`ticked`), once it `landed`, or at the `push` after it. `left` is the
    writers still to go out, `made` and `rest` the commits there are and those to come, and `copies`
    what a session then puts back."""

    kind: str
    when: str
    answer: AgentAnswer
    made: tuple[_Message, ...]
    rest: tuple[_Message, ...]
    plan: Mapping[str, str]
    left: tuple[AgentAnswer, ...] = ()
    copies: Mapping[str, str] | None = None

    @property
    def name(self) -> str:
        return f"{self.kind}-{self.when}"

    def happens(self, run: RoundPlanningRun, *, headless: bool) -> None:
        if self.when == "push":
            run.kill_at_push_after(self.kind)
        else:
            # The host has made the lone tick by the time it asks for the commit.
            ticked = self.when == "ticked" and self.kind != "ledger-flip-RU"
            run.kill_at_commit(self.kind, landed=self.when == "landed", ticked=ticked)
        script = {UI_WRITER: [self.answer]}
        if headless:
            run.script(script)
            run.drive_until_killed()
        else:
            drive_session_until_killed(run, "user_review", answers_in_a_terminal(script))
        assert _prompts(run) == [_PROMPT]
        ticks = self.kind != "ui-test-plan" and self.when != "before"
        assert ("RU" in marked(run.read(LEDGER), "x")) == ticks


_KILLS: Final = (
    *(
        _Kill("ui-test-plan-RU", when, _UPDATES, made, rest, _BOTH)
        for when, made, rest in (
            ("before", (), (_UPDATED,)),
            ("ticked", (), (_UPDATED,)),
            ("landed", (_UPDATED,), ()),
            ("push", (_UPDATED,), ()),
        )
    ),
    *(
        _Kill("ledger-flip-RU", when, _ADDS_NOTHING, made, rest, _PLAN)
        for when, made, rest in (
            ("ticked", (), (_TICKED,)),
            ("landed", (_TICKED,), ()),
            ("push", (_TICKED,), ()),
        )
    ),
    # The questions are lost with the call that was to ask them, so the writer starts again.
    *(
        _Kill(
            "ui-test-plan",
            when,
            _ASKS_AFTER_AN_EDIT,
            made,
            (_UPDATED,),
            _BOTH,
            left=(_UPDATES,),
            copies=copies,
        )
        for when, made, copies in (
            ("before", (), _EDITED),
            ("landed", (_EDIT,), None),
            ("push", (_EDIT,), None),
        )
    ),
)


@_every_change_of_route
@pytest.mark.parametrize("kill", _KILLS, ids=lambda kill: kill.name)
def test_a_kill_at_a_commit_or_its_push_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch, typed=not was_headless)
    kill.happens(run, headless=was_headless)
    _goes_on(
        run,
        go_on,
        kill.left,
        made=kill.made,
        rest=kill.rest,
        plan=kill.plan,
        copies=kill.copies if go_on is _typed_again else None,
        planted_typed=not was_headless,
        uncommitted=_left_by(was_headless),
    )


# --- a return handed back too late ----------------------------------------------------------------


def _assert_refused(run: RoundPlanningRun, action: Action | None) -> None:
    assert action is not None
    files = _files(run)
    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )
    assert _files(run) == files


def test_a_return_handed_back_after_a_headless_drive_updated_the_plan_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    # The writer answered, so nothing but the other route refuses the call.
    action = _cut_at_the_writer(run, wrote=True, headless=False)
    _goes_on(run, _headless, [_UPDATES])
    _assert_refused(run, action)


def test_a_return_handed_back_after_a_headless_drive_was_killed_at_the_writer_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    action = _cut_at_the_writer(run, wrote=True, headless=False)
    run.script({UI_WRITER: [updates_ui_tests(_HALF)]})
    run.drive_until_killed(Cut(UI_WRITER.partition(":")[2], 1, _HALF))
    _assert_refused(run, action)
    _goes_on(
        run,
        _typed_again,
        [_UPDATES],
        made=[_TESTS_SKIPPED],
        copies=_HALF,
        planted_typed=False,
        uncommitted=_left_by(True),
    )


# --- the stops ------------------------------------------------------------------------------------


def _stopped_by(run: RoundPlanningRun, name: str, reason: str, answer: AgentAnswer) -> None:
    """Stops the round by a file placed while the writer is out, then removes the file."""
    signal = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    answers = answers_in_a_terminal({UI_WRITER: [answer]})
    action = drive_session(run, "user_review", answers, while_out={1: signal.touch})
    assert (action.kind, action.reason) == ("stopped", reason), action
    assert action.go_on == f"Delete {signal}, then type {_TYPED} to go on."
    assert _prompts(run) == [_PROMPT]
    assert not run.exists(_RETURN_FILE)
    signal.unlink()


_ENDINGS: Final = pytest.mark.parametrize(
    ("answer", "ticking", "plan"),
    [
        (_UPDATES, _UPDATED, _BOTH),
        (_ADDS_NOTHING, _TICKED, _PLAN),
        (finds_no_ui("the branch renders no UI"), _TICKED, _PLAN),
    ],
    ids=["updated", "nothing-to-add", "no-ui"],
)


@_both_ways
@_ENDINGS
@pytest.mark.parametrize(("name", "reason"), [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch")])
def test_a_stop_placed_while_the_writer_is_out_leaves_the_commit_to_the_next_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    answer: AgentAnswer,
    ticking: _Message,
    plan: Mapping[str, str],
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, name, reason, answer)
    _goes_on(run, go_on, [], rest=[ticking], plan=plan)


@_both_ways
@_ENDINGS
def test_a_pause_placed_while_the_writer_is_out_waits_for_the_updates_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    answer: AgentAnswer,
    ticking: _Message,
    plan: Mapping[str, str],
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    pause = run.copy / "state/PAUSE"
    answers = answers_in_a_terminal({UI_WRITER: [answer]})
    action = drive_session(run, "user_review", answers, while_out={1: pause.touch})
    assert (action.kind, action.reason) == ("stopped", "pause"), action
    assert action.go_on == f"Delete {pause}, then type {_TYPED} to go on."
    assert _prompts(run) == [_PROMPT]
    pause.unlink()
    _goes_on(run, go_on, [], made=[ticking], rest=[], plan=plan)


@_both_ways
def test_three_overloaded_returns_stop_the_round_and_the_writer_goes_out_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    answers = answers_in_a_terminal({})
    answers[UI_WRITER] = [overload(_HALF)] * 3

    action = drive_session(run, "user_review", answers)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    assert _prompts(run) == [_PROMPT] * 3
    # The session put each one's files back as it took its return.
    _goes_on(run, go_on, [_UPDATES], copies=_HALF)


# --- the questions --------------------------------------------------------------------------------


def _pair(run: RoundPlanningRun, n: int) -> tuple[Path, Path]:
    return run.copy / PAIRS / f"question_{n}.md", run.copy / PAIRS / f"answer_{n}.md"


def _asked_and_asked_again(
    run: RoundPlanningRun,
    writer: Sequence[AgentAnswer],
    cause: str,
    *,
    n: int = 1,
    replies: Sequence[str] = (),
    before_reply: Mapping[int, Callable[[], None]] | None = None,
) -> None:
    """The session ends at question `n`, unanswered, and the command typed again asks it once more
    with nothing driven."""
    answers = answers_in_a_terminal({UI_WRITER: writer})
    action = drive_session(
        run, "user_review", answers, replies=replies, before_reply=before_reply or {}
    )
    assert (action.kind, action.questions) == ("ask", (_pair(run, n),)), action
    assert cause in run.question(n)
    _assert_asked_again(run, n)


def _assert_asked_again(run: RoundPlanningRun, n: int) -> None:
    files, started = _files(run), len(run.started)
    again = drive_session(run, "user_review", {})
    assert (again.kind, again.questions) == ("ask", (_pair(run, n),))
    assert len(run.started) == started
    # `run` clears the terminal record, an aid no answer depends on, and takes its lock.
    left = _files(run)
    record = "state/.flow_walker_state/terminal_runs/feat_x.json"
    for path in (record, f"{record}.lock"):
        files.pop(path, None)
        left.pop(path, None)
    assert left == files


_BLOCKED: Final = replace(blocks("docs/ui.md: permission denied"), writes=_HALF)
_of_every_question: Final = pytest.mark.parametrize(
    ("asked", "cause", "made", "kept"),
    [
        (_ASKS, "\n## Q1 — Which screen is meant?\n", (), {}),
        (_ASKS_AFTER_AN_EDIT, "\n## Q1 — Which screen is meant?\n", (_EDIT,), {}),
        (_BLOCKED, "\n- blocker: docs/ui.md: permission denied\n", (), _HALF),
    ],
    ids=["questions", "questions-after-an-edit", "blocker"],
)


@_both_ways
@_of_every_question
def test_a_writers_question_left_unanswered_is_asked_again_and_its_answer_reaches_the_writer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    asked: AgentAnswer,
    cause: str,
    made: tuple[_Message, ...],
    kept: Mapping[str, str],
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _asked_and_asked_again(run, [asked], cause)
    _goes_on(
        run,
        go_on,
        [_UPDATES],
        made=made,
        rest=[_SCREENED, _UPDATED],
        replies={1: _REPLY},
        consumed="consumed: 1\n",
        told=_REPLY,
        copies=kept,
    )


@_of_every_question
@pytest.mark.parametrize("answered", [False, True], ids=["open", "answered"])
def test_a_session_takes_up_the_question_a_headless_drive_left(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    answered: bool,
    asked: AgentAnswer,
    cause: str,
    made: tuple[_Message, ...],
    kept: Mapping[str, str],
) -> None:
    run = _planted(tmp_path, monkeypatch, typed=False)
    run.script({UI_WRITER: [asked]})
    assert run.drive_headless() == _PARKED
    assert cause in run.question(1)
    if answered:
        run.answer(1, _REPLY)
    else:
        _assert_asked_again(run, 1)
    _goes_on(
        run,
        _typed_again,
        [_UPDATES],
        made=made,
        rest=[_SCREENED, _UPDATED],
        replies={} if answered else {1: _REPLY},
        told=_REPLY,
        planted_typed=False,
    )


@_both_ways
def test_an_answer_the_watcher_archived_still_reaches_the_writer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch, typed=False)
    run.script({UI_WRITER: [_ASKS]})
    assert run.drive_headless() == _PARKED
    run.answer(1, _REPLY)
    # The drive that takes the answer is stopped before its writer finished.
    unusable = AgentAnswer({"outcome": "finished"}, {**_HALF, "state/STOP": ""})
    run.script({UI_WRITER: [unusable]})
    assert run.drive_headless() == (3, "stopped: stop\n", "")
    for name in ("question_1.md", "answer_1.md"):
        run.write(f"{PAIRS}/answered/{name}", run.read(f"{PAIRS}/{name}"))
        run.remove(f"{PAIRS}/{name}")

    _goes_on(run, go_on, [_UPDATES], made=[_SCREENED], told=_REPLY, planted_typed=False)


@_both_ways
def test_the_redo_limit_left_unanswered_is_asked_again_and_its_answer_starts_the_writer_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.refuse_commit_of("ui-test-plan-RU")
    drafts = [{UI_INDEX: f"# UI tests\n\nDraft {n}.\n"} for n in range(3)]

    def commits_it_by_hand() -> None:
        commit(run.copy, [run.copy / UI_INDEX], _MINE[0])

    _asked_and_asked_again(
        run,
        [updates_ui_tests(each) for each in drafts],
        "\nsummary: the plan files were not what the writer left 2 times\n",
        n=3,
        replies=["Committed by hand.\n"] * 2,
        before_reply={1: commits_it_by_hand, 2: commits_it_by_hand},
    )
    run.take_commits()
    _goes_on(
        run,
        go_on,
        [_UPDATES],
        made=[_MINE, _SCREENED, _MINE, _SCREENED],
        rest=[_SCREENED, _UPDATED],
        replies={3: "Try again.\n"},
        consumed="consumed: 3\n",
    )


@_both_ways
@pytest.mark.parametrize(
    ("kind", "answer", "left", "ticking", "plan", "kept"),
    [
        ("ui-test-plan-RU", _UPDATES, [], _UPDATED, _BOTH, {}),
        ("ledger-flip-RU", _ADDS_NOTHING, [], _TICKED, _PLAN, {}),
        # The questions are lost with the call that asked them.
        ("ui-test-plan", _ASKS_AFTER_AN_EDIT, [_UPDATES], _UPDATED, _BOTH, _EDITED),
    ],
    ids=["the-plan", "the-tick", "the-questions-edit"],
)
def test_a_refused_commit_left_unanswered_is_asked_again_and_made_once_answered(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
    answer: AgentAnswer,
    left: Sequence[AgentAnswer],
    ticking: _Message,
    plan: Mapping[str, str],
    kept: Mapping[str, str],
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.refuse_commit_of(kind)
    _asked_and_asked_again(run, [answer], "this commit is refused")
    run.take_commits()
    _goes_on(
        run,
        go_on,
        left,
        rest=[_SCREENED, ticking],
        plan=plan,
        replies={1: "Try again.\n"},
        consumed="consumed: 1\n",
        copies=kept if go_on is _typed_again else {},
    )


@_both_ways
def test_a_held_push_left_unanswered_is_asked_again_and_the_update_is_not_made_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.await_push_of_a_workflow()
    run.hold_push_after("ui-test-plan-RU")
    _asked_and_asked_again(run, [_UPDATES], ".github/workflows/ci.yml")
    run.take_pushes()
    _goes_on(
        run,
        go_on,
        [],
        made=[_UPDATED],
        rest=[_SCREENED],
        replies={1: "Pushed.\n"},
        consumed="consumed: 1\n",
    )
