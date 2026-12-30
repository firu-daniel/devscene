"""The rule this file exists to enforce: reviews cut at any step go on when the run is started
again, whichever way it ran before and runs next. No committed review or fix is done again, an
interrupted one is done again as a whole, and nothing an interrupted agent left is in any commit.

Every run starts at a committed implementation. The architecture review is clean, the code review
fails its first check and has one finding over two layers, and the skeptic review is clean. The
points the run is cut at:
- each agent, before it wrote and after: a session, taken up both ways, and a headless drive, taken
  up by a session. The one that is cut also leaves a new file and a change of a committed one that
  no second run makes. A session puts both back and keeps a copy; a headless drive keeps none;
- a process killed at the code review's commit and at its finding's, before the tick, between the
  tick and the commit, and right after the commit landed, and at the ledger commits of `Bm`, `C` and
  `C2f`, in all four orders of the two routes. The host ticks an entry before it asks for a ledger
  commit, so those have no first point. Two headless drives also meet at a task's commit.
A reviewer with an answer is cut the same way, and its question is left open on one route and
answered on the other. A return handed back after a headless drive went on is refused with nothing
changed, also where that drive stands at the same node of another review.

The stops, each with its `go_on:` line, then continued both ways:
- STOP and the kill switch placed while a reviewer or an implementer is out: its return is taken,
  nothing is committed, and the review or the fix is done again. PAUSE: its commit is made first;
- three overloaded returns.
The questions left unanswered when the session ended, asked again with nothing driven, then answered
and continued both ways: a reviewer's own, a fifth failed check, a blocker, a workflow park point, a
refused commit and a held push, the last two at the review and at the fix.

Every case ends with the files, ticks, ledger marks and commits of the uninterrupted run. Three
differences are allowed, each asserted:
- a commit a question adds, and one more of the run reports where a cut left them uncommitted;
- one more check file, where a review is done again after its last check wrote one: that file is
  kept, and the next check takes the next number;
- the number of returns in the run reports, which counts each one the host took.

Each case runs over the run `task_planning_run.py` plants under `tmp_path`, the session being
`terminal_docs_run.py`'s stand-in. Every expected value is a literal written from the task plan's
rules, the graphs and the commit-message policy, never taken from the output of the code under test,
and no case asserts a duration.

Deliberately not covered:
- A change of the user's own found on the way.
- The parity review, whose graph has the architecture review's steps.
- The gates a headless drive goes on to once `C2f` is committed, but that it asks about them.
- The start, the planning and the implementation: `test_terminal_task_interruptions.py` and
  `test_terminal_implementation_interruptions.py`.
"""

import json
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, ScriptedAnswer, Session
from fake_launcher import runs_on
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    BRANCH_REVIEWER,
    CLOSED_LIST,
    IMPLEMENTER,
    LEDGER,
    OBSERVATIONS,
    PAIRS,
    PROMPT,
    REPORTS,
    REVIEW_CHECKER,
    SKEPTIC_REVIEWER,
    STORY,
    TASK,
    AgentAnswer,
    Finding,
    HeadlessCut,
    PlannedTask,
    TaskPlanningRun,
    answers_in_a_terminal,
    check_file,
    checks,
    finding_file,
    implements,
    marked,
    outcome_of,
    review_index,
    reviews,
    set_aside_copies,
)
from terminal_docs_run import (
    Action,
    SessionCut,
    WaitCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    overload,
)

_TYPED: Final = "/devscene:branch-start-plan-autonomous"
_RETURN_FILES: Final = "state/scratch/flow-walker-feat_x"
_WORKFLOW: Final = ".github/workflows/ci.yml"
_FIX: Final = Finding(1, "fix", ("app", "general"))

# An agent handed out: `code` is the code review's reviewer, `code-check-0` its first check,
# `code-revise-0` its reviewer after that check, `code-answer-1` its reviewer with the answer to
# question 1, and `code-1-app` the implementer of its finding 1 for the layer `app`.
_Step: TypeAlias = str
_CODE_FIX: Final[tuple[_Step, ...]] = ("code-1-app", "code-1-general")
# The agents an uninterrupted run hands out, in order.
_STEPS: Final[tuple[_Step, ...]] = (
    *("arch", "code", "code-check-0", "code-revise-0", "code-check-1"),
    *_CODE_FIX,
    "skeptic",
)
# Those once the reviewer's question is answered.
_ANSWERED: Final[tuple[_Step, ...]] = ("code-answer-1", *_STEPS[2:])
_FIX_AT: Final = _STEPS.index("code-1-app")
_SKEPTIC_AT: Final = _STEPS.index("skeptic")

_REVIEWERS: Final[Mapping[str, str]] = {
    "arch": ARCHITECTURE_REVIEWER,
    "code": BRANCH_REVIEWER,
    "skeptic": SKEPTIC_REVIEWER,
}
_WRITES: Final[Mapping[_Step, Mapping[str, str]]] = {
    "code-1-app": {"app/code.txt": "code in app\n"},
    "code-1-general": {"code.txt": "code\n"},
}
# What an agent leaves that no second run of it writes: a new file, and a change of a committed one.
_LEFT: Final = {"left.txt": "left behind\n", "base.txt": "half done\n"}
_WORK_FILES: Final = {"base.txt": "base\n", "app/code.txt": "code in app\n", "code.txt": "code\n"}


# --- the commits, as literals ---------------------------------------------------------------------


@dataclass(frozen=True)
class _Landed:
    """A commit; `ticked` is the ledger entries it holds ticked and the one before it does not."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()


def _flip(entry: str) -> _Landed:
    return _Landed(f"chore: Flow progress {entry} for feat_x", (LEDGER,), (entry,))


def _reviewed(entry: str, *files: str) -> _Landed:
    return _Landed("chore: add code review for feat_x", tuple(sorted((*files, LEDGER))), (entry,))


_CODE_FILES: Final = (review_index(BRANCH_REVIEWER), finding_file(BRANCH_REVIEWER, 1))
_REPORTED: Final = _Landed("chore: Record run reports for feat_x", (REPORTS,))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress P0 for feat_x", (LEDGER,))
# The review as it was when it asked, with no entry of the ledger.
_ASKED: Final = _Landed("chore: add code review for feat_x", tuple(sorted(_CODE_FILES)))
_FIXED: Final = _Landed(
    "fix: Code review finding 1 — fix",
    ("app/code.txt", "code.txt", review_index(BRANCH_REVIEWER)),
)
_ENTRIES: Final = ("A2g", "A2f", "Bg", "Bm", "C", "C2g", "C2m", "C2f")


def _commits(checked: int = 2, *, fix: _Landed = _FIXED) -> tuple[_Landed, ...]:
    """Those of an uninterrupted run; `checked` is how many check files the code review has."""
    check_files = (check_file(BRANCH_REVIEWER, n) for n in range(checked))
    return (
        _reviewed("A2g", review_index(ARCHITECTURE_REVIEWER)),
        _flip("A2f"),
        _reviewed("Bg", *_CODE_FILES, *check_files),
        _flip("Bm"),
        fix,
        _flip("C"),
        _REPORTED,
        _reviewed("C2g", review_index(SKEPTIC_REVIEWER)),
        _flip("C2m"),
        _flip("C2f"),
        _REPORTED,
    )


# How many of them there are when the first agent of each unit goes out.
_BEFORE_CODE: Final = 2
_BEFORE_FIX: Final = 4
_BEFORE_SKEPTIC: Final = 7


def _landed_before(step: _Step) -> int:
    if step in _CODE_FIX:
        return _BEFORE_FIX
    word = step.partition("-")[0]
    return {"arch": 0, "code": _BEFORE_CODE, "skeptic": _BEFORE_SKEPTIC}[word]


# --- the agents -----------------------------------------------------------------------------------


def _step(session: Session) -> _Step:
    """Read from the prompt, so an agent started for another unit is another step."""
    prompt = session.prompt
    if session.agent == IMPLEMENTER:
        found = re.match(
            r"Implement (\d+)\. .* from \S+/feat_x_([a-z]+)_review/finding_(\d+)\.md\.\n"
            r"layer: (\S+)\n",
            prompt,
        )
        assert found is not None and found[1] == found[3], prompt
        return f"{found[2]}-{found[1]}-{found[4]}"
    if session.agent == REVIEW_CHECKER:
        found = re.match(r"review_path: \S+/feat_x_([a-z]+)_review\.md\n", prompt)
        number = re.search(r"^iteration: (\d+)$", prompt, re.M)
        assert found is not None and number is not None, prompt
        return f"{found[1]}-check-{number[1]}"
    (word,) = [word for word, agent in _REVIEWERS.items() if agent == session.agent]
    if not prompt.startswith("Adjust the "):
        return word
    answered = re.search(r" Park answer: \S+/question_(\d+)\.md \+ ", prompt)
    if answered is not None:
        return f"{word}-answer-{answered[1]}"
    failed = re.search(r" per findings at \S+/review_(\d+)\.md\.$", prompt)
    assert failed is not None, prompt
    return f"{word}-revise-{failed[1]}"


def _steps(sessions: Sequence[Session]) -> list[_Step]:
    """All but an answer's screen."""
    return [_step(each) for each in sessions if each.agent != SCREEN_REVIEWER]


def _agent_of(step: _Step) -> str:
    if step in _CODE_FIX:
        return IMPLEMENTER
    return REVIEW_CHECKER if "-check-" in step else _REVIEWERS[step.partition("-")[0]]


def _code_review(draft: int, *, answered: bool = False) -> AgentAnswer:
    """With `answered`, one that used the answer to question 1."""
    return reviews(BRANCH_REVIEWER, [_FIX], draft=draft, used=[1] if answered else [])


def _script(steps: Sequence[_Step], *, answered: bool = False) -> dict[str, list[AgentAnswer]]:
    """The agents' answers for `steps`. The first check fails draft 1 and every later one passes
    draft 2, so a review started again after a kept check file is draft 2 at once."""
    rechecked = "code-check-0" not in steps and any("-check-" in each for each in steps)
    script: dict[str, list[AgentAnswer]] = {}
    for step in steps:
        if step in _CODE_FIX:
            answer = implements(_WRITES[step])
        elif "-check-" in step:
            n = int(step.rpartition("-")[2])
            answer = checks(BRANCH_REVIEWER, n, passed=n > 0)
        elif step.startswith("code"):
            draft = 2 if rechecked or step == "code-revise-0" else 1
            answer = _code_review(draft, answered=answered)
        else:
            answer = reviews(_REVIEWERS[step])
        script.setdefault(_agent_of(step), []).append(answer)
    return script


def _again_from(step: _Step, *, wrote: bool, steps: Sequence[_Step] = _STEPS) -> tuple[_Step, ...]:
    """The agents still to go out once `step` was cut: its unit's from the first one. A check that
    wrote its file keeps it, so the next one has the next number."""
    if step in _CODE_FIX:
        return tuple(steps[steps.index(_CODE_FIX[0]) :])
    if not step.startswith("code"):
        return tuple(steps[steps.index(step) :])
    start = next(at for at, each in enumerate(steps) if each.startswith("code"))
    checked = sum("-check-" in each for each in steps[start : steps.index(step) + wrote])
    if checked == 0:
        return tuple(steps[start:])
    return (steps[start], f"code-check-{checked}", *_CODE_FIX, "skeptic")


# --- the planted run ------------------------------------------------------------------------------


def _planted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
    run = TaskPlanningRun(tmp_path, monkeypatch, closes=True)
    run.restore_at_start()
    run.commit_implementation({"base.txt": "base\n"})
    return run


def _landed(run: TaskPlanningRun) -> list[_Landed]:
    """The commits after the implementation's."""
    landed, before = [], set[str]()
    for each in outcome_of(run).commits:
        entries = () if each.ledger is None else marked(each.ledger, "x")
        ticked = tuple(entry for entry in entries if entry not in before)
        assert before <= set(entries), f"{each.subject} takes a tick back"
        before.update(ticked)
        landed.append(_Landed(each.subject, each.files, ticked))
        assert each.body == "", each.subject
    assert [each.subject for each in landed[:2]] == ["fixture", "implementation"]
    return landed[2:]


def _shas(run: TaskPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _files(run: TaskPlanningRun) -> dict[str, bytes]:
    """Every file of the run copy outside `.git`, and `HEAD`."""
    files = {
        path.relative_to(run.copy).as_posix(): path.read_bytes()
        for path in run.copy.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(run.copy).parts
    }
    # `run` clears the terminal record, an aid no answer depends on.
    files.pop("state/.flow_walker_state/terminal_runs/feat_x.json", None)
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


# --- going on, and the end every case shares ------------------------------------------------------


def _typed_again(
    run: TaskPlanningRun, script: Mapping[str, Sequence[AgentAnswer]], _consumed: str
) -> None:
    with run.stops_after("C2f"):
        action = drive_session(run, "task", answers_in_a_terminal(script))
    assert (action.kind, action.reason) == ("stopped", "stop"), action


def _headless(
    run: TaskPlanningRun, script: Mapping[str, Sequence[AgentAnswer]], consumed: str
) -> None:
    """`consumed` is the line the drive prints of the answers it used, or nothing."""
    run.script(script)
    assert run.drive(until="C2f") == (3, f"stopped: stop\n{consumed}", "")


def _headless_to_the_gates(
    run: TaskPlanningRun, script: Mapping[str, Sequence[AgentAnswer]], _consumed: str
) -> None:
    """With `C2f` committed the next row is the gates', for which no round is scripted: the drive
    asks about them."""
    run.script(script)
    assert run.drive(until="C2f") == (3, "stopped: park\n", "")
    assert "\nRaised by: task_run_gates gates " in run.read(f"{PAIRS}/question_1.md")


_GoOn: TypeAlias = Callable[[TaskPlanningRun, Mapping[str, Sequence[AgentAnswer]], str], None]
_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)
_from_either: Final = pytest.mark.parametrize(
    "was_headless", [False, True], ids=["session", "headless"]
)


def _check_files(steps: Sequence[_Step]) -> int:
    """How many the code review has once `steps` ended."""
    return max((int(each.rpartition("-")[2]) + 1 for each in steps if "-check-" in each), default=2)


def _reviews_in(steps: Sequence[_Step], word: str) -> int:
    """The returns of the reviewer `word` in `steps` that the run reports count."""
    return sum(_agent_of(each) == _REVIEWERS[word] for each in steps)


def _rest(
    commits: Sequence[_Landed], left: Sequence[_Step], *, session: bool, owed: bool
) -> list[_Landed]:
    """`commits` with those of the run reports where they land. With `owed`, a cut left them
    uncommitted: a session commits them before it goes on, a headless drive after the next row that
    adds to them, or at its end. Only a row that takes a reviewer's return adds to them."""
    rest = []
    if owed and session:
        rest.append(_REPORTED)
        owed = False
    for each in commits:
        if each == _REPORTED:
            continue
        rest.append(each)
        if (each == _flip("C") and _reviews_in(left, "code")) or (
            each == _flip("C2f") and (owed or "skeptic" in left)
        ):
            rest.append(_REPORTED)
            owed = False
    if owed:
        rest.append(_REPORTED)
    return rest


def _state_files(checked: int, *, answered: bool) -> dict[str, str]:
    heading = "\n## Phase 2 Readiness — Ordered Fix List\n\n"
    clean = f"# Review\n\nDraft 0.\n{heading}No findings.\n"
    used = "Park answer consumed: state/clarifications/feat_x/answer_1.md\n" if answered else ""
    return {
        PROMPT: "# Task\n",
        STORY: f"# Story\n\nDraft 0.\n{CLOSED_LIST}",
        TASK: "### Task 1\n\nDraft 0.\n",
        review_index(ARCHITECTURE_REVIEWER): clean,
        review_index(BRANCH_REVIEWER): (
            f"# Review\n\nDraft 2.\n{used}\n### 1. fix\n{heading}"
            "1. [x] **Finding 1** — fix _(layer: app, general)_\n"
        ),
        finding_file(BRANCH_REVIEWER, 1): "### 1. fix\n\nDraft 2.\n",
        **{check_file(BRANCH_REVIEWER, n): PASS_BODY if n else FAIL_BODY for n in range(checked)},
        review_index(SKEPTIC_REVIEWER): clean,
    }


def _assert_ended_whole(
    run: TaskPlanningRun,
    commits: Sequence[_Landed],
    *,
    returns: int = 2,
    files: Mapping[str, str],
    work: Mapping[str, str] = _WORK_FILES,
    uncommitted: Sequence[str] = (),
) -> None:
    """`returns` is the branch reviewer's in the run reports, `files` the state directory's others,
    and `work` the committed files outside it."""
    found = _landed(run)
    assert found == list(commits)
    assert sorted(entry for each in found for entry in each.ticked) == sorted(_ENTRIES)
    subjects = [each.subject for each in found]
    for entry in ("A2f", "Bm", "C", "C2m", "C2f"):
        assert subjects.count(f"chore: Flow progress {entry} for feat_x") == 1
    assert subjects.count("fix: Code review finding 1 — fix") == 1

    outcome = outcome_of(run)
    state = dict(outcome.files)
    assert json.loads(state.pop(REPORTS)) == {
        "reports": {
            "branch-reviewer": {"corpus_staleness": [], "returns": returns},
            "skeptic-reviewer": {"corpus_staleness": [], "returns": 1},
        }
    }
    assert state == dict(files)
    assert marked(outcome.ledger, "x") == ("P0", "P1", "P3", "A", *_ENTRIES)
    listed = git(run.copy, "ls-files", "--", ".", ":!state", ":!.gitignore", ":!*.json")
    assert {path: run.read(path) for path in listed.splitlines()} == dict(work)
    assert outcome.uncommitted == tuple(uncommitted)


def _goes_on(
    run: TaskPlanningRun,
    go_on: _GoOn,
    left: Sequence[_Step],
    *,
    landed: int,
    more: Sequence[_Landed] = (),
    lost: Sequence[_Step] = (),
    copies: Mapping[str, str] | None = None,
    uncommitted: Sequence[str] = (),
    answered: bool = False,
    consumed: str = "",
    reviewer_answered: bool = False,
    owed: bool | None = None,
    unreported: int = 0,
    script: Mapping[str, Sequence[AgentAnswer]] | None = None,
    fix: _Landed = _FIXED,
    files: Mapping[str, str] | None = None,
    work: Mapping[str, str] = _WORK_FILES,
) -> None:
    """Goes on to the tick of `C2f`, and holds the end against the uninterrupted run's.

    - `left` is the agents still to go out, and `script` their answers where they are not their own.
    - `landed` is how many of `_commits` there are, and `more` the commits after them.
    - `lost` is the last agents started, whose returns the host never took, and `unreported` the
      code reviewer's returns that a headless drive took and left out of the run reports.
    - `copies` is what a session keeps of the interrupted unit, and `uncommitted` what it leaves.
    - `answered` is whether an answer is still to be screened, and `consumed` the answers a headless
      drive says it used. `reviewer_answered` is whether question 1 was the code reviewer's.
    - `owed` is whether the run reports hold a return that no commit of theirs has. Left out, they
      do where a reviewer of the open review returned and `more` has no commit of theirs."""
    started = _steps(run.started)
    taken = started[: len(started) - len(lost)]
    assert started[len(taken) :] == list(lost)
    checked = _check_files([*started, *left])
    commits = _commits(checked, fix=fix)
    made = [*commits[:landed], *more]
    assert _landed(run) == made
    before, at = _shas(run), len(run.started)
    if owed is None:
        word = "code" if landed < _BEFORE_SKEPTIC else "skeptic"
        owed = _reviews_in(taken, word) > 0 and _REPORTED not in more
    session = go_on is _typed_again

    go_on(
        run,
        script or _script(left, answered=reviewer_answered),
        f"consumed: {consumed}\n" if consumed else "",
    )

    assert _steps(run.started[at:]) == list(left)
    assert _shas(run)[: len(before)] == before
    # A headless drive's restore keeps no copy.
    assert set_aside_copies(run) == (dict(copies or {}) if session else {})
    screened = [_SCREENED] if answered else []
    rest = _rest(commits[landed:], left, session=session, owed=owed)
    _assert_ended_whole(
        run,
        [*made, *screened, *rest],
        returns=_reviews_in(taken, "code") + _reviews_in(left, "code") - unreported,
        files={**_state_files(checked, answered=reviewer_answered), **(files or {})},
        work=work,
        uncommitted=uncommitted if session else (),
    )


# A killed drive never commits its observations, and a session leaves them alone.
_BY_A_KILLED_DRIVE: Final = (f"?? {OBSERVATIONS}",)


@_both_ways
def test_an_uninterrupted_run_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _goes_on(run, go_on, _STEPS, landed=0)
    assert _landed(run) == list(_commits())


# --- a cut at an agent ----------------------------------------------------------------------------


@dataclass(frozen=True)
class _At:
    """An agent of `steps`, before it wrote or after."""

    step: _Step
    wrote: bool
    steps: tuple[_Step, ...] = _STEPS

    @property
    def name(self) -> str:
        return f"{self.step}-{'wrote' if self.wrote else 'out'}"

    @property
    def landed(self) -> int:
        return _landed_before(self.step)

    @property
    def before(self) -> tuple[_Step, ...]:
        return self.steps[: self.steps.index(self.step)]

    @property
    def left(self) -> tuple[_Step, ...]:
        return _again_from(self.step, wrote=self.wrote, steps=self.steps)

    @property
    def _answered(self) -> bool:
        return self.steps == _ANSWERED

    @property
    def leaves(self) -> AgentAnswer:
        """The agent's answer, with the files no second run of it writes."""
        script = _script([*self.before, self.step], answered=self._answered)
        answer = script[_agent_of(self.step)][-1]
        return replace(answer, writes={**answer.writes, **_LEFT})

    @property
    def copies(self) -> dict[str, str]:
        """What the unit's earlier agents wrote and what this one left. The check files stay."""
        written: dict[str, str] = {}
        if self.step == "code-1-general":
            written |= _WRITES["code-1-app"]
        elif self.step in ("code-check-0", "code-revise-0", "code-check-1"):
            draft = 2 if self.step == "code-check-1" else 1
            written |= _code_review(draft, answered=self._answered).writes
        if self.wrote:
            written |= self.leaves.writes
        kept = {check_file(BRANCH_REVIEWER, n) for n in range(2)}
        return {path: text for path, text in written.items() if path not in kept}

    def cuts_a_session(self, run: TaskPlanningRun, *, screens: int = 0) -> Action:
        """`screens` is the answers screened before the first agent of `steps` goes out."""
        script = _script(self.before, answered=self._answered)
        script.setdefault(_agent_of(self.step), []).append(self.leaves)
        cut = SessionCut(screens + len(self.before) + 1, self.wrote)
        action = drive_session(run, "task", answers_in_a_terminal(script), cut=cut)
        (handed,) = action.agents
        assert handed.return_file.exists() == self.wrote
        self._assert_cut(run)
        return action

    def kills_a_headless_drive(self, run: TaskPlanningRun) -> None:
        """A drive whose first agent is the first of `steps`."""
        run.script(_script(self.before, answered=self._answered))
        leaving = self.leaves.writes if self.wrote else {}
        run.drive_until_killed(HeadlessCut(_agent_of(self.step), leaving))
        self._assert_cut(run)

    def _assert_cut(self, run: TaskPlanningRun) -> None:
        assert _steps(run.started)[-len(self.before) - 1 :] == [*self.before, self.step]
        assert run.exists("left.txt") == self.wrote


_AGENTS: Final = tuple(_At(step, wrote) for step in _STEPS for wrote in (False, True))
_at_every_agent: Final = pytest.mark.parametrize("at", _AGENTS, ids=lambda at: at.name)


@_both_ways
@_at_every_agent
def test_a_session_cut_at_an_agent_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.cuts_a_session(run)
    _goes_on(run, go_on, at.left, landed=at.landed, lost=[at.step], copies=at.copies)


@_at_every_agent
def test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.kills_a_headless_drive(run)
    _goes_on(
        run,
        _typed_again,
        at.left,
        landed=at.landed,
        lost=[at.step],
        copies=at.copies,
        uncommitted=_BY_A_KILLED_DRIVE,
    )


# --- a kill at a commit ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At commit `at` of `_commits`, once the agents up to `last` returned: `before` the tick,
    between the tick and the commit (`ticked`), or once it `landed`."""

    kind: str
    number: int | str | None
    at: int
    last: _Step
    when: str

    @property
    def name(self) -> str:
        return f"{self.kind}{'' if self.number is None else f'-{self.number}'}-{self.when}"

    @property
    def up_to(self) -> int:
        return _STEPS.index(self.last) + 1

    @property
    def landed(self) -> int:
        return self.at + (self.when == "landed")

    @property
    def _unit_is_open(self) -> bool:
        """A ledger commit comes after its unit's."""
        return self.when != "landed" and self.kind == "code_review"

    @property
    def left(self) -> tuple[_Step, ...]:
        return _again_from(self.last, wrote=True) if self._unit_is_open else _STEPS[self.up_to :]

    @property
    def copies(self) -> dict[str, str]:
        if not self._unit_is_open:
            return {}
        if self.number is None:
            return dict(_code_review(2).writes)
        return {**_WRITES["code-1-app"], **_WRITES["code-1-general"]}

    def plant_and_kill(self, run: TaskPlanningRun, *, headless: bool) -> None:
        # The host ticks a ledger entry itself, so its kill before the commit is one after the tick.
        ticked = self.when == "ticked" and self.kind != "ledger-flip"
        run.kill_at_commit(self.kind, self.number, landed=self.when == "landed", ticked=ticked)
        script = _script(_STEPS[: self.up_to])
        if headless:
            run.script(script)
            run.drive_until_killed()
        else:
            drive_session_until_killed(run, "task", answers_in_a_terminal(script))
        assert _steps(run.started) == list(_STEPS[: self.up_to])
        assert self._is_ticked(run) == (self.when != "before")

    def _is_ticked(self, run: TaskPlanningRun) -> bool:
        if self.number == 1:
            return "1. [x] **Finding 1**" in run.read(review_index(BRANCH_REVIEWER))
        return (self.number or "Bg") in marked(run.read(LEDGER), "x")


_WHENS: Final = ("before", "ticked", "landed")
_KILLS: Final = (
    *(_Kill("code_review", None, 2, "code-check-1", when) for when in _WHENS),
    *(_Kill("code_review", 1, 4, "code-1-general", when) for when in _WHENS),
    *(_Kill("ledger-flip", "Bm", 3, "code-check-1", when) for when in ("ticked", "landed")),
    *(_Kill("ledger-flip", "C", 5, "code-1-general", when) for when in ("ticked", "landed")),
    *(_Kill("ledger-flip", "C2f", 9, "skeptic", when) for when in ("ticked", "landed")),
)


@_both_ways
@_from_either
@pytest.mark.parametrize("kill", _KILLS, ids=lambda kill: kill.name)
def test_a_run_killed_at_a_commit_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    kill.plant_and_kill(run, headless=was_headless)
    reviewed = kill.at == 9 and kill.when == "landed"
    _goes_on(
        run,
        _headless_to_the_gates if reviewed and go_on is _headless else go_on,
        kill.left,
        landed=kill.landed,
        copies=kill.copies,
        uncommitted=_BY_A_KILLED_DRIVE if was_headless else (),
    )


@pytest.mark.parametrize("when", _WHENS)
def test_a_headless_drive_killed_at_a_tasks_commit_is_taken_up_by_a_headless_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, when: str
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch, closes=True)
    run.restore_at_start()
    run.commit_plan([PlannedTask(1, "one"), PlannedTask(2, "two")])
    first, second = implements({"one.txt": "one\n"}), implements({"two.txt": "two\n"})
    left = replace(first, writes={**first.writes, "left.txt": "left behind\n"})
    landed = when == "landed"
    run.kill_at_commit("task", 1, landed=landed, ticked=when == "ticked")
    run.script({IMPLEMENTER: [first if landed else left]})
    run.drive_until_killed()
    assert ("1. [x] **Task 1**" in run.read(STORY)) == (when != "before")

    run.script({IMPLEMENTER: [second] if landed else [first, second]})
    assert run.drive() == (3, "stopped: stop\n", "")

    again = [] if landed else ["Implement Task 1 — one"]
    assert [each.prompt.partition(" from ")[0] for each in run.started] == [
        "Implement Task 1 — one",
        *again,
        "Implement Task 2 — two",
    ]
    outcome = outcome_of(run)
    assert [(each.subject, each.files) for each in outcome.commits[2:]] == [
        ("feat: Task 1 — one", ("one.txt", STORY)),
        ("feat: Task 2 — two", (STORY, "two.txt")),
        ("chore: Flow progress A for feat_x", (LEDGER,)),
    ]
    assert not run.exists("left.txt")
    assert outcome.uncommitted == ()


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize(
    "other",
    [None, "arch", "code", "skeptic"],
    ids=["finished", "same-review", "next-review", "last-review"],
)
def test_a_return_handed_back_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, other: _Step | None
) -> None:
    """`other` is the reviewer that drive was killed at, where its saved walk stands at the same
    node as the session's."""
    run = _planted(tmp_path, monkeypatch)
    # The agent answered, so nothing but the other route refuses the call.
    action = _At("arch", wrote=True).cuts_a_session(run)
    if other is None:
        _headless(run, _script(_STEPS), "")
    else:
        _At(other, wrote=True).kills_a_headless_drive(run)
    files = _files(run)

    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )

    assert _files(run) == files
    if other is None:
        _assert_ended_whole(run, _commits(), files=_state_files(2, answered=False))
        return
    at = _At(other, wrote=True)
    _goes_on(
        run,
        _typed_again,
        at.left,
        landed=at.landed,
        lost=[other],
        copies=at.copies,
        uncommitted=_BY_A_KILLED_DRIVE,
    )


# --- the stops ------------------------------------------------------------------------------------

_while_out: Final = pytest.mark.parametrize("step", ["code", "code-1-app"], ids=["review", "fix"])


def _stopped_by(run: TaskPlanningRun, name: str, reason: str, step: _Step) -> None:
    """Stops the run by a file placed while `step` is out, then removes the file."""
    signal = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    signal.parent.mkdir(exist_ok=True)
    script = answers_in_a_terminal(_script(_STEPS))
    while_out = {_STEPS.index(step) + 1: signal.touch}
    action = drive_session(run, "task", script, while_out=while_out)
    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {signal}, then type {_TYPED} to go on."
    assert [path for path in (run.copy / _RETURN_FILES).rglob("*") if path.is_file()] == []
    signal.unlink()


@_both_ways
@_while_out
@pytest.mark.parametrize(("name", "reason"), [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch")])
def test_a_stop_placed_while_an_agent_is_out_commits_nothing_of_its_unit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    step: _Step,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, name, reason, step)
    assert _steps(run.started) == list(_STEPS[: _STEPS.index(step) + 1])

    _goes_on(
        run,
        go_on,
        _again_from(step, wrote=True),
        landed=_landed_before(step),
        # A run that stops commits the run reports.
        more=[_REPORTED],
        copies=_code_review(1).writes if step == "code" else _WRITES[step],
    )


@_both_ways
@pytest.mark.parametrize(
    ("step", "up_to", "landed"),
    [("code", _FIX_AT, _BEFORE_FIX), ("code-1-app", _SKEPTIC_AT, _BEFORE_FIX + 1)],
    ids=["review", "fix"],
)
def test_a_pause_placed_while_an_agent_is_out_waits_for_its_units_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    step: _Step,
    up_to: int,
    landed: int,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, "PAUSE", "pause", step)
    assert _steps(run.started) == list(_STEPS[:up_to])
    _goes_on(run, go_on, _STEPS[up_to:], landed=landed, more=[_REPORTED])


@_both_ways
@_while_out
def test_three_overloaded_returns_stop_the_run_and_the_unit_is_done_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    before = _STEPS[: _STEPS.index(step)]
    script = answers_in_a_terminal(_script(before))
    script.setdefault(_agent_of(step), []).extend([overload(_LEFT)] * 3)

    action = drive_session(run, "task", script)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    _goes_on(
        run,
        go_on,
        _again_from(step, wrote=False),
        landed=_landed_before(step),
        more=[] if step == "code" else [_REPORTED],
        lost=[step] * 3,
        copies=_LEFT,
    )


# --- the questions --------------------------------------------------------------------------------


def _asked_and_asked_again(
    run: TaskPlanningRun,
    script: Mapping[str, list[ScriptedAnswer]],
    cause: str,
    *,
    n: int = 1,
    while_out: Mapping[int, Callable[[], None]] | None = None,
) -> None:
    """The session ends at question `n`, unanswered, and the command typed again asks it once more
    with nothing driven."""
    question, answer = (run.copy / PAIRS / f"{name}_{n}.md" for name in ("question", "answer"))
    action = drive_session(run, "task", script, while_out=while_out)
    assert (action.kind, action.questions) == ("ask", ((question, answer),))
    assert cause in question.read_text(encoding="utf-8")

    files, started = _files(run), len(run.started)
    again = drive_session(run, "task", {})
    assert (again.kind, again.questions) == ("ask", ((question, answer),))
    assert len(run.started) == started
    assert _files(run) == files


_QUESTION: Final = "Which cache?"
_ASKING: Final[Mapping[str, Sequence[AgentAnswer]]] = {
    ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER)],
    BRANCH_REVIEWER: [reviews(BRANCH_REVIEWER, [_FIX], questions=[_QUESTION])],
}


def _reviewer_asks(run: TaskPlanningRun, *, headless: bool) -> list[_Landed]:
    """Up to the code reviewer's question, and the commits it adds. A headless drive leaves the
    return that asked out of the run reports."""
    if not headless:
        _asked_and_asked_again(run, answers_in_a_terminal(_ASKING), f"## Q1 — {_QUESTION}\n")
        return [_ASKED, _REPORTED]
    run.script(_ASKING)
    assert run.drive(until="C2f") == (3, "stopped: park\n", "")
    assert f"## Q1 — {_QUESTION}\n" in run.read(f"{PAIRS}/question_1.md")
    return [_ASKED]


@_both_ways
@_from_either
def test_a_reviewers_question_is_asked_by_either_route_until_it_is_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    asked = _reviewer_asks(run, headless=was_headless)
    # The route that goes on finds it open first.
    if go_on is _headless:
        run.script({})
        assert run.drive(until="C2f") == (3, "stopped: park\n", "")
    else:
        _asked_and_asked_again(run, {}, _QUESTION)
    assert _steps(run.started) == ["arch", "code"]

    run.answer(1, "The shared cache.\n")
    _goes_on(
        run,
        go_on,
        _ANSWERED,
        landed=_BEFORE_CODE,
        more=asked,
        answered=True,
        consumed="1",
        reviewer_answered=True,
        owed=False,
        unreported=int(was_headless),
    )


@pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [(False, _typed_again), (False, _headless), (True, _typed_again)],
    ids=["session-typed-again", "session-headless-next", "headless-typed-again"],
)
@pytest.mark.parametrize("step", ["code-answer-1", "code-revise-0"])
@pytest.mark.parametrize("wrote", [False, True], ids=["out", "wrote"])
def test_a_run_cut_once_the_reviewers_question_was_answered_is_taken_up(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    wrote: bool,
    step: _Step,
    was_headless: bool,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    asked = _reviewer_asks(run, headless=was_headless)
    run.answer(1, "The shared cache.\n")
    at = _At(step, wrote, _ANSWERED)
    if was_headless:
        at.kills_a_headless_drive(run)
    else:
        at.cuts_a_session(run, screens=1)

    # The answer is screened once, and the reviewer gets it again.
    _goes_on(
        run,
        go_on,
        at.left,
        landed=_BEFORE_CODE,
        more=[*asked, _SCREENED],
        lost=[step],
        copies=at.copies,
        uncommitted=[f" M {OBSERVATIONS}"] if was_headless else (),
        consumed="1",
        reviewer_answered=True,
        owed=step != "code-answer-1",
        unreported=int(was_headless),
    )


@_both_ways
def test_a_fifth_failed_check_is_asked_about_and_the_review_done_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    script = {
        **_script(["arch"]),
        BRANCH_REVIEWER: [_code_review(1)] * 5,
        REVIEW_CHECKER: [checks(BRANCH_REVIEWER, n, passed=False) for n in range(5)],
    }
    cause = "did not pass its meta-review in 5 iterations"
    _asked_and_asked_again(run, answers_in_a_terminal(script), cause)
    at = len(run.started)

    run.answer(1, "Drop the third point.\n")
    _goes_on(
        run,
        go_on,
        ("code", "code-check-5", *_CODE_FIX, "skeptic"),
        landed=_BEFORE_CODE,
        more=[_REPORTED],
        copies=_code_review(1).writes,
        answered=True,
        consumed="1",
        files={check_file(BRANCH_REVIEWER, n): FAIL_BODY for n in range(5)},
    )
    told = ["\nDrop the third point.\n" in each.prompt for each in run.started[at + 1 :]]
    assert told == [True, False, False, False, False]


@_both_ways
def test_a_blocker_is_asked_about_and_its_finding_done_as_a_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    script = _script(_STEPS[: _FIX_AT + 1])
    script[IMPLEMENTER].append(implements(_LEFT, outcome="blocker", blocker="Which log?"))
    _asked_and_asked_again(run, answers_in_a_terminal(script), "\nWhich log?\n")
    at = len(run.started)

    run.answer(1, "The shared log.\n")
    _goes_on(
        run,
        go_on,
        _STEPS[_FIX_AT:],
        landed=_BEFORE_FIX,
        more=[_REPORTED],
        copies={**_WRITES["code-1-app"], **_LEFT},
        answered=True,
        consumed="1",
    )
    told = ["\nThe shared log.\n" in each.prompt for each in run.started[at + 1 :]]
    assert told == [True, True, False]


@_both_ways
def test_a_workflow_change_is_asked_about_until_it_is_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    cause = (
        "workflow park point: state/code_reviews/feat_x_code_review/finding_1.md → "
        "### Workflow change (applied by hand) is not on the branch tip"
    )
    waits = implements(outcome="blocker", blocker=cause)
    script = {**_script(_STEPS[:_FIX_AT]), IMPLEMENTER: [waits]}
    _asked_and_asked_again(run, answers_in_a_terminal(script), cause)
    # Answered with the change not there.
    run.answer(1, "It is pushed.\n")
    _asked_and_asked_again(run, answers_in_a_terminal({IMPLEMENTER: [waits]}), cause, n=2)

    run.write(_WORKFLOW, "on: push\n")
    commit(run.copy, [run.copy / _WORKFLOW], "ci: Add the job")
    run.answer(2, "It is pushed now.\n")
    left = _STEPS[_FIX_AT:]
    lands = implements(outcome="park_point_landed", cause="0a1b2c3 ci: Add the job")
    _goes_on(
        run,
        go_on,
        left,
        landed=_BEFORE_FIX,
        more=[_REPORTED, _SCREENED, _Landed("ci: Add the job", (_WORKFLOW,))],
        answered=True,
        consumed="1 2",
        script={
            **_script(left),
            IMPLEMENTER: [lands, implements(_WRITES["code-1-general"])],
        },
        fix=replace(_FIXED, files=("code.txt", review_index(BRANCH_REVIEWER))),
        work={_WORKFLOW: "on: push\n", "base.txt": "base\n", "code.txt": "code\n"},
    )


_at_either_commit: Final = pytest.mark.parametrize(
    "last", ["code-check-1", "code-1-general"], ids=["review", "fix"]
)


@_both_ways
@_at_either_commit
def test_a_refused_commit_is_made_once_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, last: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    up_to = _STEPS.index(last) + 1
    script = answers_in_a_terminal(_script(_STEPS[:up_to]))
    cause = "this commit is refused"
    _asked_and_asked_again(run, script, cause, while_out={up_to: run.refuse_commits})

    run.refuse_commits(False)
    run.answer(1, "Try again.\n")
    # What the agents left is committed as it is, so none of them goes out again.
    _goes_on(
        run,
        go_on,
        _STEPS[up_to:],
        landed=_landed_before(last),
        # A headless drive names no answer about a failed call as used.
        answered=True,
    )


@_both_ways
@_at_either_commit
def test_a_held_push_is_asked_about_until_it_goes_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, last: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    up_to = _STEPS.index(last) + 1
    script = answers_in_a_terminal(_script(_STEPS[:up_to]))
    _asked_and_asked_again(run, script, _WORKFLOW, while_out={up_to: run.hold_pushes})
    # Answered with nothing pushed.
    run.answer(1, "It is pushed.\n")
    _asked_and_asked_again(run, answers_in_a_terminal({}), _WORKFLOW, n=2)

    run.hold_pushes(False)
    run.answer(2, "It is pushed now.\n")
    _goes_on(
        run,
        go_on,
        _STEPS[up_to:],
        landed=_BEFORE_FIX if last == "code-check-1" else _BEFORE_FIX + 1,
        more=[_REPORTED, _SCREENED],
        answered=True,
        consumed="2",
    )


# --- a run whose reviews are finished -------------------------------------------------------------


def test_a_finished_run_started_again_leaves_a_later_steps_files_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = TaskPlanningRun(tmp_path, monkeypatch, closes=True)
    # The later step is a gate round, which still runs. With no UI-test plan the run ticks `E`.
    run.commit_implementation({"base.txt": "base\n"}, tests_open=True)
    run.gates(runs_on())
    drive_session(run, "task", answers_in_a_terminal(_script(_STEPS)), cut=WaitCut(1))
    later = {
        "code.txt": "a gate's fix, half done\n",
        "gate.txt": "a new file of it\n",
        "state/test_fix_plans/feat_x_test_fix_plan.md": "# Test fixes\n",
        review_index(BRANCH_REVIEWER): run.read(review_index(BRANCH_REVIEWER)) + "\nA note.\n",
    }
    for relative, text in later.items():
        run.write(relative, text)
    files, started = _files(run), len(run.started)

    action = drive_session(run, "task", {}, cut=WaitCut(1))

    assert action.waiting_for == "task_round_1 is still running", action
    # The run's own record of whose each change is, which now names the later files too.
    record = "state/.flow_walker_state/task_files/feat_x.json"
    before, now = json.loads(files[record])["users"], json.loads(run.read(record))["users"]
    assert set(now) - set(before) == set(later)
    assert {**_files(run), record: files[record]} == files
    assert len(run.started) == started
    assert _landed(run) == [*_commits(), _flip("E")]
    assert run.starts() == ["task_round_1"]
