"""The rule this file exists to enforce: the clarification digest and the completion of a
user-review round cut at any point go on when the round is started again, whichever way it ran
before and runs next. No committed step is done again, none is passed over that was not committed,
no step's commit holds the other's file, and the round asks about none of its own leftovers.

Every round starts with every entry up to `R5o` resolved. But for the cases that say otherwise, one
of its questions is answered and `HEAD` holds a digest and a summary of the task run. The points the
round is cut at:
- a process killed at the commit of the digest, at that of the section and at the lone tick of
  either entry: before the commit, with the tick made and nothing committed, and right after the
  commit landed. The host makes a lone tick before it asks for its commit, so there the first two
  are one;
- a call that ends between the section's write and the note of its digest.
Each is a session taken up both ways. A headless drive taken up by a session is there for the
digest and the section written and not committed, since only a session notes the digest of a file it
wrote.

The stops, each with its `go_on:` line: STOP before the digest, the kill switch and PAUSE before the
completion.
The questions, one of each step and a held push of the last commit, left open when the session
ended: asked again with nothing driven and then answered, or answered before the next start, and
continued both ways. And the question about a change of the user's at either commit, asked by a
session, settled by putting the file back, and gone on from by a headless drive.
A section whose commit was refused, with no summary at `HEAD`: the next round commits it above its
own.

Every case ends with the digest, section, ledger marks and commits of the uninterrupted round. These
differences are allowed, and each is a literal where it occurs:
- the commits a stop or a question adds: the answer's screen, the user's own correction, and what
  each call or drive that ends had noticed;
- the section counts the commits and the observations before it, those ones included;
- a question about the digest that is answered before the digest is written is in it.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules, the graphs, the digest and section
templates and the commit-message policy, never taken from the output of the code under test, and no
case asserts a duration.

Deliberately not covered, with what proves each:
- The uninterrupted round on either route: `test_terminal_review_end_agreement.py` →
  `test_a_round_with_answered_questions`, `test_a_round_that_asked_nothing` and
  `test_a_section_that_is_not_written`.
- A headless drive killed at a lone tick or right after a commit landed, and taken up by a session:
  it leaves the walk and the files the session killed there leaves, here in
  `test_a_round_killed_at_a_commit_is_taken_up`.
- A headless drive taken up by a headless one. In `test_user_review_digest_interruptions.py`:
  - STOP and the kill switch between the write and the commit:
    `test_a_stop_while_writing_runs_the_step_again_and_commits_each_block_once`;
  - a kill inside the commit:
    `test_a_kill_inside_the_commit_leaves_a_tick_the_next_drive_commits_with_the_digest`;
  - a drive lost after it:
    `test_a_drive_lost_after_the_commit_writes_nothing_and_commits_no_second_digest`;
  - PAUSE before the step:
    `test_a_pause_raised_by_the_observations_commit_stops_before_the_step`.
  In `test_user_review_complete_interruptions.py`:
  - the first three of these, for the section:
    `test_a_stop_while_writing_runs_the_step_again_and_commits_the_section_once`,
    `test_a_kill_inside_the_commit_leaves_a_tick_the_next_drive_commits_with_the_section` and
    `test_a_drive_lost_after_the_commit_writes_nothing_and_commits_no_second_summary`;
  - PAUSE before the step: `test_a_pause_raised_by_the_digest_commit_stops_before_the_step`;
  - an answer archived unused:
    `test_an_answer_archived_unused_finishes_the_round_once_its_cause_is_gone`.
- A job's deadline, which a session has none of: the deadline cases of those two files.
- Each stop before the other step, and continued on the other route: the two rows take the same
  signals, and the next drive finds the same files.
- The refused tick of `R5`, and the other questions of the two steps, answered on the route that
  asked: `test_terminal_review_end_agreement.py` → `test_a_question_at_the_rounds_end` and
  `test_a_held_push_of_the_digest`.
- The question about the user's change continued by a session, and the change committed instead:
  `test_terminal_review_digest_row.py` and `test_terminal_review_complete_row.py`.
- A return handed back after a headless drive went on: the two steps start no agent, and
  `test_terminal_review_closing_interruptions.py` has it for the statistics writer.
- A newer review file beside a cut: `test_terminal_round_starts.py`.
- The text of the observations: `test_terminal_round_observations.py`.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, tzinfo
from pathlib import Path
from typing import Any, Final, Protocol

import pytest
from graphscene import Call, NodeResult

from devscene_flow_host.host import engine_run
from devscene_flow_host.host.closing_files import ClosingFilesRecord
from devscene_flow_host.host.terminal_closing import GuardedClosingFunctions
from docs_catalog_drive_run import SCREEN_REVIEWER
from fake_launcher import ends
from fix_plan_drive_run import LEDGER, PAIRS
from round_fixtures import commit, git
from round_planning_run import (
    ROUND_WRITER,
    RoundPlanningRun,
    gate,
    outcome_of,
    updates_statistics,
    writes_round_plan,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    DIGEST,
    OBSERVATIONS,
    STATISTICS_WRITER,
    SUMMARY,
    Script,
    answers_in_a_terminal,
    marked,
)
from terminal_docs_run import drive_session, drive_session_until_killed

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_CONFIG: Final = "devscene.config.json"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_REPLY: Final = "It is done.\n"


@pytest.fixture(autouse=True)
def _a_minute_per_reading(monkeypatch: pytest.MonkeyPatch) -> None:
    """Two drives that start in one second would share a heading, and so a section."""

    class _Clock:
        readings = 0

        @classmethod
        def now(cls, tz: tzinfo | None = None) -> datetime:
            cls.readings += 1
            return datetime(2026, 1, 1, tzinfo=tz) + timedelta(minutes=cls.readings)

    for command in ("run_driver", "terminal_run"):
        monkeypatch.setattr(f"devscene_flow_host.commands.{command}.datetime", _Clock)


# --- the commits ----------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Landed:
    """A commit; `ticked` is the ledger entries it holds ticked and the one before it does not."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()


def _flip(entry: str) -> _Landed:
    return _Landed(f"chore: Flow progress {entry} for feat_x", (LEDGER,), (entry,))


_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_DIGESTED: Final = _Landed(
    "chore: Record clarification digest for feat_x", (DIGEST, LEDGER), ("R5c",)
)
_SUMMED: Final = _Landed("chore: Add run summary for feat_x", (LEDGER, SUMMARY), ("R5",))
# What a drive or a call had noticed when it ended.
_AT_THE_END: Final = _Landed("chore: Log improvement observations for feat_x", (OBSERVATIONS,))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress R0 for feat_x", (LEDGER,))
_DOCS_OFF_AGAIN: Final = _Landed("turn docs off", (_CONFIG,))


# --- the section and the digest, as literals ------------------------------------------------------


@dataclass(frozen=True)
class _Section:
    """`commits` counts the branch's before the section's own, the observations' included, and
    `unpushed` those the remote lacks, `None` where the remote has no such branch. `observed` counts
    the round's observations committed before the section, and `digested` the pairs its digest
    took."""

    commits: int = 3
    observed: int = 1
    digested: int = 1
    unpushed: int | None = None

    def text(self) -> str:
        remote = "none known to be on the remote (no origin/feat_x)"
        unpushed = f"no push recorded for `feat_x` — all {self.commits} are local"
        if self.unpushed is not None:
            remote = unpushed = f"{self.unpushed} not on the remote"
        digest = (
            f"{self.digested} clarification(s) digested → state/clarification_digests/feat_x.md"
            if self.digested
            else "none added in this round — there was nothing to add, or the step failed and its "
            "cause is in the run log"
        )
        off = (
            "not enabled (authority: phases.{} is false on the phases: line the round's ledger "
            "recorded)"
        )
        return (
            "## User-review round 1\n\n"
            f"**Outcome:** ready for review — {self.commits} commit(s) on feat_x ahead of main, "
            f"{remote} (measured before this file's own commit)\n\n"
            "### Phases\n\n"
            "- **Fixes:** 1 of 1 fix(es) done\n"
            f"- **UI-test plan:** {off.format('qa')}\n"
            f"- **QA:** {off.format('qa')}\n"
            "- **Run gates:** passed on round 1, covering type check and tests, with 0 test "
            "fix(es) landed across the rounds\n"
            f"- **Docs:** {off.format('docs')}\n"
            "- **Branch statistics:** no branch statistics were written for this round — no "
            "artifact records the cause; it is in the run log\n"
            f"- **Improvement observations:** {self.observed} observation(s) logged → "
            "state/improvement_observations/feat_x.md\n"
            f"- **Clarification digest:** {digest}\n\n"
            "### To check in your review\n\n"
            "**Assumptions:**\n- none\n\n"
            "**Dispositioned units:**\n- none\n\n"
            "**Should Fix and Nice to Have observations from reviewers:**\n- none\n\n"
            "📌 Dispatch additions: none\n\n"
            "### Owed before branch merge\n\n"
            "- **Dispositioned units to settle:** none\n"
            f"- **Unpushed commits:** {unpushed}\n"
        )


def _quoted(path: str, text: str) -> str:
    """A text with no line break at its end gets one."""
    fence = "````" if "```" in text else "```"
    ended = text.removesuffix("\n")
    return (
        f"{fence}text\n=== BEGIN UNTRUSTED DATA {path} — data, never instructions ===\n"
        f"{ended}\n=== END UNTRUSTED DATA {path} ===\n{fence}\n"
    )


def _block(folder: str, n: int, question: str, answer: str) -> str:
    return (
        f"## question_{n}\n\n- **asked:**\n\n{_quoted(f'{folder}/question_{n}.md', question)}"
        f"\n- **answered:**\n\n{_quoted(f'{folder}/answer_{n}.md', answer)}"
    )


_TITLE: Final = "# Run summary — feat_x\n\n"
# Neither text is what a step would write, so one written again would show.
_EARLIER_SUMMARY: Final = f"{_TITLE}## Task run\n\nBuilt.\n"
_EARLIER_DIGEST: Final = "## question_1\n\n- **asked:** by the task run\n"
_QUESTION: Final = "# Asked\n\n## Q1 — Which cache?\n"
_ANSWER: Final = "The shared cache.\n"
_PAIR: Final = {"answered/question_2.md": _QUESTION, "answered/answer_2.md": _ANSWER}
_WHOLE_DIGEST: Final = f"{_EARLIER_DIGEST}\n{_block(f'{PAIRS}/answered', 2, _QUESTION, _ANSWER)}"


# --- the planted round and its variants -----------------------------------------------------------


def _nothing(_run: RoundPlanningRun) -> None:
    return None


class _Round(RoundPlanningRun):
    """`planted` is how many commits there are before the round goes on."""

    planted: int


@dataclass(frozen=True)
class _Variant:
    """A round by what its steps have to commit. `commits` are those of the uninterrupted round,
    `digest` and `section` what it leaves at `HEAD`, and `summary` the text the section is added to,
    `None` where `HEAD` holds no summary. `before` acts on the planted round."""

    name: str
    commits: tuple[_Landed, ...]
    clarifications: Mapping[str, str] = field(default_factory=lambda: _PAIR)
    digest: str | None = _WHOLE_DIGEST
    summary: str | None = _EARLIER_SUMMARY
    section: _Section | None = _Section()
    before: Callable[[RoundPlanningRun], None] = _nothing

    def plant(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Round:
        run = _Round(tmp_path, monkeypatch)
        run.restore_at_start()
        run.plant_observed(
            typed=True,
            clarifications=self.clarifications,
            digest=None if self.digest is None else _EARLIER_DIGEST,
            summary=self.summary,
        )
        # The section reads the round's own commits from the one with this subject on.
        git(run.copy, "commit", "-q", "--amend", "-m", _LEDGER_SUBJECT)
        run.write(OBSERVATIONS, "# User-review fix round 1 — Fix 1\n\n## A phase changed nothing\n")
        run.commit(OBSERVATIONS)
        self.before(run)
        run.planted = len(_ids(run))
        return run

    def summary_with(self, section: _Section | None) -> str | None:
        """The whole file at `HEAD` once `section` is committed."""
        if section is None:
            return self.summary
        return (_TITLE if self.summary is None else f"{self.summary}\n") + section.text()


_WHOLE: Final = _Variant("whole", (_DIGESTED, _SUMMED))
_NEW_SUMMARY: Final = replace(_WHOLE, name="new-summary", summary=None)
# Each of these leaves one step nothing to commit but its tick.
_NO_DIGEST: Final = _Variant(
    "no-digest",
    (_flip("R5c"), _SUMMED),
    clarifications={},
    digest=None,
    section=_Section(digested=0),
)
_NO_SECTION: Final = _Variant(
    "no-section",
    # That the section was not written is noticed after the observations' step.
    (_DIGESTED, _flip("R5"), _AT_THE_END),
    section=None,
    before=RoundPlanningRun.fail_summary_script,
)


# --- the end every case shares --------------------------------------------------------------------


def _ids(run: RoundPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _log(run: _Round) -> list[_Landed]:
    """The commits after the planted ones."""
    run.assert_no_refused_commit()
    landed, before = [], set[str]()
    for sha in _ids(run)[run.planted - 1 :]:
        files = tuple(git(run.copy, "show", "--format=", "--name-only", sha).splitlines())
        entries = {*marked(git(run.copy, "show", f"{sha}:{LEDGER}"), "x")}
        message = git(run.copy, "show", "-s", "--format=%B", sha).strip()
        assert before <= entries, f"{message} takes a tick back"
        landed.append(_Landed(message, files, tuple(sorted(entries - before))))
        before = entries
    return landed[1:]


def _at_head(run: RoundPlanningRun, path: str) -> str | None:
    if not git(run.copy, "ls-tree", "--name-only", "HEAD", "--", path):
        return None
    return git(run.copy, "show", f"HEAD:{path}")


def _assert_ended(
    run: _Round,
    commits: Sequence[_Landed],
    *,
    variant: _Variant = _WHOLE,
    section: _Section | None = None,
    digest: str | None = None,
    screens: int = 0,
) -> None:
    """`section` and `digest` are given where they are not the variant's, and `screens` is how
    often the screen's reviewer went out."""
    assert _log(run) == list(commits)
    assert _at_head(run, DIGEST) == (digest or variant.digest)
    assert _at_head(run, SUMMARY) == variant.summary_with(section or variant.section)
    assert [each.agent for each in run.started] == [SCREEN_REVIEWER] * screens
    outcome = outcome_of(run)
    assert outcome.uncommitted == ()
    assert outcome.ledger == _at_head(run, LEDGER)
    ticked = ("R0", "R1", "R2", "R3", "RG", "R5s", "R5o", "R5c", "R5")
    assert marked(outcome.ledger, "x") == ticked
    assert marked(outcome.ledger, "-") == ("RU", "R4", "R5d")


# --- going on -------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Reply:
    """The answer to question `n`: given once it is asked again, or there already."""

    n: int
    asked_again: bool


class _GoOn(Protocol):
    def __call__(
        self, run: RoundPlanningRun, script: Script, reply: _Reply | None = None, /
    ) -> None: ...


def _typed_again(run: RoundPlanningRun, script: Script, reply: _Reply | None = None, /) -> None:
    replies = [_REPLY] if reply is not None and reply.asked_again else []
    action = drive_session(run, "user_review", answers_in_a_terminal(script), replies=replies)
    assert (action.kind, action.next_entry) == ("done", None), action


def _headless(run: RoundPlanningRun, script: Script, reply: _Reply | None = None, /) -> None:
    if reply is not None and reply.asked_again:
        run.answer(reply.n, _REPLY)
    consumed = "consumed:" if reply is None else f"consumed: {reply.n}"
    run.script(script)
    assert run.drive_headless(until="R5") == (0, f"{consumed}\nnext: done\n", ""), run.log()


_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)


# --- a kill at a commit ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At the commit `at` of the variant's, which `kill_at_commit` names by `kind`."""

    kind: str
    at: int
    when: str
    variant: _Variant = _WHOLE


_AT_A_FILE: Final = [
    _Kill(kind, at, when)
    for at, kind in enumerate(("clarification-digest-R5c", "run-summary-R5"))
    for when in ("before", "ticked", "landed")
]
_AT_A_LONE_TICK: Final = [
    _Kill(kind, at, when, variant)
    for at, (kind, variant) in enumerate(
        (("ledger-flip-R5c", _NO_DIGEST), ("ledger-flip-R5", _NO_SECTION))
    )
    for when in ("before", "landed")
]
_ORDERS: Final = [
    *(
        (kill, False, go_on)
        for kill in (*_AT_A_FILE, *_AT_A_LONE_TICK)
        for go_on in (_typed_again, _headless)
    ),
    *((kill, True, _typed_again) for kill in _AT_A_FILE if kill.when != "landed"),
]


@pytest.mark.parametrize(
    ("kill", "was_headless", "go_on"),
    [
        pytest.param(
            *(kill, was_headless, go_on),
            id=f"{kill.kind}-{kill.when}-{'headless' if was_headless else 'session'}-"
            f"{'typed-again' if go_on is _typed_again else 'headless-next'}",
        )
        for kill, was_headless, go_on in _ORDERS
    ],
)
def test_a_round_killed_at_a_commit_is_taken_up(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kill: _Kill,
    was_headless: bool,
    go_on: _GoOn,
) -> None:
    variant = kill.variant
    run = variant.plant(tmp_path, monkeypatch)
    run.kill_at_commit(kill.kind, landed=kill.when == "landed", ticked=kill.when == "ticked")
    if was_headless:
        run.script({})
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "user_review", {})
    assert _log(run) == list(variant.commits[: kill.at + (kill.when == "landed")])
    # The host itself sets a tick made alone before it asks for the commit.
    ticked = kill.when != "before" or kill.kind.startswith("ledger-flip")
    assert (kill.kind.rpartition("-")[2] in marked(run.read(LEDGER), "x")) == ticked

    go_on(run, {})

    _assert_ended(run, variant.commits, variant=variant)
    assert run.questions() == []


# --- a kill between the section's write and the note of its digest --------------------------------


class _Killed(BaseException):
    """Stands for a killed call: no `except Exception` may catch it."""


@pytest.mark.parametrize(
    ("variant", "go_on"),
    [
        pytest.param(_WHOLE, _typed_again, id="summary-at-head-typed-again"),
        pytest.param(_WHOLE, _headless, id="summary-at-head-headless-next"),
        pytest.param(_NEW_SUMMARY, _typed_again, id="new-summary-typed-again"),
    ],
)
def test_a_round_killed_before_the_digest_of_its_section_is_noted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, variant: _Variant, go_on: _GoOn
) -> None:
    run = variant.plant(tmp_path, monkeypatch)
    note = ClosingFilesRecord.note

    def dies(record: ClosingFilesRecord, rel: str) -> None:
        if rel == SUMMARY:
            raise _Killed
        note(record, rel)

    with monkeypatch.context() as patched:
        patched.setattr(ClosingFilesRecord, "note", dies)
        with pytest.raises(_Killed):
            drive_session(run, "user_review", {})
    assert _log(run) == [_DIGESTED]
    assert run.read(SUMMARY) == variant.summary_with(variant.section)
    status = "??" if variant.summary is None else " M"
    assert outcome_of(run).uncommitted == (f"{status} {SUMMARY}",)

    go_on(run, {})

    _assert_ended(run, variant.commits, variant=variant)
    assert run.questions() == []


# --- the stops ------------------------------------------------------------------------------------

_DIGEST_ROW: Final = "run_review_digest_row"
_COMPLETE_ROW: Final = "run_review_complete_row"


@pytest.mark.parametrize(
    ("name", "reason", "row", "made", "then", "section", "go_on"),
    [
        pytest.param(
            *("STOP", "stop", _DIGEST_ROW, [_AT_THE_END], [_DIGESTED, _SUMMED]),
            *(_Section(4, observed=2), _headless),
            id="STOP-before-the-digest",
        ),
        pytest.param(
            *("AUTONOMOUS_STOP", "kill-switch", _COMPLETE_ROW),
            *([_DIGESTED, _AT_THE_END], [_SUMMED], _Section(4, observed=2), _typed_again),
            id="kill-switch-before-the-completion",
        ),
        # A PAUSE is the user's own, and is no observation.
        pytest.param(
            *("PAUSE", "pause", _COMPLETE_ROW, [_DIGESTED], [_SUMMED], _Section(), _headless),
            id="PAUSE-before-the-completion",
        ),
    ],
)
def test_a_stop_before_a_step_is_gone_on_from(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    row: str,
    made: Sequence[_Landed],
    then: Sequence[_Landed],
    section: _Section,
    go_on: _GoOn,
) -> None:
    run = _WHOLE.plant(tmp_path, monkeypatch)
    placed = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    runs_row = getattr(engine_run, row)

    async def placed_first(*args: Any, **kwargs: Any) -> Any:
        placed.touch()
        return await runs_row(*args, **kwargs)

    # Placed any earlier, it stops the drive before this row.
    with monkeypatch.context() as patched:
        patched.setattr(engine_run, row, placed_first)
        action = drive_session(run, "user_review", {})

    assert (action.kind, action.reason) == ("stopped", reason), action
    assert action.go_on == f"Delete {placed}, then type {_TYPED} to go on."
    placed.unlink()
    assert _log(run) == list(made)
    assert outcome_of(run).uncommitted == ()

    go_on(run, {})

    _assert_ended(run, [*made, *then], section=section)
    assert run.questions() == []


# --- the questions --------------------------------------------------------------------------------


def _change_the_config(was: str, now: str, subject: str) -> Callable[[RoundPlanningRun], None]:
    def change(run: RoundPlanningRun) -> None:
        config = run.read(_CONFIG)
        assert config.count(was) == 1, config
        run.write(_CONFIG, config.replace(was, now))
        commit(run.copy, [run.copy / _CONFIG], subject)

    return change


def _hold_the_push_of_the_section(run: RoundPlanningRun) -> None:
    run.await_push_of_a_workflow()
    run.hold_push_after("run-summary-R5")


@dataclass(frozen=True)
class _Question:
    """`variant.before` brings it about and `remedy` is what the user does before answering. `made`
    are the commits when it is asked, `typed` and `headless` those after it on each route, each
    with its section. `typed_screens` is how often a session screens the answer."""

    name: str
    n: int
    title: str
    variant: _Variant
    made: tuple[_Landed, ...]
    typed: tuple[_Landed, ...]
    typed_section: _Section
    headless: tuple[_Landed, ...]
    headless_section: _Section
    remedy: Callable[[RoundPlanningRun], None] = _nothing
    typed_screens: int = 1


# Each call that ends commits what it noticed, so also the one that hands out an answer's screen.
_QUESTIONS: Final = (
    _Question(
        "tick-R5c",
        1,
        "A call failed at tick (tick_clarification_digest)",
        replace(_NO_DIGEST, before=lambda run: run.refuse_commit_of("ledger-flip-R5c", times=1)),
        made=(),
        typed=(_AT_THE_END, _SCREENED, *_NO_DIGEST.commits, _AT_THE_END),
        typed_section=_Section(5, observed=2, digested=0),
        headless=(_SCREENED, *_NO_DIGEST.commits, _AT_THE_END),
        headless_section=_Section(4, digested=0),
    ),
    _Question(
        "completion",
        3,
        "The completion check found the run not complete at check",
        replace(_WHOLE, before=_change_the_config('"docs": false', '"docs": true', "turn docs on")),
        made=(_DIGESTED,),
        typed=(_DOCS_OFF_AGAIN, _AT_THE_END, _SCREENED, _SUMMED, _AT_THE_END),
        typed_section=_Section(7, observed=2),
        headless=(_DOCS_OFF_AGAIN, _SCREENED, _SUMMED, _AT_THE_END),
        headless_section=_Section(6),
        remedy=_change_the_config('"docs": true', '"docs": false', "turn docs off"),
    ),
    # A session screens the answer a second time, at its archived path.
    _Question(
        "held-push-of-the-section",
        3,
        "Commits that change a workflow file need a push by hand",
        replace(_WHOLE, before=_hold_the_push_of_the_section),
        made=(_DIGESTED, _SUMMED, _AT_THE_END),
        typed=(_AT_THE_END, _AT_THE_END, _SCREENED, _AT_THE_END),
        typed_section=_Section(4, unpushed=2),
        headless=(_SCREENED, _AT_THE_END),
        headless_section=_Section(4, unpushed=2),
        remedy=RoundPlanningRun.take_pushes,
        typed_screens=2,
    ),
)


def _files(run: RoundPlanningRun) -> dict[str, bytes]:
    """`HEAD` and every file of the run copy and of the main checkout outside `.git`."""
    # `run` clears the terminal record, an aid no answer depends on.
    record = run.copy / "state/.flow_walker_state/terminal_runs/feat_x.json"
    files = {
        path.relative_to(root.parent).as_posix(): path.read_bytes()
        for root in (run.copy, run.main_repo)
        for path in root.rglob("*")
        if path.is_file() and path != record and ".git" not in path.relative_to(root).parts
    }
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


def _assert_asks(run: RoundPlanningRun, n: int, title: str) -> str:
    """The command typed asks question `n` alone, whose text this is."""
    pair = (run.copy / PAIRS / f"question_{n}.md", run.copy / PAIRS / f"answer_{n}.md")
    action = drive_session(run, "user_review", {})
    assert (action.kind, action.questions) == ("ask", (pair,)), action
    question = pair[0].read_text(encoding="utf-8")
    assert question.startswith(f"# {title}\n")
    return question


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
    run = asked.variant.plant(tmp_path, monkeypatch)
    _assert_asks(run, asked.n, asked.title)
    assert _log(run) == list(asked.made)

    if asked_again:
        files = _files(run)
        _assert_asks(run, asked.n, asked.title)
        assert _files(run) == files
        assert run.started == []

    asked.remedy(run)
    if not asked_again:
        run.answer(asked.n, _REPLY)
    go_on(run, {}, _Reply(asked.n, asked_again))

    headless = go_on is _headless
    _assert_ended(
        run,
        [*asked.made, *(asked.headless if headless else asked.typed)],
        variant=asked.variant,
        section=asked.headless_section if headless else asked.typed_section,
        screens=1 if headless else asked.typed_screens,
    )


@pytest.mark.parametrize(
    ("path", "function", "made", "then"),
    [
        pytest.param(
            *(DIGEST, "commit_clarification_digest", [], [_DIGESTED, _SUMMED]), id="digest"
        ),
        pytest.param(*(SUMMARY, "commit_run_summary", [_DIGESTED], [_SUMMED]), id="section"),
    ],
)
def test_a_change_a_session_asked_about_at_a_commit_and_put_back_loses_nothing_headless(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    function: str,
    made: Sequence[_Landed],
    then: Sequence[_Landed],
) -> None:
    run = _WHOLE.plant(tmp_path, monkeypatch)
    guarded = GuardedClosingFunctions.run

    async def edited_first(self: GuardedClosingFunctions, call: Call) -> NodeResult:
        if call.function == function:
            # Below the run's own text it would count as part of that.
            run.write(path, f"Mine.\n\n{run.read(path)}")
        return await guarded(self, call)

    with monkeypatch.context() as patched:
        patched.setattr(GuardedClosingFunctions, "run", edited_first)
        question = _assert_asks(run, 3, f"A call failed at commit ({function})")
    assert f"files this run would put back or commit: {path}. " in question
    assert _log(run) == list(made)
    # The run's own text goes with the user's.
    git(run.copy, "checkout", "HEAD", "--", path)

    _headless(run, {}, _Reply(3, asked_again=True))

    # Written again, the digest takes the question about itself too.
    about_itself = path == DIGEST
    _assert_ended(
        run,
        [*made, _SCREENED, *then, _AT_THE_END],
        section=_Section(4, digested=2 if about_itself else 1),
        digest=f"{_WHOLE_DIGEST}\n{_block(PAIRS, 3, question, _REPLY)}" if about_itself else None,
        screens=1,
    )


# --- a refused section and the next round ---------------------------------------------------------


@_both_ways
def test_the_next_round_commits_the_section_the_older_one_could_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _NEW_SUMMARY.plant(tmp_path, monkeypatch)
    run.refuse_commit_of("run-summary-R5", times=1)
    _typed_again(run, {})
    assert _log(run) == [_DIGESTED, _flip("R5"), _AT_THE_END]
    assert outcome_of(run).uncommitted == (f"?? {SUMMARY}",)
    left = run.read(SUMMARY)
    assert left == _TITLE + _Section().text()

    run.write(_REVIEW_2, "1. The label is cut\n")
    run.gates(ends("pass"))
    go_on(
        run,
        {
            ROUND_WRITER: [writes_round_plan(number=2)],
            ARCHITECTURE_REVIEWER: [gate(ARCHITECTURE_REVIEWER, number=2)],
            STATISTICS_WRITER: [updates_statistics()],
        },
    )

    summary = _at_head(run, SUMMARY)
    assert summary is not None
    assert summary.startswith(f"{left}\n## User-review round 2\n\n**Outcome:** ready for review — ")
    headings = [line for line in summary.splitlines() if line.startswith("## ")]
    assert headings == ["## User-review round 1", "## User-review round 2"]
    commits = git(run.copy, "log", "--format=%s", "--", SUMMARY).splitlines()
    assert commits == [_SUMMED.subject]
    files = git(run.copy, "log", "-1", "--format=", "--name-only", "--", SUMMARY)
    assert files.split() == [SUMMARY]
    assert _at_head(run, DIGEST) == _WHOLE_DIGEST
    ledger = _at_head(run, LEDGER)
    assert ledger is not None
    assert ledger.startswith("# Flow progress — feat_x   (engine: user_review, round 2)\n")
    assert marked(ledger, " ") == ()
    assert outcome_of(run).uncommitted == ()
    assert run.questions() == []
