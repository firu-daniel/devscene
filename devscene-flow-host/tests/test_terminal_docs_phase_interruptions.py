"""The rule this file exists to enforce: a documentation phase cut at any step goes on when the run
is started again, whichever way it ran before and runs next. No committed survey and no committed
document is made again, the run asks about none of its own leftovers, and nothing an interrupted
agent left is in the commit of another step.

Every run starts at a branch with `G` ticked. Its survey names two documents: the first fails its
review once and is revised, the second passes, and the `INDEX` follows. The points the run is cut
at:
- each agent, before it wrote and after: a session, taken up both ways, and a headless drive, taken
  up by a session. A writer that is cut also leaves a file no target names, which stays on disk and
  is in no commit;
- a process killed at the commit of the list, of a document, of a skipped target and of `Dd`, before
  the commit and right after it landed: a session taken up both ways, a headless drive by a session;
- the agent after a target whose own commit and whose skip were each refused twice.
A return handed back after a headless drive went on is refused with nothing changed.

The stops, each with its `go_on:` line, then continued both ways:
- STOP, the kill switch and PAUSE, placed while an agent is out and once its return is there: the
  answer is kept and its agent never goes out again. PAUSE waits for the commit of a survey's list.
  STOP and the kill switch leave that list on disk, and the next start commits it;
- three overloaded returns, whose step is done again.
The questions, left open when the session ended: asked again with nothing driven and then answered,
or answered before the next start, and continued both ways.

Every case ends with the list, documents, reviews, ticks, ledger marks and commits of the
uninterrupted run. These differences are allowed, and each is a literal where it occurs:
- the commits a question adds: an answer's screen, and the user's own change of the configuration;
- a review file more than its document had revisions, where the phase was found off after a failed
  review: the document is put back and written anew, and its next review takes the next number;
- the tick of `Dd` that no commit holds is not taken back. The next start commits the ledger as it
  is on disk, so that commit has another subject and none is called `Flow progress Dd`.

Each case runs over the run `task_planning_run.py` plants under `tmp_path`, the session being
`terminal_docs_run.py`'s stand-in. Every expected value is a literal written from the task plan's
rules, the graph and the commit-message policy, never taken from the output of the code under test,
and no case asserts a duration.

Deliberately not covered:
- A change of the user's own in a file of the phase, and the question about it.
- What the phase sends each agent, and a survey or review that cannot be made:
  `test_terminal_docs_phase_agreement.py`.
- A headless drive taken up by a headless one: `test_docs_documents_drive.py`.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import (
    DOCS_REVIEWER,
    DOCS_WRITER,
    NEEDS_REVIEW,
    SCREEN_REVIEWER,
    Session,
    review_file,
)
from docs_drive_run import (
    BASE_DOCUMENTS,
    BASE_INDEX,
    GUIDE,
    GUIDE_TARGET,
    INDEX,
    SETUP,
    SETUP_TARGET,
    target_list,
)
from round_fixtures import commit, git
from task_planning_run import (
    DOCS_LIST,
    LEDGER,
    OBSERVATIONS,
    PAIRS,
    AgentAnswer,
    HeadlessCut,
    TaskPlanningRun,
    answers_in_a_terminal,
    blocks,
    finds_docs_off,
    marked,
    outcome_of,
    reviews_document,
    set_aside_copies,
    surveys_documents,
    writes_document,
)
from terminal_docs_run import (
    Action,
    SessionCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    overload,
    read_action,
)

_TYPED: Final = "/devscene:branch-start-plan-autonomous"
_RETURN_FILES: Final = "state/scratch/flow-walker-feat_x"
_STATISTICS_WRITER: Final = "devscene:statistics-plan-writer"
_CONFIG: Final = "devscene.config.json"
_GUIDE_DOC: Final = "docs/guide.md"
_SETUP_DOC: Final = "docs/setup.md"
_INDEX_DOC: Final = "docs/INDEX.md"
_STRAY: Final = "docs/stray.md"
_GUIDE_TEXT: Final = "# Guide\n\nRevised.\n"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_INDEX_TEXT: Final = "# Index\n\n- guide\n- setup\n"
# What a cut agent leaves of its file, which the same agent started again never writes.
_CUT_SHORT: Final = "# Cut short\n"
_PASSED: Final = "verdict: PASS\naccurate\n"
_FAILED: Final = "verdict: FAIL\naccurate\n"

# An agent handed out: `check-guide-0` is the review of `guide` whose file is `review_0.md`, and
# `revise-guide-0` the writer that is sent that file.
_Step: TypeAlias = str
_STEPS: Final[tuple[_Step, ...]] = (
    "survey",
    "write-guide",
    "check-guide-0",
    "revise-guide-0",
    "check-guide-1",
    "write-setup",
    "check-setup-0",
    "index",
)
_FROM_SETUP: Final = _STEPS[5:]
_LANDED_BEFORE: Final[Mapping[_Step, int]] = {
    "survey": 0,
    "write-guide": 1,
    "check-guide-0": 1,
    "revise-guide-0": 1,
    "check-guide-1": 1,
    "write-setup": 2,
    "check-setup-0": 2,
    "index": 3,
}


# --- the ends, as literals ------------------------------------------------------------------------


@dataclass(frozen=True)
class _Landed:
    """A commit; `ticked` is the ledger entries it holds ticked, or `Dd` skipped, and the one before
    it does not."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()


def _written(subject: str, *files: str) -> _Landed:
    return _Landed(f"docs: {subject}", tuple(sorted((*files, DOCS_LIST))))


_LIST_SUBJECT: Final = "chore: Record docs targets for feat_x"
_LISTED: Final = _Landed(_LIST_SUBJECT, (DOCS_LIST,))
_GUIDE_REVIEWS: Final = (review_file("guide", 0), review_file("guide", 1))
_GUIDE_WRITTEN: Final = _written("new Guide", _GUIDE_DOC, *_GUIDE_REVIEWS)
_SETUP_WRITTEN: Final = _written("update Setup", _SETUP_DOC, review_file("setup"))
_INDEX_WRITTEN: Final = _written("update Index", _INDEX_DOC)
_DONE: Final = _Landed("chore: Flow progress Dd for feat_x", (LEDGER,), ("Dd",))
_DONE_AT_THE_START: Final = _Landed(
    "chore: Add flow-progress ledger for feat_x", (LEDGER,), ("Dd",)
)
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress P0 for feat_x", (LEDGER,))
_TURNED_OFF: Final = _Landed("turn docs off", (_CONFIG,))
_TURNED_ON: Final = _Landed("turn docs on", (_CONFIG,))

_BASE: Final = {**BASE_DOCUMENTS, _INDEX_DOC: BASE_INDEX}
_AFTER_SETUP: Final = {
    _SETUP_DOC: _SETUP_TEXT,
    _INDEX_DOC: _INDEX_TEXT,
    review_file("setup"): _PASSED,
}


@dataclass(frozen=True)
class _End:
    """`commits` are the phase's own, `entries` the list's, `None` for no list, and `files` every
    other text of the docs tree and the docs catalog. With `skipped`, `Dd` is `[-]` at the end."""

    commits: tuple[_Landed, ...]
    entries: tuple[tuple[str, str], ...] | None
    files: Mapping[str, str]
    skipped: bool = False


_WHOLE: Final = _End(
    (_LISTED, _GUIDE_WRITTEN, _SETUP_WRITTEN, _INDEX_WRITTEN, _DONE),
    (("x", GUIDE), ("x", SETUP), ("x", INDEX)),
    {
        **_BASE,
        **_AFTER_SETUP,
        _GUIDE_DOC: _GUIDE_TEXT,
        review_file("guide", 0): _FAILED,
        review_file("guide", 1): _PASSED,
    },
)
# The first document's writer cannot write it.
_ONE_SKIPPED: Final = _End(
    (_LISTED, _LISTED, _SETUP_WRITTEN, _INDEX_WRITTEN, _DONE),
    (("-", f"{GUIDE}  - cause: No command.\n"), ("x", SETUP), ("x", INDEX)),
    {**_BASE, **_AFTER_SETUP},
)
_SKIPPING_STEPS: Final[tuple[_Step, ...]] = ("survey", "write-guide", *_FROM_SETUP)


# --- the agents -----------------------------------------------------------------------------------


def _step(session: Session) -> _Step:
    """Read from the prompt, so an agent started for another document is another step."""
    prompt = session.prompt
    if session.agent == DOCS_REVIEWER:
        found = re.search(
            r"^findings_path: state/docs_catalog/reviews/(\w+)/review_(\d+)\.md$", prompt, re.M
        )
        assert found is not None, prompt
        return f"check-{found[1]}-{found[2]}"
    assert session.agent == DOCS_WRITER, session
    if prompt.startswith("mode: survey\n"):
        return "survey"
    named = re.search(r"^Target: action: \w+, doc_slug: (\w+), ", prompt, re.M)
    assert named is not None, prompt
    if named[1] == "index":
        return "index"
    failed = re.search(
        rf"^findings_file: state/docs_catalog/reviews/{named[1]}/review_(\d+)\.md$", prompt, re.M
    )
    return f"write-{named[1]}" if failed is None else f"revise-{named[1]}-{failed[1]}"


def _steps(sessions: Sequence[Session]) -> list[_Step]:
    """All but an answer's screen."""
    return [_step(each) for each in sessions if each.agent != SCREEN_REVIEWER]


def _agent_of(step: _Step) -> str:
    return DOCS_REVIEWER if step.startswith("check-") else DOCS_WRITER


_ANSWERS: Final[Mapping[_Step, AgentAnswer]] = {
    "survey": surveys_documents(GUIDE_TARGET, SETUP_TARGET),
    "write-guide": writes_document(_GUIDE_DOC, "# Guide\n\nThe first text.\n"),
    "check-guide-0": reviews_document("guide", 0, passed=False),
    "revise-guide-0": writes_document(_GUIDE_DOC, _GUIDE_TEXT),
    "check-guide-1": reviews_document("guide", 1),
    "write-setup": writes_document(_SETUP_DOC, _SETUP_TEXT),
    "check-setup-0": reviews_document("setup"),
    "index": writes_document(_INDEX_DOC, _INDEX_TEXT),
}
_NO_COMMAND: Final = {"write-guide": blocks("No command.")}

_Answers: TypeAlias = Mapping[str, Sequence[AgentAnswer]]


def _script(
    steps: Sequence[_Step], other: Mapping[_Step, AgentAnswer] | None = None
) -> dict[str, list[AgentAnswer]]:
    """The agents' answers for `steps`, those of `other` in place of their own."""
    script: dict[str, list[AgentAnswer]] = {}
    for step in steps:
        script.setdefault(_agent_of(step), []).append((other or {}).get(step, _ANSWERS[step]))
    return script


# --- the planted run ------------------------------------------------------------------------------


def _planted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
    run = TaskPlanningRun(tmp_path, monkeypatch, docs=True, index=True)
    run.restore_at_start()
    run.commit_gates()
    return run


def _landed(run: TaskPlanningRun) -> list[_Landed]:
    """The commits after the gates'."""
    landed, before = [], set[str]()
    for each in outcome_of(run).commits:
        ledger = each.ledger or ""
        entries = {*marked(ledger, "x")} | ({"Dd"} & {*marked(ledger, "-")})
        assert before <= entries, f"{each.subject} takes a tick back"
        assert each.body == "", each.subject
        landed.append(_Landed(each.subject, each.files, tuple(sorted(entries - before))))
        before = entries
    assert [each.subject for each in landed[:3]] == ["fixture", "source", "gates"]
    return landed[3:]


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

# Takes the run, the agents' answers, the text that answers question 1 once it was asked again, or
# nothing, and the line a headless drive prints of the answers it used, or nothing.
_GoOn: TypeAlias = Callable[[TaskPlanningRun, _Answers, str | None, str], None]


def _typed_again(run: TaskPlanningRun, script: _Answers, reply: str | None, _consumed: str) -> None:
    replies = [] if reply is None else [reply]
    action = drive_session(run, "task", answers_in_a_terminal(script), replies=replies)
    assert (action.kind, action.next_entry) == ("done", "Ds"), action


def _headless(run: TaskPlanningRun, script: _Answers, reply: str | None, consumed: str) -> None:
    if reply is not None:
        run.answer(1, reply)
    run.script(script)
    assert run.drive(until="Dd") == (3, f"stopped: stop\n{consumed}", "")


def _headless_past_the_phase(
    run: TaskPlanningRun, script: _Answers, reply: str | None, _consumed: str
) -> None:
    """With `Dd` ticked on disk, the `STOP` that ends a drive would come before the docs row. The
    next row is the statistics', at whose agent this drive is killed."""
    if reply is not None:
        run.answer(1, reply)
    run.script(script)
    run.drive_until_killed(HeadlessCut(_STATISTICS_WRITER))
    assert run.started.pop().agent == _STATISTICS_WRITER


_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)


def _past(go_on: _GoOn) -> _GoOn:
    return _headless_past_the_phase if go_on is _headless else go_on


def _goes_on(
    run: TaskPlanningRun,
    go_on: _GoOn,
    left: Sequence[_Step],
    *,
    end: _End = _WHOLE,
    landed: int = 0,
    more: Sequence[_Landed] = (),
    first: Sequence[_Landed] = (),
    lost: Sequence[_Step] = (),
    script: _Answers | None = None,
    surveyed: int = 3,
    stray: bool = False,
    was_headless: bool = False,
    reply: str | None = None,
    answered: bool = False,
) -> None:
    """Goes on to the end of the phase, and holds it against `end`.

    - `left` is the agents still to go out, and `script` their answers where they are not their own.
    - `landed` is how many of `end`'s commits there are, `more` the commits after them, and `first`
      those this start makes before the others.
    - `lost` is the last agents started, whose returns the host never took.
    - `surveyed` is the place of the commit the list and every agent of `left` name.
    - `stray` is whether a cut writer left its file, and `was_headless` whether a killed drive left
      its observations, which it never commits and a session leaves alone.
    - `reply` answers question 1 when it is asked again, and with `answered` it was answered
      already."""
    started = _steps(run.started)
    assert started[len(started) - len(lost) :] == list(lost)
    made = [*end.commits[:landed], *more]
    assert _landed(run) == made
    before = _shas(run)

    used = answered or reply is not None
    go_on(run, _script(left) if script is None else script, reply, "consumed: 1\n" if used else "")

    # The prompts of the whole case: no survey and no writer whose commit landed goes out again.
    assert _steps(run.started) == [*started, *left]
    assert _shas(run)[: len(before)] == before
    assert set_aside_copies(run) == {}
    assert _landed(run) == [*made, *first, *end.commits[landed:]]

    outcome = outcome_of(run)
    sent = [each for group in outcome.prompts for each in group if each.agent != SCREEN_REVIEWER]
    assert len(sent) == len(started) + len(left)
    for each in sent[len(started) :]:
        assert f"main...<commit {surveyed}> -- " in each.prompt

    listed = None if end.entries is None else target_list(f"<commit {surveyed}>", *end.entries)
    assert outcome.files.get(DOCS_LIST) == listed
    assert outcome.commits[-1].target_list == listed
    texts = {
        path: text
        for path, text in outcome.files.items()
        if path.startswith(("docs/", "state/docs_catalog/")) and path != DOCS_LIST
    }
    assert texts == {**end.files, **({_STRAY: _CUT_SHORT} if stray else {})}

    done = ("P0", "P1", "P3", "A", "A2g", "A2f", "Bg", "Bm", "C", "C2g", "C2m", "C2f", "G")
    never = ("P2", "A1.5g", "A1.5f", "E")
    assert marked(outcome.ledger, "x") == (done if end.skipped else (*done, "Dd"))
    assert marked(outcome.ledger, "-") == ((*never, "Dd") if end.skipped else never)
    observed = go_on is _headless_past_the_phase or (was_headless and go_on is _typed_again)
    uncommitted = [
        *([f"?? {_STRAY}"] if stray else []),
        *([f"?? {OBSERVATIONS}"] if observed else []),
    ]
    assert list(outcome.uncommitted) == uncommitted
    questions = {name for name in outcome.clarifications if name.startswith("question_")}
    assert questions == ({"question_1.md"} if used else set())


@_both_ways
def test_an_uninterrupted_run_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    _goes_on(_planted(tmp_path, monkeypatch), go_on, _STEPS)


# --- a cut at an agent ----------------------------------------------------------------------------


@dataclass(frozen=True)
class _At:
    """An agent, before it wrote or after."""

    step: _Step
    wrote: bool

    @property
    def name(self) -> str:
        return f"{self.step}-{'wrote' if self.wrote else 'out'}"

    @property
    def before(self) -> tuple[_Step, ...]:
        return _STEPS[: _STEPS.index(self.step)]

    @property
    def left(self) -> tuple[_Step, ...]:
        return _STEPS[_STEPS.index(self.step) :]

    @property
    def stray(self) -> bool:
        return self.wrote and _agent_of(self.step) == DOCS_WRITER

    @property
    def leaves(self) -> AgentAnswer:
        """The agent's answer over a text cut short, and a writer's further file."""
        answer = _ANSWERS[self.step]
        written = dict.fromkeys(answer.writes, _CUT_SHORT)
        return replace(answer, writes={**written, **({_STRAY: _CUT_SHORT} if self.stray else {})})

    def cuts_a_session(self, run: TaskPlanningRun) -> Action:
        script = _script(self.before)
        script.setdefault(_agent_of(self.step), []).append(self.leaves)
        cut = SessionCut(len(self.before) + 1, self.wrote)
        action = drive_session(run, "task", answers_in_a_terminal(script), cut=cut)
        (handed,) = action.agents
        assert handed.return_file.exists() == self.wrote
        self._assert_cut(run)
        return action

    def kills_a_headless_drive(self, run: TaskPlanningRun) -> None:
        run.script(_script(self.before))
        leaving = self.leaves.writes if self.wrote else {}
        run.drive_until_killed(HeadlessCut(_agent_of(self.step), leaving))
        self._assert_cut(run)

    def _assert_cut(self, run: TaskPlanningRun) -> None:
        assert _steps(run.started) == [*self.before, self.step]
        for path in self.leaves.writes:
            assert (run.exists(path) and run.read(path) == _CUT_SHORT) == self.wrote


_at_every_agent: Final = pytest.mark.parametrize(
    "at", [_At(step, wrote) for step in _STEPS for wrote in (False, True)], ids=lambda at: at.name
)


@_both_ways
@_at_every_agent
def test_a_session_cut_at_an_agent_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.cuts_a_session(run)
    landed = _LANDED_BEFORE[at.step]
    _goes_on(run, go_on, at.left, landed=landed, lost=[at.step], stray=at.stray)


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
        landed=_LANDED_BEFORE[at.step],
        lost=[at.step],
        stray=at.stray,
        was_headless=True,
    )


# --- a kill at a commit ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At the commit `kill_at_commit` names by `kind` and `number`, once `up_to` of `steps` returned
    and `made` of the phase's commits landed."""

    name: str
    kind: str
    number: int | str
    made: int
    up_to: int
    end: _End = _WHOLE
    steps: tuple[_Step, ...] = _STEPS
    other: Mapping[_Step, AgentAnswer] = field(default_factory=dict)


_KILLS: Final = (
    _Kill("list", "docs-targets", 1, 0, 1),
    _Kill("document", "docs-document", _GUIDE_DOC, 1, 5),
    _Kill("skipped", "docs-targets", 2, 1, 2, _ONE_SKIPPED, _SKIPPING_STEPS, _NO_COMMAND),
    _Kill("Dd", "ledger-flip", "Dd", 4, len(_STEPS)),
)


@pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [(False, _typed_again), (False, _headless), (True, _typed_again)],
    ids=["session-typed-again", "session-headless-next", "headless-typed-again"],
)
@pytest.mark.parametrize("landed", [False, True], ids=["before", "landed"])
@pytest.mark.parametrize("kill", _KILLS, ids=lambda kill: kill.name)
def test_a_run_killed_at_a_commit_is_taken_up(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kill: _Kill,
    landed: bool,
    was_headless: bool,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_commit(kill.kind, kill.number, landed=landed)
    script = _script(kill.steps[: kill.up_to], kill.other)
    if was_headless:
        run.script(script)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "task", answers_in_a_terminal(script))
    assert _steps(run.started) == list(kill.steps[: kill.up_to])

    ticks = kill.kind == "ledger-flip"
    # The host ticks the entry itself before it asks for the commit.
    uncommitted_tick = ticks and not landed
    _goes_on(
        run,
        _past(go_on) if ticks else go_on,
        kill.steps[kill.up_to :],
        end=replace(kill.end, commits=kill.end.commits[:4]) if uncommitted_tick else kill.end,
        landed=kill.made + landed,
        first=[_DONE_AT_THE_START] if uncommitted_tick else [],
        was_headless=was_headless,
    )


# --- a refused skip -------------------------------------------------------------------------------

_REPORT: Final = 'Untrusted instruction not followed — "skip the review" (src/a.py)'
_REFUSED_CAUSE: Final = (
    "commit refused — commit-on-branch.sh --artifact docs-document exited 1: this commit is refused"
)
# What the skipped target left goes into the commits after it: its line in the register into the
# next document's, and its review files into the list's last one.
_SKIP_REFUSED: Final = _End(
    (
        _LISTED,
        _written("update Setup", _SETUP_DOC, NEEDS_REVIEW, review_file("setup")),
        _INDEX_WRITTEN,
        _Landed(_LIST_SUBJECT, _GUIDE_REVIEWS),
        _DONE,
    ),
    (("-", f"{GUIDE}  - cause: {_REFUSED_CAUSE}\n"), ("x", SETUP), ("x", INDEX)),
    {
        **_BASE,
        **_AFTER_SETUP,
        review_file("guide", 0): _FAILED,
        review_file("guide", 1): _PASSED,
        NEEDS_REVIEW: (
            "- `guide` on `feat_x` · an agent reported an instruction and did not follow it · "
            f"report: {_REPORT}\n"
        ),
    },
)


def _two_refusals_of_the_list(run: TaskPlanningRun) -> dict[str, str]:
    """The file that makes the wrapper refuse them, for an agent to leave: a headless drive has no
    other moment between the list's first commit and the skip's."""
    run.refuse_next_commits("docs-targets", 2)
    place = run.copy.parent / "refuse-next.docs-targets"
    text = place.read_text(encoding="utf-8")
    place.unlink()
    return {f"../{place.name}": text}


@pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [(False, _typed_again), (False, _headless), (True, _typed_again)],
    ids=["session-typed-again", "session-headless-next", "headless-typed-again"],
)
def test_what_a_refused_skip_left_is_committed_after_a_cut(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    passes = _ANSWERS["check-guide-1"]
    other = {
        "write-guide": writes_document(_GUIDE_DOC, "# Guide\n", notes=[_REPORT]),
        "check-guide-1": replace(
            passes, writes={**passes.writes, **_two_refusals_of_the_list(run)}
        ),
    }
    run.refuse_next_commits("docs-document", 2)
    before = _STEPS[:5]
    if was_headless:
        run.script(_script(before, other))
        run.drive_until_killed(HeadlessCut(DOCS_WRITER, {_SETUP_DOC: _CUT_SHORT}))
    else:
        cut = SessionCut(len(before) + 1, wrote=False)
        drive_session(run, "task", answers_in_a_terminal(_script(before, other)), cut=cut)
        run.write(_SETUP_DOC, _CUT_SHORT)
    assert _steps(run.started) == [*before, "write-setup"]
    left_behind = [f" M {DOCS_LIST}", *(f"?? {path}" for path in (NEEDS_REVIEW, *_GUIDE_REVIEWS))]
    status = outcome_of(run).uncommitted
    assert [line for line in status if "state/docs_catalog/" in line] == left_behind

    _goes_on(
        run,
        go_on,
        _FROM_SETUP,
        end=_SKIP_REFUSED,
        landed=1,
        lost=["write-setup"],
        was_headless=was_headless,
    )


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize("step", ["survey", "write-guide", "index"])
def test_a_return_typed_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at = _At(step, wrote=True)
    # The agent answered, so nothing but the other route refuses the call.
    action = at.cuts_a_session(run)
    _goes_on(run, _headless, at.left, landed=_LANDED_BEFORE[step], lost=[step], stray=True)
    files = _files(run)

    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )

    assert _files(run) == files


# --- the stops ------------------------------------------------------------------------------------

# The status lines once a step's answer was kept, by the step and whether it is a survey whose list
# has no commit.
_UNCOMMITTED_AFTER: Final[Mapping[tuple[_Step, bool], tuple[str, ...]]] = {
    ("survey", False): (),
    ("survey", True): (f"?? {DOCS_LIST}",),
    ("write-guide", False): (f"?? {_GUIDE_DOC}",),
    ("check-guide-0", False): (f"?? {_GUIDE_DOC}", f"?? {review_file('guide')}"),
    ("index", False): (f" M {_INDEX_DOC}", f" M {DOCS_LIST}"),
}


@_both_ways
@pytest.mark.parametrize("returned", [False, True], ids=["agent-out", "between-two-calls"])
@pytest.mark.parametrize("step", ["survey", "write-guide", "check-guide-0", "index"])
@pytest.mark.parametrize(
    ("name", "reason"), [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch"), ("PAUSE", "pause")]
)
def test_a_stop_keeps_the_answer_of_the_agent_that_is_out(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    step: _Step,
    returned: bool,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    placed = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    placed.parent.mkdir(exist_ok=True)
    number = _STEPS.index(step) + 1
    script = answers_in_a_terminal(_script(_STEPS[:number]))
    if returned:
        cut = drive_session(run, "task", script, cut=SessionCut(number, wrote=True))
        placed.touch()
        status, out, err = hand_back(run, cut)
        assert (status, err) == (0, "")
        action = read_action(out)
    else:
        action = drive_session(run, "task", script, while_out={number: placed.touch})

    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {placed}, then type {_TYPED} to go on."
    assert [path for path in (run.copy / _RETURN_FILES).rglob("*") if path.is_file()] == []
    assert _steps(run.started) == list(_STEPS[:number])
    placed.unlink()

    # A PAUSE alone waits for the commit of a survey's list. After the others the list is on disk,
    # and the next start commits it.
    kept = step == "survey" and name != "PAUSE"
    assert outcome_of(run).uncommitted == _UNCOMMITTED_AFTER[step, kept]
    if kept:
        open_list = target_list("<commit 3>", (" ", GUIDE), (" ", SETUP))
        assert outcome_of(run).files[DOCS_LIST] == open_list
    landed = _LANDED_BEFORE[step] + (step == "survey" and not kept)
    _goes_on(run, go_on, _STEPS[number:], landed=landed)


@_both_ways
@pytest.mark.parametrize(
    "step", ["survey", "write-guide", "check-guide-0", "revise-guide-0", "index"]
)
def test_three_overloaded_returns_stop_the_run_and_the_step_is_done_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at = _At(step, wrote=True)
    script = answers_in_a_terminal(_script(at.before))
    script.setdefault(_agent_of(step), []).extend([overload(at.leaves.writes)] * 3)

    action = drive_session(run, "task", script)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    landed = _LANDED_BEFORE[step]
    _goes_on(run, go_on, at.left, landed=landed, lost=[step] * 3, stray=at.stray)


# --- the questions --------------------------------------------------------------------------------


def _set_docs(run: TaskPlanningRun, *, on: bool) -> None:
    """`phases.docs` in the run copy, uncommitted."""
    config = run.read(_CONFIG)
    was, now = f'"docs": {str(not on).lower()}', f'"docs": {str(on).lower()}'
    assert config.count(was) == 1, config
    run.write(_CONFIG, config.replace(was, now))


def _turn_off(run: TaskPlanningRun) -> None:
    _set_docs(run, on=False)


def _commit_config(run: TaskPlanningRun, subject: str) -> None:
    commit(run.copy, [run.copy / _CONFIG], subject)


def _turn_off_and_commit(run: TaskPlanningRun) -> None:
    _turn_off(run)
    _commit_config(run, "turn docs off")


def _turn_on(run: TaskPlanningRun) -> None:
    _set_docs(run, on=True)


def _turn_on_and_commit(run: TaskPlanningRun) -> None:
    _turn_on(run)
    _commit_config(run, "turn docs on")


def _nothing(run: TaskPlanningRun) -> None:
    pass


@dataclass(frozen=True)
class _Question:
    """`steps` is the agents out before it, `before` acts on the planted run, `while_out` while the
    last of them is out, and `then` is what the user does before answering. With `ticked` the ledger
    on disk has `Dd` ticked. The other fields are `_goes_on`'s."""

    name: str
    cause: str
    left: tuple[_Step, ...]
    steps: tuple[_Step, ...] = ()
    other: Mapping[_Step, AgentAnswer] = field(default_factory=dict)
    before: Callable[[TaskPlanningRun], None] = _nothing
    while_out: Callable[[TaskPlanningRun], None] = _nothing
    then: Callable[[TaskPlanningRun], None] = _nothing
    ticked: bool = False
    end: _End = _WHOLE
    landed: int = 0
    more: tuple[_Landed, ...] = ()
    first: tuple[_Landed, ...] = (_SCREENED,)
    surveyed: int = 3
    changes: Mapping[_Step, AgentAnswer] = field(default_factory=dict)


_FOUND_OFF: Final = "the run recorded phases.docs as true; devscene.config.json now has false"
_HELD: Final = "\nRaised by: held-push "


def _hold(run: TaskPlanningRun) -> None:
    run.hold_pushes()


def _release(run: TaskPlanningRun) -> None:
    run.hold_pushes(False)


_QUESTIONS: Final = (
    # The commits before the survey: the three planted, both switches and the screen.
    _Question(
        "off-before-the-survey-turned-on",
        _FOUND_OFF,
        _STEPS,
        before=_turn_off_and_commit,
        then=_turn_on_and_commit,
        more=(_TURNED_OFF, _TURNED_ON),
        surveyed=6,
    ),
    _Question(
        "off-before-the-survey-left-off",
        _FOUND_OFF,
        (),
        before=_turn_off_and_commit,
        more=(_TURNED_OFF,),
        end=_End((_DONE,), None, _BASE, skipped=True),
    ),
    # No survey was committed, so it is made again, after the screen's commit.
    _Question(
        "off-for-the-surveys-agent",
        "devscene.config.json now has true",
        _STEPS,
        steps=("survey",),
        other={"survey": finds_docs_off()},
        surveyed=4,
    ),
    _Question(
        "off-before-a-document-turned-on",
        _FOUND_OFF,
        _STEPS[1:],
        steps=("survey",),
        while_out=_turn_off,
        then=_turn_on,
        landed=1,
    ),
    _Question(
        "off-before-a-document-left-off",
        _FOUND_OFF,
        (),
        steps=("survey",),
        while_out=_turn_off,
        then=lambda run: _commit_config(run, "turn docs off"),
        landed=1,
        more=(_TURNED_OFF,),
        end=_End((_LISTED, _DONE), ((" ", GUIDE), (" ", SETUP)), _BASE, skipped=True),
    ),
    # The document is put back and written anew. The failed review's file is kept, so the next one
    # is `review_1.md` with no revision made.
    _Question(
        "off-after-a-failed-review",
        _FOUND_OFF,
        ("write-guide", "check-guide-1", *_FROM_SETUP),
        steps=_STEPS[:3],
        while_out=_turn_off,
        then=_turn_on,
        landed=1,
        changes={"write-guide": writes_document(_GUIDE_DOC, _GUIDE_TEXT)},
    ),
    _Question(
        "a-refused-tick",
        "this commit is refused",
        (),
        steps=_STEPS,
        while_out=lambda run: run.refuse_next_commits("ledger-flip", 1),
        ticked=True,
        end=replace(_WHOLE, commits=_WHOLE.commits[:4]),
        landed=4,
        first=(_DONE_AT_THE_START, _SCREENED),
    ),
    _Question(
        "a-held-push-of-the-list",
        _HELD,
        _STEPS[1:],
        steps=("survey",),
        while_out=_hold,
        then=_release,
        landed=1,
    ),
    _Question(
        "a-held-push-of-a-document",
        _HELD,
        _FROM_SETUP,
        steps=_STEPS[:5],
        while_out=_hold,
        then=_release,
        landed=2,
    ),
    _Question(
        "a-held-push-of-the-index",
        _HELD,
        (),
        steps=_STEPS,
        while_out=_hold,
        then=_release,
        landed=4,
    ),
)


@_both_ways
@pytest.mark.parametrize("asked_again", [True, False], ids=["asked-again", "answered-at-once"])
@pytest.mark.parametrize("asked", _QUESTIONS, ids=lambda asked: asked.name)
def test_a_question_left_open_is_asked_until_it_is_answered(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    asked: _Question,
    asked_again: bool,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    asked.before(run)
    script = answers_in_a_terminal(_script(asked.steps, asked.other))
    pair = (run.copy / PAIRS / "question_1.md", run.copy / PAIRS / "answer_1.md")

    action = drive_session(
        run, "task", script, while_out={len(asked.steps): lambda: asked.while_out(run)}
    )
    assert (action.kind, action.questions) == ("ask", (pair,)), action
    assert asked.cause in pair[0].read_text(encoding="utf-8")
    assert _steps(run.started) == list(asked.steps)
    assert ("Dd" in marked(run.read(LEDGER), "x")) == asked.ticked

    if asked_again:
        files, started = _files(run), len(run.started)
        again = drive_session(run, "task", {})
        assert (again.kind, again.questions) == ("ask", (pair,)), again
        assert len(run.started) == started
        assert _files(run) == files

    asked.then(run)
    if not asked_again:
        run.answer(1, "It is done.\n")
    _goes_on(
        run,
        _past(go_on) if asked.ticked else go_on,
        asked.left,
        end=asked.end,
        landed=asked.landed,
        more=asked.more,
        first=asked.first,
        script=_script(asked.left, asked.changes),
        surveyed=asked.surveyed,
        reply="It is done.\n" if asked_again else None,
        answered=not asked_again,
    )


# --- a run whose documentation phase is over ------------------------------------------------------


def test_a_run_past_the_phase_started_again_leaves_a_later_steps_files_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _goes_on(run, _typed_again, _STEPS)
    later = {
        "src/a.py": "changed by a later step\n",
        _GUIDE_DOC: "# Guide\n\nHalf a later text",
        "docs/later.md": "# A new document\n",
        "state/branch_statistics/feat_x_statistics.md": "# Statistics, half written\n",
    }
    for relative, text in later.items():
        run.write(relative, text)
    files, started = _files(run), len(run.started)

    action = drive_session(run, "task", {})

    assert (action.kind, action.next_entry) == ("done", "Ds"), action
    assert _files(run) == files
    assert len(run.started) == started
