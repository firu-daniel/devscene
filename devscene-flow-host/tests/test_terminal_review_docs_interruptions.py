"""The rule this file exists to enforce: the documentation phase of a user-review round cut at any
step goes on when the round is started again, whichever way it ran before and runs next. No
committed survey and no committed document is made again, the round asks about none of its own
leftovers, and nothing an interrupted agent left is in the commit of another step.

Every round starts with `RG` ticked. Its survey names two documents: the first fails its review once
and is revised, the second passes, and the `INDEX` follows. The points the round is cut at:
- each agent, before it wrote and after: a session, taken up both ways, and a headless drive, taken
  up by a session. A writer that is cut also leaves a file no target names, which stays on disk and
  is in no commit;
- a process killed at the commit of the list, of a document, of a skipped target and of `R5d`,
  before the commit and right after it landed: a session taken up both ways, a headless drive by a
  session. The list's own is also cut where it holds a task run's section already;
- a process killed at the commit that skips `R5d`, once the answer about the switched-off phase was
  read: nothing is asked again.
A return handed back after a headless drive went on is refused with nothing changed.

The stops, each with its `go_on:` line, then continued both ways:
- STOP, the kill switch and PAUSE, placed while an agent is out and once its return is there: the
  answer is kept and its agent never goes out again. PAUSE waits for the commit of a survey's list.
  STOP and the kill switch leave that list on disk, and the next start commits it;
- three overloaded returns, whose step is done again.
The questions, left open when the session ended: asked again with nothing driven and then answered,
or answered before the next start, and continued both ways.

Every case ends with the list, documents, reviews, ticks, ledger marks and commits of the
uninterrupted round. These differences are allowed, and each is a literal where it occurs:
- the commits a question adds: an answer's screen, and the user's own change of the configuration;
- a review file more than its document had revisions, where the phase was found off after a failed
  review: the document is put back and written anew, and its next review takes the next number;
- a skipped target's mark whose own commit never landed: the round starts again at its check, which
  makes no commit of a mark alone, so the next document's commit holds it;
- a ledger that records the phase as off, when the commit that skips `R5d` never landed: the next
  start takes the mark back and commits that record by itself, before the entry is skipped again.
What a headless drive does otherwise than a session, asserted as it is today: the observations of a
killed drive stay uncommitted, and a session leaves them alone while `R5o` is open.

A drive of either route is ended by a `STOP` once `R5d` is committed. One that finds it committed is
not: a headless drive is killed at the statistics, and a session finds the statistics and the
observations resolved and ends at `next: R5c`.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules, the graph and the commit-message
policy, never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered:
- A change of the user's own in a file of the phase, and the question about it.
- What the phase sends each agent, and a survey or review that cannot be made:
  `test_terminal_review_docs_agreement.py`.
- A headless drive taken up by a headless one: `test_user_review_docs_interruptions.py`.
- A target whose own commit and whose skip were each refused twice:
  `test_terminal_docs_phase_interruptions.py`.
"""

import contextlib
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import (
    DOCS_REVIEWER,
    DOCS_WRITER,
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
    ROUND_1,
    SETUP,
    SETUP_TARGET,
    section_list,
    survey_section,
)
from fix_plan_drive_run import LEDGER, PAIRS, Cut
from review_docs_drive_run import PlantedSection
from round_fixtures import commit, git
from round_planning_run import RoundPlanningRun, outcome_of
from task_planning_run import (
    DOCS_LIST,
    OBSERVATIONS,
    STATISTICS,
    STATISTICS_WRITER,
    AgentAnswer,
    answers_in_a_terminal,
    blocks,
    finds_docs_off,
    marked,
    reviews_document,
    set_aside_copies,
    surveys_documents,
    writes_document,
    writes_no_statistics,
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

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_RETURN_FILES: Final = "state/scratch/flow-walker-feat_x"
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
    """A commit; `ticked` is the ledger entries it holds ticked, or `R5d` skipped, and the one
    before it does not."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()


def _written(subject: str, *files: str) -> _Landed:
    return _Landed(f"docs: {subject}", tuple(sorted((*files, DOCS_LIST))))


_LISTED: Final = _Landed("chore: Record docs targets for feat_x", (DOCS_LIST,))
_GUIDE_REVIEWS: Final = (review_file("guide", 0), review_file("guide", 1))
_GUIDE_WRITTEN: Final = _written("new Guide", _GUIDE_DOC, *_GUIDE_REVIEWS)
_SETUP_WRITTEN: Final = _written("update Setup", _SETUP_DOC, review_file("setup"))
_INDEX_WRITTEN: Final = _written("update Index", _INDEX_DOC)
_DONE: Final = _Landed("chore: Flow progress R5d for feat_x", (LEDGER,), ("R5d",))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress R0 for feat_x", (LEDGER,))
# `docs=false` in the ledger, with `R5d` open.
_RECORDED_OFF: Final = _Landed("chore: Add flow-progress ledger for feat_x", (LEDGER,))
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
    other text of the docs tree and the docs catalog. With `skipped`, `R5d` is `[-]` at the end."""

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
# The commit of that skip was cut short, so the next document's holds the mark.
_SKIP_CARRIED: Final = replace(_ONE_SKIPPED, commits=(_LISTED, *_ONE_SKIPPED.commits[2:]))
_SKIPPING_STEPS: Final[tuple[_Step, ...]] = ("survey", "write-guide", *_FROM_SETUP)
_LEFT_OFF: Final = _End((_DONE,), None, _BASE, skipped=True)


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


# --- the planted round ----------------------------------------------------------------------------

_OLDER: Final = ("x", "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n")


def _planted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, older: bool = False
) -> RoundPlanningRun:
    """With `older` a task run's section is in the list already."""
    run = RoundPlanningRun(tmp_path, monkeypatch, docs=True, index=True)
    run.restore_at_start()
    run.plant_gated(sections=[PlantedSection("task", (_OLDER,))] if older else [])
    return run


def _landed(run: RoundPlanningRun) -> list[_Landed]:
    """The commits after the planted ones. Those of a headless drive's observations are not among
    them."""
    landed, before = [], set[str]()
    for each in outcome_of(run).commits:
        ledger = each.ledger or ""
        entries = {*marked(ledger, "x")} | ({"R5d"} & {*marked(ledger, "-")})
        assert before <= entries, f"{each.subject} takes a tick back"
        assert each.body == "", each.subject
        landed.append(_Landed(each.subject, each.files, tuple(sorted(entries - before))))
        before = entries
    return [each for each in landed if each.subject != "fixture"]


def _shas(run: RoundPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _files(run: RoundPlanningRun) -> dict[str, bytes]:
    """Every file of the run copy outside `.git`, and `HEAD`."""
    files = {
        path.relative_to(run.copy).as_posix(): path.read_bytes()
        for path in run.copy.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(run.copy).parts
    }
    # `run` clears the terminal record, an aid no answer depends on, and takes its lock.
    record = "state/.flow_walker_state/terminal_runs/feat_x.json"
    for path in (record, f"{record}.lock"):
        files.pop(path, None)
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


def _is_over(run: RoundPlanningRun) -> bool:
    """Whether `HEAD` holds `R5d` resolved."""
    return "R5d" not in marked(git(run.copy, "show", f"HEAD:{LEDGER}"), " ")


# --- going on, and the end every case shares ------------------------------------------------------

# Takes the run, the agents' answers, the text that answers question 1 once it was asked again, or
# nothing, and the line a headless drive prints of the answers it used.
_GoOn: TypeAlias = Callable[[RoundPlanningRun, _Answers, str | None, str], None]


def _typed_again(
    run: RoundPlanningRun, script: _Answers, reply: str | None, _consumed: str
) -> None:
    replies = [] if reply is None else [reply]
    over = _is_over(run)
    if over:
        run.resolve_closing_steps()
    with contextlib.nullcontext() if over else run.stops_after("R5d"):
        action = drive_session(run, "user_review", answers_in_a_terminal(script), replies=replies)
    asked = [question.read_text(encoding="utf-8") for question, _ in action.questions]
    end = ("done", None, "R5c") if over else ("stopped", "stop", None)
    assert (action.kind, action.reason, action.next_entry) == end, "\n".join(asked)


def _headless(run: RoundPlanningRun, script: _Answers, reply: str | None, consumed: str) -> None:
    if reply is not None:
        run.answer(1, reply)
    if _is_over(run):
        assert not script
        _goes_past_the_phase(run)
        return
    run.script(script)
    assert run.drive_headless(until="R5d") == (3, f"stopped: stop\n{consumed}", "")


def _goes_past_the_phase(run: RoundPlanningRun) -> None:
    """Nothing stops a drive that finds `R5d` committed before the statistics, so it is killed once
    their writer is out, the first agent it starts. That session is taken out of `started`."""
    at = len(run.started)
    run.script({STATISTICS_WRITER: [writes_no_statistics("the drive is killed")]})
    run.drive_until_killed(Cut(STATISTICS_WRITER.partition(":")[2]))
    after = [each for each in run.started[at:] if each.agent != SCREEN_REVIEWER]
    assert [each.agent for each in after] == [STATISTICS_WRITER]
    run.started.remove(after[0])


_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)
_in_three_orders: Final = pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [(False, _typed_again), (False, _headless), (True, _typed_again)],
    ids=["session-typed-again", "session-headless-next", "headless-typed-again"],
)
_before_and_after: Final = pytest.mark.parametrize(
    "landed", [False, True], ids=["before", "landed"]
)


def _listed(surveyed: int, entries: Sequence[tuple[str, str]], *, older: bool) -> str:
    own = survey_section(ROUND_1, f"<commit {surveyed}>", *entries)
    return section_list(*([survey_section("task", "<commit 2>", _OLDER)] if older else []), own)


def _goes_on(
    run: RoundPlanningRun,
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
    older: bool = False,
    stray: bool = False,
    reply: str | None = None,
    answered: bool = False,
    killed_headless: bool = False,
) -> None:
    """Goes on to the end of the phase, and holds it against `end`.

    - `left` is the agents still to go out, and `script` their answers where they are not their own.
    - `landed` is how many of `end`'s commits there are, `more` the commits after them, and `first`
      those this start makes before the others.
    - `lost` is the last agents started, whose returns the host never took.
    - `surveyed` is the place of the commit the list and every agent of `left` name, and `older`
      whether a task run's section stands before the round's.
    - `stray` is whether a cut writer left its file.
    - `reply` answers question 1 when it is asked again, and with `answered` it was answered
      already.
    - `killed_headless` is whether a killed headless drive left its observations uncommitted."""
    started = _steps(run.started)
    assert started[len(started) - len(lost) :] == list(lost)
    made = [*end.commits[:landed], *more]
    assert _landed(run) == made
    before, was_over = _shas(run), _is_over(run)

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
    since = "<commit 2>..<commit 5> --not main -- " if older else f"main...<commit {surveyed}> -- "
    for each in sent[len(started) :]:
        assert since in each.prompt

    listed = None if end.entries is None else _listed(surveyed, end.entries, older=older)
    assert outcome.files.get(DOCS_LIST) == listed
    assert outcome.commits[-1].target_list == listed
    texts = {
        path: text
        for path, text in outcome.files.items()
        if path.startswith(("docs/", "state/docs_catalog/")) and path != DOCS_LIST
    }
    assert texts == {**end.files, **({_STRAY: _CUT_SHORT} if stray else {})}

    done = ("R0", "R1", "R2", "R3", "RG", *(() if end.skipped else ("R5d",)))
    closed = ("R5s", "R5o") if was_over and go_on is _typed_again else ()
    assert marked(outcome.ledger, "x") == (*done, *closed)
    assert marked(outcome.ledger, "-") == (("RU", "R4", "R5d") if end.skipped else ("RU", "R4"))
    assert outcome.commits[-1].ledger == outcome.ledger
    # The headless drive that finds `R5d` committed is killed here too, and the session that does
    # finds `R5o` resolved, so it commits the observations that are left.
    unobserved = killed_headless and not was_over if go_on is _typed_again else was_over
    assert list(outcome.uncommitted) == [
        *([f"?? {_STRAY}"] if stray else []),
        *([f"?? {OBSERVATIONS}"] if unobserved else []),
    ]
    questions = {name for name in outcome.clarifications if name.startswith("question_")}
    assert questions == ({"question_1.md"} if used else set())


@_both_ways
@pytest.mark.parametrize("older", [False, True], ids=["no-list", "an-older-section"])
def test_an_uninterrupted_round_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, older: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch, older=older)
    _goes_on(run, go_on, _STEPS, older=older, surveyed=5 if older else 3)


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

    def cuts_a_session(self, run: RoundPlanningRun) -> Action:
        script = _script(self.before)
        script.setdefault(_agent_of(self.step), []).append(self.leaves)
        cut = SessionCut(len(self.before) + 1, self.wrote)
        action = drive_session(run, "user_review", answers_in_a_terminal(script), cut=cut)
        (handed,) = action.agents
        assert handed.return_file.exists() == self.wrote
        self._assert_cut(run)
        return action

    def kills_a_headless_drive(self, run: RoundPlanningRun) -> None:
        run.script(_script([*self.before, self.step]))
        agent = _agent_of(self.step)
        call = 1 + sum(_agent_of(each) == agent for each in self.before)
        leaving = self.leaves.writes if self.wrote else {}
        run.drive_until_killed(Cut(agent.partition(":")[2], call, leaving))
        self._assert_cut(run)

    def _assert_cut(self, run: RoundPlanningRun) -> None:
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
        killed_headless=True,
    )


# --- a kill at a commit ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At the commit `kill_at_commit` names by `kind`, once `up_to` of `steps` returned and `made`
    of the phase's commits landed. `cut_end` is the end when that commit never landed, where it is
    not `end`."""

    name: str
    kind: str
    made: int
    up_to: int
    end: _End = _WHOLE
    steps: tuple[_Step, ...] = _STEPS
    other: Mapping[_Step, AgentAnswer] = field(default_factory=dict)
    older: bool = False
    cut_end: _End | None = None


_KILLS: Final = (
    _Kill("list", "docs-targets-1", 0, 1),
    _Kill("list-over-an-older-section", "docs-targets-1", 0, 1, older=True),
    _Kill("document", f"docs-document-{_GUIDE_DOC}", 1, 5),
    _Kill(
        "skipped",
        "docs-targets-2",
        1,
        2,
        _ONE_SKIPPED,
        _SKIPPING_STEPS,
        _NO_COMMAND,
        cut_end=_SKIP_CARRIED,
    ),
    _Kill("R5d", "ledger-flip-R5d", 4, len(_STEPS)),
)


def _drive_until_killed(run: RoundPlanningRun, script: _Answers, *, headless: bool) -> None:
    if headless:
        run.script(script)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "user_review", answers_in_a_terminal(script))


@_in_three_orders
@_before_and_after
@pytest.mark.parametrize("kill", _KILLS, ids=lambda kill: kill.name)
def test_a_round_killed_at_a_commit_is_taken_up(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kill: _Kill,
    landed: bool,
    was_headless: bool,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch, older=kill.older)
    run.kill_at_commit(kill.kind, landed=landed)
    done = kill.steps[: kill.up_to]
    _drive_until_killed(run, _script(done, kill.other), headless=was_headless)
    assert _steps(run.started) == list(done)
    if kill.name == "R5d":
        # The host ticks the entry itself before it asks for the commit.
        assert "R5d" in marked(run.read(LEDGER), "x")

    _goes_on(
        run,
        go_on,
        kill.steps[kill.up_to :],
        end=kill.end if landed or kill.cut_end is None else kill.cut_end,
        landed=kill.made + landed,
        older=kill.older,
        surveyed=5 if kill.older else 3,
        killed_headless=was_headless,
    )


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize("step", ["survey", "write-guide", "check-guide-0", "index"])
def test_a_return_typed_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at = _At(step, wrote=True)
    # The agent answered, so nothing but the other route refuses the call.
    action = at.cuts_a_session(run)
    landed = _LANDED_BEFORE[step]
    _goes_on(run, _headless, at.left, landed=landed, lost=[step], stray=at.stray)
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
        cut = drive_session(run, "user_review", script, cut=SessionCut(number, wrote=True))
        placed.touch()
        status, out, err = hand_back(run, cut)
        assert (status, err) == (0, "")
        action = read_action(out)
    else:
        action = drive_session(run, "user_review", script, while_out={number: placed.touch})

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
        open_list = _listed(3, [(" ", GUIDE), (" ", SETUP)], older=False)
        assert outcome_of(run).files[DOCS_LIST] == open_list
    landed = _LANDED_BEFORE[step] + (step == "survey" and not kept)
    _goes_on(run, go_on, _STEPS[number:], landed=landed)


@_both_ways
def test_a_list_a_stop_left_over_an_older_section_is_committed_by_the_next_start(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch, older=True)
    placed = run.copy / "state/STOP"
    script = answers_in_a_terminal(_script(["survey"]))
    action = drive_session(run, "user_review", script, while_out={1: placed.touch})
    assert (action.kind, action.reason) == ("stopped", "stop")
    placed.unlink()
    # The list is a committed file here, changed on disk.
    assert outcome_of(run).uncommitted == (f" M {DOCS_LIST}",)
    _goes_on(run, go_on, _STEPS[1:], older=True, surveyed=5)


@_both_ways
@pytest.mark.parametrize(
    "step", ["survey", "write-guide", "check-guide-0", "revise-guide-0", "index"]
)
def test_three_overloaded_returns_stop_the_round_and_the_step_is_done_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at = _At(step, wrote=True)
    script = answers_in_a_terminal(_script(at.before))
    script.setdefault(_agent_of(step), []).extend([overload(at.leaves.writes)] * 3)

    action = drive_session(run, "user_review", script)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    landed = _LANDED_BEFORE[step]
    _goes_on(run, go_on, at.left, landed=landed, lost=[step] * 3, stray=at.stray)


# --- the questions --------------------------------------------------------------------------------


def _set_docs(run: RoundPlanningRun, *, on: bool) -> None:
    """`phases.docs` in the run copy, uncommitted."""
    config = run.read(_CONFIG)
    was, now = f'"docs": {str(not on).lower()}', f'"docs": {str(on).lower()}'
    assert config.count(was) == 1, config
    run.write(_CONFIG, config.replace(was, now))


def _turn_off(run: RoundPlanningRun) -> None:
    _set_docs(run, on=False)


def _commit_config(run: RoundPlanningRun, subject: str) -> None:
    commit(run.copy, [run.copy / _CONFIG], subject)


def _turn_off_and_commit(run: RoundPlanningRun) -> None:
    _turn_off(run)
    _commit_config(run, "turn docs off")


def _turn_on(run: RoundPlanningRun) -> None:
    _set_docs(run, on=True)


def _turn_on_and_commit(run: RoundPlanningRun) -> None:
    _turn_on(run)
    _commit_config(run, "turn docs on")


def _nothing(_run: RoundPlanningRun) -> None:
    return None


_FILES_COUNTED: Final = 'files="$(g diff --cached --name-only -- "${staged[@]}" | grep -c .)"\n'


def _land_the_tick_wrong(run: RoundPlanningRun) -> None:
    """The planted wrapper commits the tick of `R5d` and answers that the commit holds no file."""
    wrapper = run.main_repo / "bin" / "commit-on-branch.sh"
    text = wrapper.read_text(encoding="utf-8")
    assert text.count(_FILES_COUNTED) == 1
    wrong = f'{_FILES_COUNTED}if [ "$ticking" = ledger-flip-R5d ]; then files=0; fi\n'
    wrapper.write_text(text.replace(_FILES_COUNTED, wrong), encoding="utf-8")


@dataclass(frozen=True)
class _Question:
    """`steps` is the agents out before it, `before` acts on the planted round, `while_out` while
    the last of them is out, and `then` is what the user does before answering. With `ticked` the
    ledger on disk has `R5d` ticked. The other fields are `_goes_on`'s."""

    name: str
    cause: str
    left: tuple[_Step, ...]
    steps: tuple[_Step, ...] = ()
    other: Mapping[_Step, AgentAnswer] = field(default_factory=dict)
    before: Callable[[RoundPlanningRun], None] = _nothing
    while_out: Callable[[RoundPlanningRun], None] = _nothing
    then: Callable[[RoundPlanningRun], None] = _nothing
    ticked: bool = False
    end: _End = _WHOLE
    landed: int = 0
    more: tuple[_Landed, ...] = ()
    surveyed: int = 3
    changes: Mapping[_Step, AgentAnswer] = field(default_factory=dict)


_FOUND_OFF: Final = "the run recorded phases.docs as true; devscene.config.json now has false"


def _held(
    name: str, kind: str, landed: int, steps: Sequence[_Step], left: Sequence[_Step]
) -> _Question:
    """The push after the commit `kind` names is held. The flow host asks for a push by hand only
    where a workflow file is not pushed, whose commit is one more before the survey."""

    def hold(run: RoundPlanningRun) -> None:
        run.await_push_of_a_workflow()
        run.hold_push_after(kind)

    return _Question(
        f"a-held-push-of-{name}",
        "\nRaised by: held-push ",
        tuple(left),
        steps=tuple(steps),
        before=hold,
        then=lambda run: run.take_pushes(),
        ticked=kind == "ledger-flip-R5d",
        landed=landed,
        surveyed=4,
    )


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
        end=_LEFT_OFF,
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
    # The next start takes back the tick no commit holds, so the answer's screen commits none.
    _Question(
        "a-refused-tick",
        "this commit is refused",
        (),
        steps=_STEPS,
        before=lambda run: run.refuse_commit_of("ledger-flip-R5d", times=1),
        ticked=True,
        landed=4,
    ),
    _Question(
        "a-tick-that-landed-wrong",
        " — files_committed: 0\n",
        (),
        steps=_STEPS,
        before=_land_the_tick_wrong,
        ticked=True,
        landed=5,
    ),
    _held("the-list", "docs-targets-1", 1, _STEPS[:1], _STEPS[1:]),
    _held("a-document", f"docs-document-{_GUIDE_DOC}", 2, _STEPS[:5], _FROM_SETUP),
    _held("the-index", f"docs-document-{_INDEX_DOC}", 4, _STEPS, ()),
    _held("the-tick", "ledger-flip-R5d", 5, _STEPS, ()),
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
        run, "user_review", script, while_out={len(asked.steps): lambda: asked.while_out(run)}
    )
    assert (action.kind, action.questions) == ("ask", (pair,)), action
    assert asked.cause in pair[0].read_text(encoding="utf-8")
    assert _steps(run.started) == list(asked.steps)
    assert ("R5d" in marked(run.read(LEDGER), "x")) == asked.ticked

    if asked_again:
        files, started = _files(run), len(run.started)
        again = drive_session(run, "user_review", {})
        assert (again.kind, again.questions) == ("ask", (pair,)), again
        assert len(run.started) == started
        assert _files(run) == files

    asked.then(run)
    if not asked_again:
        run.answer(1, "It is done.\n")
    _goes_on(
        run,
        go_on,
        asked.left,
        end=asked.end,
        landed=asked.landed,
        more=asked.more,
        first=[_SCREENED],
        script=_script(asked.left, asked.changes),
        surveyed=asked.surveyed,
        reply="It is done.\n" if asked_again else None,
        answered=not asked_again,
    )


@_in_three_orders
@_before_and_after
def test_a_round_killed_once_the_answer_about_the_phase_was_read_does_not_ask_again(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    landed: bool,
    was_headless: bool,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _turn_off_and_commit(run)
    assert drive_session(run, "user_review", {}).kind == "ask"
    run.answer(1, "Without them.\n")
    run.kill_at_commit("ledger-flip-R5d", landed=landed)
    _drive_until_killed(run, {}, headless=was_headless)
    # The answer was read: the entry is marked on disk.
    assert "R5d" in marked(run.read(LEDGER), "-")

    more = [_TURNED_OFF, _SCREENED]
    assert _landed(run) == [*more, *([_DONE] if landed else [])]
    _goes_on(
        run,
        go_on,
        (),
        end=replace(_LEFT_OFF, commits=() if landed else (_DONE,)),
        more=[*more, *([_DONE] if landed else [])],
        first=[] if landed else [_RECORDED_OFF],
        answered=True,
        killed_headless=was_headless,
    )
    ledger = run.read(LEDGER)
    assert (ledger.count("docs=false"), ledger.count("docs=true")) == (1, 0)


# --- a round whose documentation phase is over ----------------------------------------------------


def test_a_round_past_the_phase_started_again_leaves_a_later_steps_files_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _goes_on(run, _typed_again, _STEPS)
    run.resolve_closing_steps()
    # With `R5o` resolved the next call commits the observations that are left.
    drive_session(run, "user_review", {})
    later = {
        "src/a.py": "changed by a later step\n",
        _GUIDE_DOC: "# Guide\n\nHalf a later text",
        "docs/later.md": "# A new document\n",
        STATISTICS: "# Statistics, half written\n",
    }
    for relative, text in later.items():
        run.write(relative, text)
    files, started = _files(run), len(run.started)

    action = drive_session(run, "user_review", {})

    assert (action.kind, action.next_entry) == ("done", "R5c"), action
    assert _files(run) == files
    assert len(run.started) == started
