"""The rule this file exists to enforce: the fixes of a user-review round cut at any step go on when
the round is started again, whichever way it ran before and runs next. No committed fix is done
again, an interrupted one is done again as a whole with its failed reviews still counted, and
nothing an interrupted agent left is in any commit. Every run ends once `R3` is ticked.

The committed plan has two fixes, each implemented, then reviewed. The points the round is cut at,
each taken up by the command typed again and by a headless drive when a session was cut, and by a
session when a headless drive was:
- each implementer and each reviewer, before it wrote and after. The one that is cut leaves a new
  file and a change of a committed one that no second run makes: a session puts both back and keeps
  a copy. A review file stays, and is in its fix's commit;
- a process killed at each fix's commit, before the tick, between the tick and the commit, and right
  after the commit landed; at the push after it; and at the commit of `R3`. The host ticks `R3`
  before it asks for the commit, so `R3` has no first point.
A return handed back after a headless drive went on is refused with nothing changed, also where that
drive stands at the same node.

The stops, each with its `go_on:` line, then continued both ways:
- STOP and the kill switch placed while an implementer or a reviewer is out: its return is taken,
  nothing is committed, and the fix is done again. PAUSE: the fix is committed first;
- three overloaded returns.
The questions left unanswered when the session ended, asked again with nothing driven, then answered
and continued both ways: a blocker of either agent, the review limit, a workflow park point, a
refused commit and a held push. The park point and the push are asked about once more when they are
answered with nothing changed. A question a headless drive left, open or answered, is taken up by a
session, and an answer the watcher archived reaches its own fix alone.

Every case ends with the fixes' files, ticks, ledger marks and commit subjects of the uninterrupted
round. The commits a question adds, and the review files an interrupted fix adds to its commit, are
literals here.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules, the graph and the commit-message
policy, never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered:
- A headless drive taken up by a headless one: `test_user_review_fixes_interruptions.py`.
- A change of the user's own found on the way.
- The start and the planning: `test_terminal_round_interruptions.py`.
- The prompts' whole text: `test_terminal_fixes_agreement.py`.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, Session
from fix_item_drive_run import Fix
from fix_plan_drive_run import LEDGER, PAIRS, PARKED_AT_GATES, REVIEW, Cut
from round_fixtures import commit, git
from round_planning_run import (
    INDEX,
    LAYER_REVIEWER,
    RoundPlanningRun,
    gate_file,
    outcome_of,
    reviews_fix,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    IMPLEMENTER,
    OBSERVATIONS,
    AgentAnswer,
    Script,
    answers_in_a_terminal,
    blocks,
    implements,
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
_WORKFLOW: Final = ".github/workflows/ci.yml"
_RETURN_FILES: Final = "state/scratch/flow-walker-feat_x/{node}.md"
_REVIEW_FILE: Final = (
    "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_{k}/review_{n}.md"
)
_DETAIL: Final = "state/user_reviews/feat_x_fix_plan/finding_{k}.md"

_FIXES: Final = (Fix(1, "Centre the button"), Fix(2, "Share the label"))
_WORK: Final[Mapping[int, Mapping[str, str]]] = {
    1: {"src/a.py": "a = 2\n"},
    2: {"src/label.py": "label\n"},
}
# What an agent leaves that no second run of it writes: a new file, and a change of a committed one.
_LEFT: Final = {"src/left.py": "left behind\n", "src/a.py": "half done\n"}

# An agent, the finding it is started for, and a reviewer's review number, `0` for an implementer.
_Step: TypeAlias = tuple[str, int, int]
_NODES: Final = {IMPLEMENTER: "implement", LAYER_REVIEWER: "review"}


def _from_fix(k: int, reviews: int = 0) -> tuple[_Step, ...]:
    """The agents from fix `k` on, which has `reviews` review files already."""
    left = [] if k > 2 else [(IMPLEMENTER, k, 0), (LAYER_REVIEWER, k, reviews)]
    return (*left, *(_from_fix(2) if k == 1 else ()))


# The agents an uninterrupted round hands out, in order.
_STEPS: Final = _from_fix(1)

# A commit's subject, body and files.
_Message: TypeAlias = tuple[str, str, tuple[str, ...]]
_SUBJECTS: Final = {
    1: "fix: User review finding 1 — Centre the button.",
    2: "fix: User review finding 2 — Share the label.",
}
_CLOSED: Final[_Message] = ("chore: Flow progress R3 for feat_x", "", (LEDGER,))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final[_Message] = ("chore: Flow progress R0 for feat_x", "", (LEDGER,))


def _fixed(k: int, reviews: int = 1) -> _Message:
    files = [*_WORK[k], *(_REVIEW_FILE.format(k=k, n=n) for n in range(reviews)), INDEX]
    return _SUBJECTS[k], "", tuple(files)


def _commits(reviews: tuple[int, int] = (1, 1)) -> tuple[_Message, ...]:
    """The uninterrupted round's, but for how many review files each fix's commit holds."""
    return _fixed(1, reviews[0]), _fixed(2, reviews[1]), _CLOSED


def _reviews_of(k: int, count: int) -> tuple[int, int]:
    """`count` review files for fix `k`, and one for the other."""
    return (count, 1) if k == 1 else (1, count)


def _planted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> RoundPlanningRun:
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    run.restore_at_start()
    run.plant_planned(*_FIXES)
    return run


def _answer(step: _Step) -> AgentAnswer:
    agent, k, n = step
    return implements(_WORK[k]) if agent == IMPLEMENTER else reviews_fix(k, n)


def _script(steps: Sequence[_Step]) -> dict[str, list[AgentAnswer]]:
    script: dict[str, list[AgentAnswer]] = {IMPLEMENTER: [], LAYER_REVIEWER: []}
    for step in steps:
        script[step[0]].append(_answer(step))
    return script


def _steps(sessions: Sequence[Session]) -> list[_Step]:
    """The fixes' agents among `sessions`. Any other but an answer's screen is a failure."""
    found: list[_Step] = []
    for each in sessions:
        if each.agent == SCREEN_REVIEWER:
            continue
        if each.agent == IMPLEMENTER:
            fix = re.match(r"(?:Implement|Fix) (\d+)\. ", each.prompt)
            assert fix is not None, each.prompt
            found.append((IMPLEMENTER, int(fix[1]), 0))
            continue
        assert each.agent == LAYER_REVIEWER, each.agent
        fix = re.search(r"^task_heading: (\d+)\. ", each.prompt, re.M)
        number = re.search(r"^iteration: (\d+)$", each.prompt, re.M)
        assert fix is not None and number is not None, each.prompt
        found.append((LAYER_REVIEWER, int(fix[1]), int(number[1])))
    return found


def _landed(run: RoundPlanningRun) -> list[_Message]:
    """The commits after the planted two."""
    found = [(each.subject, each.body, each.files) for each in outcome_of(run).commits]
    assert [subject for subject, _, _ in found[:2]] == ["fixture"] * 2
    return found[2:]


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


# --- going on, and the end every case shares ------------------------------------------------------


def _typed_again(
    run: RoundPlanningRun, script: Script, replies: Mapping[int, str], _consumed: str
) -> None:
    closed = _CLOSED in _landed(run)
    answers = answers_in_a_terminal(script)
    with run.stops_before_gates():
        action = drive_session(run, "user_review", answers, replies=list(replies.values()))
    if closed:
        # As for a headless drive below, whose park is a question here.
        assert action.kind == "ask", action
        assert "\nRaised by: user_review_run_gates gates (" in run.question(1)
        return
    run.assert_ended_before_gates(action)


def _headless(
    run: RoundPlanningRun, script: Script, replies: Mapping[int, str], consumed: str
) -> None:
    """`consumed` is the line the drive prints of the answers it used, or nothing."""
    closed = _CLOSED in _landed(run)
    run.script(script)
    for n, reply in replies.items():
        run.answer(n, reply)
    answered = run.drive_headless()
    # Nothing stops a drive that finds the fixes closed before the gates, which refuse to run here.
    assert answered == (PARKED_AT_GATES if closed else (3, f"stopped: stop\n{consumed}", ""))


_GoOn: TypeAlias = Callable[[RoundPlanningRun, Script, Mapping[int, str], str], None]
_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)


def _assert_ended_whole(
    run: RoundPlanningRun,
    commits: Sequence[_Message],
    *,
    reviews: tuple[int, int] = (1, 1),
    work: Mapping[str, str] | None = None,
    uncommitted: Sequence[str] = (),
) -> None:
    """`work` is every committed file outside the state directory, the configuration left out."""
    found = _landed(run)
    assert found == list(commits)
    subjects = [subject for subject, _, _ in found]
    for once in (*_SUBJECTS.values(), _CLOSED[0]):
        assert subjects.count(once) == 1
    outcome = outcome_of(run)
    assert [line for line in outcome.files[INDEX].splitlines() if "**Finding " in line] == [
        "1. [x] **Finding 1** — Centre the button. _(layer: app)_",
        "2. [x] **Finding 2** — Share the label. _(layer: app)_",
    ]
    assert set(outcome.files) == {
        REVIEW,
        INDEX,
        gate_file(ARCHITECTURE_REVIEWER),
        *(_DETAIL.format(k=k) for k in (1, 2)),
        *(
            _REVIEW_FILE.format(k=k, n=n)
            for k, count in zip((1, 2), reviews, strict=True)
            for n in range(count)
        ),
    }
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2", "R3")
    assert marked(outcome.ledger, "-") == ("RU", "R4", "R5d")
    listed = git(run.copy, "ls-files", "--", ".", ":!state", ":!.gitignore", ":!*.json")
    held = {path: run.read(path) for path in listed.splitlines()}
    assert held == (work or {**_WORK[1], **_WORK[2]})
    assert outcome.uncommitted == tuple(uncommitted)


def _goes_on(
    run: RoundPlanningRun,
    go_on: _GoOn,
    left: Sequence[_Step],
    *,
    made: int,
    reviews: tuple[int, int] = (1, 1),
    was_headless: bool = False,
    copies: Mapping[str, str] | None = None,
) -> None:
    """Goes on to the tick of `R3`. `left` is the agents still to go out, `made` how many of the
    round's commits there are, and `copies` what a session keeps of the interrupted fix."""
    commits = _commits(reviews)
    assert _landed(run) == list(commits[:made])
    before, started = _shas(run), len(run.started)

    go_on(run, _script(left), {}, "")

    assert _steps(run.started[started:]) == list(left)
    assert _shas(run)[: len(before)] == before
    # A headless drive's restore keeps no copy.
    assert set_aside_copies(run) == ({} if go_on is _headless else dict(copies or {}))
    # A killed drive never commits its observations, and a session leaves them alone.
    uncommitted = [f"?? {OBSERVATIONS}"] if was_headless else []
    _assert_ended_whole(run, commits, reviews=reviews, uncommitted=uncommitted)


def test_an_uninterrupted_session_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _goes_on(run, _typed_again, _STEPS, made=0)


# --- a cut at an agent ----------------------------------------------------------------------------


@dataclass(frozen=True)
class _At:
    """Agent `index` of `_STEPS`, before it wrote or after."""

    index: int
    wrote: bool

    @property
    def agent(self) -> str:
        return _STEPS[self.index][0]

    @property
    def fix(self) -> int:
        return _STEPS[self.index][1]

    @property
    def name(self) -> str:
        return f"fix-{self.fix}-{_NODES[self.agent]}-{'wrote' if self.wrote else 'out'}"

    @property
    def leaves(self) -> AgentAnswer:
        """What the agent that is cut answers. A reviewer writes its review file too."""
        answer = _answer(_STEPS[self.index])
        kept = answer.writes if self.agent == LAYER_REVIEWER else {}
        return AgentAnswer(answer.document, {**kept, **_LEFT})

    @property
    def reviews(self) -> int:
        """The review files the fix has when the round is cut."""
        return int(self.agent == LAYER_REVIEWER and self.wrote)

    @property
    def left(self) -> tuple[_Step, ...]:
        return _from_fix(self.fix, self.reviews)

    @property
    def copies(self) -> dict[str, str]:
        """What the implementer of a fix under review wrote, and what this agent left."""
        reviewed = self.agent == LAYER_REVIEWER
        return {**(_WORK[self.fix] if reviewed else {}), **(_LEFT if self.wrote else {})}

    def cuts_a_session(self, run: RoundPlanningRun) -> Action:
        script = _script(_STEPS[: self.index])
        script[self.agent].append(self.leaves)
        answers = answers_in_a_terminal(script)
        cut = SessionCut(self.index + 1, self.wrote)
        action = drive_session(run, "user_review", answers, cut=cut)
        assert run.exists(_RETURN_FILES.format(node=_NODES[self.agent])) == self.wrote
        self._assert_left(run)
        return action

    def kills_a_headless_drive(self, run: RoundPlanningRun) -> None:
        """A drive whose first agent is the first fix's implementer."""
        run.script(_script(_STEPS))
        leaving = self.leaves.writes if self.wrote else {}
        run.drive_until_killed(Cut(self.agent.partition(":")[2], self.fix, leaving))
        self._assert_left(run)

    def _assert_left(self, run: RoundPlanningRun) -> None:
        assert _steps(run.started)[-1] == _STEPS[self.index]
        assert run.exists("src/left.py") == self.wrote
        assert run.exists(_REVIEW_FILE.format(k=self.fix, n=0)) == bool(self.reviews)

    def goes_on(self, run: RoundPlanningRun, go_on: _GoOn, *, was_headless: bool = False) -> None:
        _goes_on(
            run,
            go_on,
            self.left,
            made=self.fix - 1,
            reviews=_reviews_of(self.fix, self.reviews + 1),
            was_headless=was_headless,
            copies=self.copies,
        )


_AGENTS: Final = tuple(_At(index, wrote) for index in range(len(_STEPS)) for wrote in (False, True))
_at_every_agent: Final = pytest.mark.parametrize("at", _AGENTS, ids=lambda at: at.name)


@_both_ways
@_at_every_agent
def test_a_session_cut_at_an_agent_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.cuts_a_session(run)
    at.goes_on(run, go_on)


@_at_every_agent
def test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.kills_a_headless_drive(run)
    at.goes_on(run, _typed_again, was_headless=True)


# --- a failed review made before the cut ----------------------------------------------------------


def _cut_after_a_failed_review(run: RoundPlanningRun, k: int, *, headless: bool) -> None:
    """The round is cut at the implementer that was to resolve fix `k`'s first review."""
    script = _script(_STEPS[: 2 * k])
    script[LAYER_REVIEWER][-1] = reviews_fix(k, passed=False)
    script[IMPLEMENTER].append(implements(_LEFT))
    if headless:
        run.script(script)
        run.drive_until_killed(Cut(IMPLEMENTER.partition(":")[2], k + 1, _LEFT))
    else:
        cut = SessionCut(2 * k + 1, wrote=True)
        drive_session(run, "user_review", answers_in_a_terminal(script), cut=cut)
    assert _steps(run.started) == [*_STEPS[: 2 * k], (IMPLEMENTER, k, 0)]
    assert run.started[-1].prompt.startswith("Fix ")


_every_change_of_route: Final = pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [
        pytest.param(False, _typed_again, id="session-then-session"),
        pytest.param(False, _headless, id="session-then-headless"),
        pytest.param(True, _typed_again, id="headless-then-session"),
    ],
)


@_every_change_of_route
@pytest.mark.parametrize("k", [1, 2])
def test_a_failed_review_made_before_the_cut_is_told_and_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, k: int, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _cut_after_a_failed_review(run, k, headless=was_headless)
    started = len(run.started)

    _goes_on(
        run,
        go_on,
        _from_fix(k, 1),
        made=k - 1,
        reviews=_reviews_of(k, 2),
        was_headless=was_headless,
        copies={**_WORK[k], **_LEFT},
    )
    failed = _REVIEW_FILE.format(k=k, n=0)
    assert run.read(failed).startswith("verdict: FAIL\n")
    told = (
        "\nAn earlier review of this layer failed, and all of this layer's edits have since been "
        f"undone: {failed}."
    )
    assert told in run.started[started].prompt


@_every_change_of_route
def test_a_failed_review_made_before_the_cut_counts_towards_the_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _cut_after_a_failed_review(run, 1, headless=was_headless)
    started = len(run.started)
    script = {
        IMPLEMENTER: [implements(_WORK[1])] * 4,
        LAYER_REVIEWER: [reviews_fix(1, n, passed=False) for n in range(1, 5)],
    }

    if go_on is _headless:
        run.script(script)
        assert run.drive_headless() == _PARKED
    else:
        action = drive_session(run, "user_review", answers_in_a_terminal(script))
        assert action.kind == "ask"

    assert _steps(run.started[started:]) == [
        step for n in range(1, 5) for step in ((IMPLEMENTER, 1, 0), (LAYER_REVIEWER, 1, n))
    ]
    assert f"\nReview limit: app — {_REVIEW_FILE.format(k=1, n=4)}\n" in run.question(1)
    assert _landed(run) == []


# --- a kill at a commit or a push -----------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At the commit of fix `k`: `before` its tick, between the tick and the commit (`ticked`), once
    it `landed`, or at the `push` after it."""

    k: int
    when: str

    @property
    def name(self) -> str:
        return f"fix-{self.k}-{self.when}"

    @property
    def landed(self) -> bool:
        return self.when in ("landed", "push")

    def plant(self, run: RoundPlanningRun) -> None:
        if self.when == "push":
            run.kill_at_push_after(self.k)
        else:
            run.kill_at_commit(self.k, landed=self.landed, ticked=self.when == "ticked")

    def assert_killed(self, run: RoundPlanningRun) -> None:
        assert _steps(run.started) == list(_STEPS[: 2 * self.k])
        assert (f"[x] **Finding {self.k}**" in run.read(INDEX)) == (self.when != "before")

    def goes_on(self, run: RoundPlanningRun, go_on: _GoOn, *, was_headless: bool = False) -> None:
        if self.landed:
            left = _from_fix(self.k + 1)
            _goes_on(run, go_on, left, made=self.k, was_headless=was_headless)
            return
        # The passed review of the undone attempt stays beside the new one.
        _goes_on(
            run,
            go_on,
            _from_fix(self.k, 1),
            made=self.k - 1,
            reviews=_reviews_of(self.k, 2),
            was_headless=was_headless,
            copies=_WORK[self.k],
        )


_KILLS: Final = tuple(
    _Kill(k, when) for k in (1, 2) for when in ("before", "ticked", "landed", "push")
)
_at_every_commit: Final = pytest.mark.parametrize("kill", _KILLS, ids=lambda kill: kill.name)


@_both_ways
@_at_every_commit
def test_a_call_killed_at_a_fixs_commit_or_push_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    kill.plant(run)
    drive_session_until_killed(run, "user_review", answers_in_a_terminal(_script(_STEPS)))
    kill.assert_killed(run)
    kill.goes_on(run, go_on)


@_at_every_commit
def test_a_headless_drive_killed_at_a_fixs_commit_or_push_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill
) -> None:
    run = _planted(tmp_path, monkeypatch)
    kill.plant(run)
    run.script(_script(_STEPS))
    run.drive_until_killed()
    kill.assert_killed(run)
    kill.goes_on(run, _typed_again, was_headless=True)


@_every_change_of_route
@pytest.mark.parametrize("landed", [False, True], ids=["ticked", "landed"])
def test_a_kill_at_the_commit_of_r3_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_commit("ledger-flip-R3", landed=landed)
    if was_headless:
        run.script(_script(_STEPS))
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "user_review", answers_in_a_terminal(_script(_STEPS)))
    assert "R3" in marked(run.read(LEDGER), "x")
    _goes_on(run, go_on, (), made=2 + landed, was_headless=was_headless)


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize("out", range(len(_STEPS)), ids=lambda out: _At(out, True).name)
def test_a_return_handed_back_after_a_headless_drive_finished_the_fixes_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, out: int
) -> None:
    run = _planted(tmp_path, monkeypatch)
    # The agent answered, so nothing but the other route refuses the call.
    at = _At(out, wrote=True)
    action = at.cuts_a_session(run)
    at.goes_on(run, _headless)
    _assert_refused(run, action)


@pytest.mark.parametrize("other", range(len(_STEPS)), ids=lambda other: _At(other, True).name)
def test_a_return_handed_back_after_a_headless_drive_was_killed_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, other: int
) -> None:
    """`other` is the agent that drive was killed at, the first the one the session was cut at."""
    run = _planted(tmp_path, monkeypatch)
    action = _At(0, wrote=True).cuts_a_session(run)
    at = _At(other, wrote=True)
    at.kills_a_headless_drive(run)
    _assert_refused(run, action)
    at.goes_on(run, _typed_again, was_headless=True)


def _assert_refused(run: RoundPlanningRun, action: Action) -> None:
    files = _files(run)
    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )
    assert _files(run) == files


# --- the stops ------------------------------------------------------------------------------------

_while_out: Final = pytest.mark.parametrize(
    "index", range(len(_STEPS)), ids=lambda index: _At(index, False).name
)


def _stopped_by(run: RoundPlanningRun, name: str, reason: str, index: int) -> None:
    """Stops the round by a file placed while agent `index` is out, then removes the file."""
    signal = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    answers = answers_in_a_terminal(_script(_STEPS))
    action = drive_session(run, "user_review", answers, while_out={index + 1: signal.touch})
    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {signal}, then type {_TYPED} to go on."
    assert not run.exists(_RETURN_FILES.format(node=_NODES[_STEPS[index][0]]))
    signal.unlink()


@_both_ways
@_while_out
@pytest.mark.parametrize(("name", "reason"), [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch")])
def test_a_stop_placed_while_an_agent_is_out_commits_nothing_of_its_fix(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    index: int,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, name, reason, index)
    assert _steps(run.started) == list(_STEPS[: index + 1])

    agent, k, _ = _STEPS[index]
    reviews = int(agent == LAYER_REVIEWER)
    _goes_on(
        run,
        go_on,
        _from_fix(k, reviews),
        made=k - 1,
        reviews=_reviews_of(k, reviews + 1),
        copies=_WORK[k],
    )


@_both_ways
@_while_out
def test_a_pause_placed_while_an_agent_is_out_waits_for_its_fixs_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, index: int, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, "PAUSE", "pause", index)
    k = _STEPS[index][1]
    assert _steps(run.started) == list(_STEPS[: 2 * k])
    _goes_on(run, go_on, _from_fix(k + 1), made=k)


@_both_ways
@_while_out
def test_three_overloaded_returns_stop_the_round_and_the_fix_is_done_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, index: int, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    agent, k, _ = _STEPS[index]
    answers = answers_in_a_terminal(_script(_STEPS[:index]))
    answers[agent] += [overload(_LEFT)] * 3

    action = drive_session(run, "user_review", answers)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    assert _steps(run.started) == [*_STEPS[:index], *[_STEPS[index]] * 3]
    # No overloaded reviewer wrote its review file.
    copies = {**(_WORK[k] if agent == LAYER_REVIEWER else {}), **_LEFT}
    _goes_on(run, go_on, _from_fix(k), made=k - 1, copies=copies)


# --- the questions --------------------------------------------------------------------------------


def _asked_and_asked_again(
    run: RoundPlanningRun,
    script: Script,
    cause: str,
    *,
    n: int = 1,
    replies: Sequence[str] = (),
) -> None:
    """The session ends at question `n`, unanswered, and the command typed again asks it once more
    with nothing driven."""
    answers = answers_in_a_terminal(script)
    action = drive_session(run, "user_review", answers, replies=replies)
    assert (action.kind, action.questions) == ("ask", (_pair(run, n),))
    assert cause in run.question(n)
    _assert_asked_again(run, n)


def _pair(run: RoundPlanningRun, n: int) -> tuple[Path, Path]:
    return run.copy / PAIRS / f"question_{n}.md", run.copy / PAIRS / f"answer_{n}.md"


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


def _told(run: RoundPlanningRun, since: int, text: str) -> list[_Step]:
    """The fixes' agents whose prompt holds `text`."""
    return _steps(
        [each for each in run.started[since:] if each.agent in _NODES and text in each.prompt]
    )


_REPLY: Final = "The blue one.\n"
_of_either_agent: Final = pytest.mark.parametrize(
    "agent", [IMPLEMENTER, LAYER_REVIEWER], ids=["implement", "review"]
)


def _blocked(agent: str) -> dict[str, list[AgentAnswer]]:
    """The first fix's `agent` leaves its half-done work and returns a blocker."""
    if agent == IMPLEMENTER:
        return {IMPLEMENTER: [implements(_LEFT, outcome="blocker", blocker="Which button?")]}
    return {IMPLEMENTER: [implements(_LEFT)], LAYER_REVIEWER: [blocks("Which button?")]}


def _goes_on_once_answered(run: RoundPlanningRun, go_on: _GoOn, *, given: bool = False) -> None:
    """From the first fix's blocker. With `given` the answer is there already."""
    started = len(run.started)
    go_on(run, _script(_STEPS), {} if given else {1: _REPLY}, "consumed: 1\n")
    assert _steps(run.started[started:]) == list(_STEPS)
    assert _told(run, started, _REPLY) == [(IMPLEMENTER, 1, 0)]
    assert set_aside_copies(run) == ({} if go_on is _headless else _LEFT)
    _assert_ended_whole(run, [_SCREENED, *_commits()])


@_both_ways
@_of_either_agent
def test_a_blocker_left_unanswered_is_asked_again_and_its_fix_done_as_a_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, agent: str, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _asked_and_asked_again(run, _blocked(agent), "\nWhich button?\n")
    assert _landed(run) == []
    _goes_on_once_answered(run, go_on)


@_of_either_agent
@pytest.mark.parametrize("answered", [False, True], ids=["open", "answered"])
def test_a_session_takes_up_the_question_a_headless_drive_left(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answered: bool, agent: str
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.script(_blocked(agent))
    assert run.drive_headless() == _PARKED
    if answered:
        run.answer(1, _REPLY)
    else:
        _assert_asked_again(run, 1)
    _goes_on_once_answered(run, _typed_again, given=answered)


@_both_ways
def test_an_answer_the_watcher_archived_still_reaches_its_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.script(_blocked(IMPLEMENTER))
    assert run.drive_headless() == _PARKED
    run.answer(1, _REPLY)
    # The drive that takes the answer is stopped before the fix lands.
    run.script({IMPLEMENTER: [implements({**_LEFT, "state/STOP": ""})]})
    assert run.drive_headless() == (3, "stopped: stop\n", "")
    for name in ("question_1.md", "answer_1.md"):
        run.write(f"{PAIRS}/answered/{name}", run.read(f"{PAIRS}/{name}"))
        run.remove(f"{PAIRS}/{name}")
    assert _landed(run) == [_SCREENED]
    started = len(run.started)

    go_on(run, _script(_STEPS), {}, "")

    assert _steps(run.started[started:]) == list(_STEPS)
    assert _told(run, started, _REPLY) == [(IMPLEMENTER, 1, 0)]
    assert set_aside_copies(run) == ({} if go_on is _headless else _LEFT)
    _assert_ended_whole(run, [_SCREENED, *_commits()])


@_both_ways
def test_the_review_limit_left_unanswered_is_asked_again_and_its_answer_starts_the_fix_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    failing = {
        IMPLEMENTER: [implements(_WORK[1])] * 5,
        LAYER_REVIEWER: [reviews_fix(1, n, passed=False) for n in range(5)],
    }
    limit = f"\nReview limit: app — {_REVIEW_FILE.format(k=1, n=4)}\n"
    _asked_and_asked_again(run, failing, limit)
    assert _landed(run) == []
    started = len(run.started)

    left = _from_fix(1, 5)
    go_on(run, _script(left), {1: _REPLY}, "consumed: 1\n")

    assert _steps(run.started[started:]) == list(left)
    assert _told(run, started, _REPLY) == [(IMPLEMENTER, 1, 0)]
    assert set_aside_copies(run) == ({} if go_on is _headless else _WORK[1])
    _assert_ended_whole(run, [_SCREENED, *_commits((6, 1))], reviews=(6, 1))


@_both_ways
def test_a_park_point_is_asked_about_until_its_change_is_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    cause = (
        f"workflow park point: {_DETAIL.format(k=1)} → ### Workflow change (applied by hand) is "
        "not on the branch tip"
    )
    waits = {IMPLEMENTER: [implements(outcome="blocker", blocker=cause)]}
    _asked_and_asked_again(run, waits, cause)
    # Answered with the change not there.
    _asked_and_asked_again(run, waits, cause, n=2, replies=["It is pushed.\n"])
    assert _steps(run.started) == [(IMPLEMENTER, 1, 0)] * 2

    run.write(_WORKFLOW, "on: push\n")
    commit(run.copy, [run.copy / _WORKFLOW], "ci: Add the job")
    started = len(run.started)
    script = _script(_from_fix(2))
    lands = implements(outcome="park_point_landed", cause="0a1b2c3 ci: Add the job")
    script[IMPLEMENTER].insert(0, lands)
    go_on(run, script, {2: "It is pushed now.\n"}, "consumed: 1 2\n")

    assert _steps(run.started[started:]) == [(IMPLEMENTER, 1, 0), *_from_fix(2)]
    # The set a commit with no work file names: the index and the fix's review folder.
    body = f"mark Finding 1 done — {INDEX}, {_REVIEW_FILE.format(k=1, n=0).rpartition('/')[0]}"
    _assert_ended_whole(
        run,
        [
            _SCREENED,
            ("ci: Add the job", "", (_WORKFLOW,)),
            _SCREENED,
            (_SUBJECTS[1], body, (INDEX,)),
            *_commits()[1:],
        ],
        reviews=(0, 1),
        work={"src/a.py": "a = 1\n", **_WORK[2], _WORKFLOW: "on: push\n"},
    )


@_both_ways
def test_a_refused_commit_left_unanswered_is_made_once_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.refuse_commit_of(1)
    _asked_and_asked_again(run, _script(_STEPS[:2]), "this commit is refused")
    assert _landed(run) == []
    started = len(run.started)

    run.take_commits()
    go_on(run, _script(_from_fix(2)), {1: "Try again.\n"}, "consumed: 1\n")

    # The fix's work is committed as it is, so its agents do not go out again.
    assert _steps(run.started[started:]) == list(_from_fix(2))
    assert set_aside_copies(run) == {}
    _assert_ended_whole(run, [_SCREENED, *_commits()])


@_both_ways
def test_a_held_push_is_asked_about_until_it_goes_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.hold_push_after(1)
    _asked_and_asked_again(run, _script(_STEPS[:2]), _WORKFLOW)
    # Answered with nothing pushed.
    _asked_and_asked_again(run, {}, _WORKFLOW, n=2, replies=["It is pushed.\n"])
    first, *rest = _commits()
    assert _landed(run) == [first, _SCREENED]
    started = len(run.started)

    run.take_pushes()
    # The second question is the start's own, so its answer is used before the first one's.
    go_on(run, _script(_from_fix(2)), {2: "It is pushed now.\n"}, "consumed: 2 1\n")

    assert _steps(run.started[started:]) == list(_from_fix(2))
    assert _told(run, started, "It is pushed") == []
    _assert_ended_whole(run, [first, _SCREENED, _SCREENED, *rest])
