"""The rule this file exists to enforce: for one branch and the same agent answers, the docs phase
of a task run typed in a terminal and the one driven by `devscene-run-driver --engine task` send
the same prompts, and leave the same target list, documents, reviews, register, ticks, ledger
entries, questions and commits, up to the tick of `Dd`.

- Each case plants the run twice under `tmp_path`, drives one each way, and compares the two
  `Outcome`s of `task_planning_run.py` field by field. The prompts, each commit's subject, files
  and ticks, and the target list are literals beside the comparison, so two equal wrong runs do not
  pass.
- Every case but two starts at a branch with `G` ticked. The others go from the task prompt on, in
  one session that is asked nothing, so the user types one command.
- What goes wrong without ending the phase is named in a `note:` of the typed run, and both runs go
  on to the tick of `Dd`.
- A headless run that parked is resumed by its next drive. Either run would go on to its closing
  steps, and is stopped before them by a `STOP` once `Dd` is committed.
- A terminal run starts no agent session: in every case the agent CLI first on `PATH` is never
  called, so its prompts are those an `action: dispatch` printed.
- One byte more in a writer's prompt fails the comparison.

These differences are allowed, and each is asserted:
- the headless run alone has an improvement observations file, committed by itself once per drive: a
  typed run holds its observations outside the branch until its own step for them;
- the answer to a held push is screened a second time in the terminal, at its archived path, which
  is the one its ledger names: the start uses that answer before the screen, and a typed call
  archives what it used when it ends at the screen's agent, while a headless run's pair is archived
  after the drive.

The terminal's side is `terminal_docs_run.py`'s stand-in. Every expected value is a literal written
from the graph, `docs_phase_instructions.md`, the park templates and the commit-message policy,
never taken from the output of the code under test.

Deliberately not covered:
- A run that is interrupted or taken over by the other route, and a change of the user's own.
- Each park's whole text: `test_docs_survey_drive.py` and `test_held_push.py`.
- The headless docs row's use of the answer to a refused tick: the `STOP` ends that drive once the
  ledger and the answer's screen are committed, before the row.
"""

import hashlib
import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final

import pytest

import terminal_docs_run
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
    GUIDE,
    GUIDE_TARGET,
    INDEX,
    PRODUCT,
    ROUND_1,
    SETUP,
    SETUP_TARGET,
    moved,
    nothing_section,
    section_list,
    survey_section,
    target,
    target_list,
)
from fake_launcher import ends
from round_fixtures import commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    BRANCH_REVIEWER,
    DOCS_LIST,
    IMPLEMENTER,
    LEDGER,
    OBSERVATIONS,
    PLAN_REVIEWER,
    PLAN_WRITER,
    REVIEW_CHECKER,
    SKEPTIC_REVIEWER,
    AgentAnswer,
    Outcome,
    PlannedTask,
    Script,
    TaskPlanningRun,
    answers_in_a_terminal,
    assert_same_outcome,
    blocks,
    checks,
    finds_docs_off,
    forbid_agent_cli,
    implements,
    marked,
    outcome_of,
    passes,
    reviews,
    reviews_document,
    surveys_documents,
    surveys_nothing,
    writes_document,
    writes_plan,
)
from terminal_docs_run import Action, drive_session, read_action

_STOPPED: Final = (3, "stopped: stop\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_STOPPED_ANSWERED: Final = (3, "stopped: stop\nconsumed: 1\n", "")

_CONFIG: Final = "devscene.config.json"
_GUIDE_DOC: Final = "docs/guide.md"
_SETUP_DOC: Final = "docs/setup.md"
_USAGE_DOC: Final = "docs/usage.md"
_INDEX_DOC: Final = "docs/INDEX.md"
_GUIDE_TEXT: Final = "# Guide\n\nThe new command.\n"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_USAGE_TEXT: Final = "# Usage\n\nThe new usage.\n"
_INDEX_TEXT: Final = "# Index\n\n- guide\n- setup\n- usage\n"
_WRITES_GUIDE: Final = writes_document(_GUIDE_DOC, _GUIDE_TEXT)
_WRITES_SETUP: Final = writes_document(_SETUP_DOC, _SETUP_TEXT)
_REFUSED: Final = "exited 1: this commit is refused"

# The branch's commits before the phase: the fixture, the source and the gates.
_PLANTED: Final = ("fixture", "source", "gates")
_SURVEYED: Final = "<commit 3>"


# --- what a run leaves, as literals ---------------------------------------------------------------


@dataclass(frozen=True)
class _Landed:
    """A commit; `ticked` is the ledger entries it holds ticked or skipped and the one before it
    does not."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()


_LIST_SUBJECT: Final = "chore: Record docs targets for feat_x"
_LISTED: Final = _Landed(_LIST_SUBJECT, (DOCS_LIST,))
_DONE: Final = _Landed("chore: Flow progress Dd for feat_x", (LEDGER,), ("Dd",))
_NOTHING: Final = _Landed(_LIST_SUBJECT, (DOCS_LIST, LEDGER), ("Dd",))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress P0 for feat_x", (LEDGER,))


def _written(subject: str, *files: str) -> _Landed:
    return _Landed(f"docs: {subject}", tuple(sorted((*files, DOCS_LIST))))


_GUIDE_WRITTEN: Final = _written("new Guide", _GUIDE_DOC, review_file("guide"))
_SETUP_WRITTEN: Final = _written("update Setup", _SETUP_DOC, review_file("setup"))
_USAGE: Final = (
    "`usage` · update · docs/usage.md\n"
    "  - reason: reported as missed by the review of guide\n"
    "  - hints:\n"
)


def _skipped(entry: str, cause: str) -> tuple[str, str]:
    return "-", f"{entry}  - cause: {cause}\n"


# --- the prompts, as literals ---------------------------------------------------------------------

_EXCLUDED: Final = "':(top,exclude)state/*feat_x*' ':(top,exclude)state/docs_catalog/reviews/*'"


def _whole_branch(end: str = _SURVEYED) -> str:
    commits = f"main...{end} -- {_EXCLUDED}"
    return f"git diff --name-only --no-renames {commits}\ngit diff {commits}\n"


def _since(since: str, end: str) -> str:
    commits = f"{since}..{end} --not main -- {_EXCLUDED}"
    return (
        f"git log -c --name-only --no-renames --format= {commits}\n"
        f"git log -c -p --format=%h {commits}\n"
    )


def _survey(commands: str | None = None) -> Session:
    prompt = (
        "mode: survey\n"
        "Branch diff: run both commands, the names first. Together they are the whole range to "
        "survey.\n"
        f"{commands or _whole_branch()}"
        "Index: docs/INDEX.md, where it exists.\n"
        "Docs tree: docs/"
    )
    return Session(DOCS_WRITER, prompt)


# Each document's action, path, reason and hints.
_DOCUMENTS: Final[Mapping[str, tuple[str, str, str, str]]] = {
    "guide": ("new", _GUIDE_DOC, "a new command", "src/a.py"),
    "setup": ("update", _SETUP_DOC, "a flag was renamed", ""),
    "usage": ("update", _USAGE_DOC, "reported as missed by the review of guide", ""),
}


def _write(slug: str, commands: str | None = None, *, findings: int | None = None) -> Session:
    """`findings` is the number of the failed review a revision is sent."""
    action, path, reason, hints = _DOCUMENTS[slug]
    prompt = (
        "mode: update\n"
        f"Target: action: {action}, doc_slug: {slug}, output_path: {path}\n"
        f"Reason: {reason}\n"
        f"Entry hints: {hints}\n"
        "doc_type and doc_title: for action new, choose them from the change; for action update, "
        "keep the document's own.\n"
        "Branch diff: run both commands, the names first.\n"
        f"{commands or _whole_branch()}"
        "Current content, for action update: the file at output_path."
    )
    if findings is not None:
        prompt += f"\nfindings_file: state/docs_catalog/reviews/{slug}/review_{findings}.md"
    return Session(DOCS_WRITER, prompt)


def _review(slug: str, n: int = 0, commands: str | None = None) -> Session:
    action, path, _, _ = _DOCUMENTS[slug]
    prompt = (
        "mode: update\n"
        f"doc_path: {path}\n"
        f"Target: action: {action}, slug: {slug}\n"
        "diff_ref: run both commands, the names first.\n"
        f"{commands or _whole_branch()}"
        f"findings_path: state/docs_catalog/reviews/{slug}/review_{n}.md\n"
        f"iteration: {n}"
    )
    return Session(DOCS_REVIEWER, prompt)


def _index(*documents: str) -> Session:
    prompt = (
        "mode: update\n"
        "Target: action: update, doc_slug: index, output_path: docs/INDEX.md\n"
        "Fold these documents, written in this run, into the map:\n"
        + "".join(f"- {each}\n" for each in documents)
        + "Fold in too any new entry of state/docs_catalog/needs_review.md and "
        "state/docs_catalog/parity_gaps.md, where they exist.\n"
        "Branch diff: run both commands, the names first.\n"
        f"{_whole_branch()}"
        "Current content: the file at output_path."
    )
    return Session(DOCS_WRITER, prompt)


# --- both runs ------------------------------------------------------------------------------------


def _set_docs(run: TaskPlanningRun, *, on: bool) -> None:
    """`phases.docs` in the run copy, uncommitted."""
    config = run.read(_CONFIG)
    was, now = f'"docs": {str(not on).lower()}', f'"docs": {str(on).lower()}'
    assert config.count(was) == 1, config
    run.write(_CONFIG, config.replace(was, now))


def _switch(run: TaskPlanningRun, *, on: bool) -> None:
    _set_docs(run, on=on)
    commit(run.copy, [run.copy / _CONFIG], f"turn docs {'on' if on else 'off'}")


def _written_by(run: TaskPlanningRun, act: Callable[[TaskPlanningRun], None]) -> dict[str, str]:
    """Each file `act` writes in the run's folder, by its path from the run copy, taken back
    again."""

    def files() -> dict[Path, str]:
        return {
            path: path.read_text(encoding="utf-8")
            for path in run.copy.parent.rglob("*")
            if path.is_file() and ".git" not in path.parts
        }

    before = files()
    act(run)
    written = {path: text for path, text in files().items() if before.get(path) != text}
    assert written, "nothing was written"
    for path in written:
        if path in before:
            path.write_text(before[path], encoding="utf-8")
        else:
            path.unlink()
    return {os.path.relpath(path, run.copy): text for path, text in written.items()}


@dataclass(frozen=True)
class _Reply:
    """`first` is what the user does before answering."""

    text: str
    first: Callable[[TaskPlanningRun], None] = lambda run: None


@dataclass(frozen=True)
class _Case:
    """`before` acts on the planted run before it is driven, and `while_out` while the first session
    of the agent it names is out: that session leaves the files the act writes, so it happens at the
    same moment on both routes. With `planned` the run starts at its task prompt. `drives_on` is how
    many more drives follow the last reply's, for a run whose `Dd` is ticked on disk before it is
    committed: from then on the planted wrapper writes a `STOP` at every commit."""

    script: Script = field(default_factory=dict)
    index: bool = False
    docs: bool = True
    changed: Sequence[str] = PRODUCT
    before: Callable[[TaskPlanningRun], None] = lambda run: None
    while_out: tuple[str, Callable[[TaskPlanningRun], None]] | None = None
    planned: bool = False
    replies: Sequence[_Reply] = ()
    drives_on: int = 0

    @property
    def until(self) -> str:
        return "Dd" if self.docs else "G"

    def plant(
        self, root: Path, monkeypatch: pytest.MonkeyPatch
    ) -> tuple[TaskPlanningRun, dict[str, Sequence[AgentAnswer]]]:
        """The run and the answers of its agents."""
        root.mkdir()
        run = TaskPlanningRun(
            root,
            monkeypatch,
            docs=self.docs,
            index=self.index,
            changed=self.changed,
            closes=True,
        )
        run.restore_at_start()
        if self.planned:
            run.gates(ends("pass"))
        else:
            run.commit_gates()
        self.before(run)
        script = dict(self.script)
        if self.while_out is not None:
            agent, act = self.while_out
            first, *others = script[agent]
            left = {**first.writes, **_written_by(run, act)}
            script[agent] = [replace(first, writes=left), *others]
        return run, script

    def headless(
        self, root: Path, monkeypatch: pytest.MonkeyPatch
    ) -> tuple[TaskPlanningRun, list[tuple[int, str, str]]]:
        """The run and what each of its drives answered."""
        run, script = self.plant(root, monkeypatch)

        def drive() -> tuple[int, str, str]:
            (run.copy / "state/STOP").unlink(missing_ok=True)
            return run.drive(until=self.until)

        run.script(script)
        answered = [drive()]
        for n, reply in enumerate(self.replies, start=1):
            reply.first(run)
            run.answer(n, reply.text)
            answered.append(drive())
        answered += [drive() for _ in range(self.drives_on)]
        return run, answered

    def terminal(
        self, root: Path, monkeypatch: pytest.MonkeyPatch
    ) -> tuple[TaskPlanningRun, Action, list[str]]:
        """The run, the action it ended in and every note its calls printed. Each question ends a
        session, and the next one starts once it is answered."""
        run, script = self.plant(root, monkeypatch)
        called = forbid_agent_cli(root, monkeypatch)
        answers = answers_in_a_terminal(script)
        notes: list[str] = []

        def noted(text: str) -> Action:
            action = read_action(text)
            notes.extend(action.notes)
            return action

        def drive() -> Action:
            (run.copy / "state/STOP").unlink(missing_ok=True)
            return drive_session(run, "task", answers)

        with monkeypatch.context() as patched, run.stops_after(self.until):
            patched.setattr(terminal_docs_run, "read_action", noted)
            action = drive()
            for reply in self.replies:
                assert action.kind == "ask", action
                [(_, answer_file)] = action.questions
                assert answer_file is not None
                reply.first(run)
                answer_file.write_text(reply.text, encoding="utf-8")
                action = drive()
            for _ in range(self.drives_on):
                assert (action.kind, action.reason) == ("stopped", "stop"), action
                action = drive()

        left = {agent for agent, rest in answers.items() if rest and agent != SCREEN_REVIEWER}
        assert left == set(), "the session was handed fewer agents than were scripted"
        assert not called.exists(), called.read_text(encoding="utf-8")
        return run, action, notes


@dataclass(frozen=True)
class _Agreed:
    """What the typed run left, which is what the headless one left, and what it printed."""

    outcome: Outcome
    notes: Sequence[str]
    copy: Path


def _agreed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case: _Case,
    *,
    resumed: Sequence[tuple[int, str, str]] = (_STOPPED_ANSWERED,),
    as_headless: Callable[[Outcome], Outcome] = lambda terminal: terminal,
) -> _Agreed:
    """`resumed` is what the headless drives after a reply answer, and `as_headless` takes a
    difference that is allowed out of the typed run's outcome."""
    headless_run, answered = case.headless(tmp_path / "headless", monkeypatch)
    terminal_run, action, notes = case.terminal(tmp_path / "terminal", monkeypatch)

    assert answered == ([_PARKED, *resumed] if case.replies else [_STOPPED])
    assert (action.kind, action.reason) == ("stopped", "stop"), action
    headless, terminal = outcome_of(headless_run), outcome_of(terminal_run)
    assert headless.observations == ((OBSERVATIONS,),) * len(answered)
    assert terminal.observations == ()
    assert headless_run.exists(OBSERVATIONS)
    assert not terminal_run.exists(OBSERVATIONS)
    assert_same_outcome(replace(headless, observations=()), as_headless(terminal))
    return _Agreed(terminal, notes, terminal_run.copy)


def _landed(outcome: Outcome) -> list[_Landed]:
    landed, before = [], set[str]()
    for each in outcome.commits:
        ledger = each.ledger or ""
        entries = {*marked(ledger, "x")} | ({"Dd"} & {*marked(ledger, "-")})
        assert before <= entries, f"{each.subject} takes a tick back"
        assert each.body == ""
        landed.append(_Landed(each.subject, each.files, tuple(sorted(entries - before))))
        before = entries
    return landed


def _assert_left(
    outcome: Outcome,
    *,
    prompts: Sequence[Session],
    commits: Sequence[_Landed],
    listed: str | None,
    planted: Sequence[str] = _PLANTED,
    skipped: bool = False,
) -> None:
    """`prompts` are the agents' in order, the screen's left out, `commits` those after the
    `planted` ones, and `listed` the target list, `None` for none."""
    started = [each for (each,) in outcome.prompts if each.agent != SCREEN_REVIEWER]
    assert started == list(prompts)
    landed = _landed(outcome)
    assert [each.subject for each in landed[: len(planted)]] == list(planted)
    assert landed[len(planted) :] == list(commits)
    assert outcome.files.get(DOCS_LIST) == listed
    assert outcome.commits[-1].target_list == listed
    done = ("P0", "P1", "P3", "A", "A2g", "A2f", "Bg", "Bm", "C", "C2g", "C2m", "C2f", "G")
    never = ("P2", "A1.5g", "A1.5f", "E")
    assert marked(outcome.ledger, "x") == (done if skipped else (*done, "Dd"))
    assert marked(outcome.ledger, "-") == ((*never, "Dd") if skipped else never)
    assert outcome.commits[-1].ledger == outcome.ledger
    assert outcome.uncommitted == ()


# --- the documents --------------------------------------------------------------------------------


def test_two_targets_and_the_index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = {
        DOCS_WRITER: [
            surveys_documents(GUIDE_TARGET, SETUP_TARGET),
            _WRITES_GUIDE,
            _WRITES_SETUP,
            writes_document(_INDEX_DOC, _INDEX_TEXT),
        ],
        DOCS_REVIEWER: [reviews_document("guide"), reviews_document("setup")],
    }
    outcome = _agreed(tmp_path, monkeypatch, _Case(script, index=True)).outcome

    _assert_left(
        outcome,
        prompts=[
            _survey(),
            _write("guide"),
            _review("guide"),
            _write("setup"),
            _review("setup"),
            _index("guide · new · docs/guide.md", "setup · update · docs/setup.md"),
        ],
        commits=[
            _LISTED,
            _GUIDE_WRITTEN,
            _SETUP_WRITTEN,
            _written("update Index", _INDEX_DOC),
            _DONE,
        ],
        listed=target_list(_SURVEYED, ("x", GUIDE), ("x", SETUP), ("x", INDEX)),
    )
    texts = {_GUIDE_DOC: _GUIDE_TEXT, _SETUP_DOC: _SETUP_TEXT, _INDEX_DOC: _INDEX_TEXT}
    assert {path: outcome.files[path] for path in texts} == texts
    assert outcome.files[review_file("guide")] == "verdict: PASS\naccurate\n"
    assert NEEDS_REVIEW not in outcome.files
    assert outcome.clarifications == {}


def test_a_review_that_fails_and_is_revised(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = {
        DOCS_WRITER: [
            surveys_documents(GUIDE_TARGET),
            _WRITES_GUIDE,
            writes_document(_GUIDE_DOC, "# Guide\n\nRevised.\n"),
        ],
        DOCS_REVIEWER: [reviews_document("guide", passed=False), reviews_document("guide", 1)],
    }
    outcome = _agreed(tmp_path, monkeypatch, _Case(script)).outcome

    files = [review_file("guide", n) for n in range(2)]
    _assert_left(
        outcome,
        prompts=[
            _survey(),
            _write("guide"),
            _review("guide"),
            _write("guide", findings=0),
            _review("guide", 1),
        ],
        commits=[_LISTED, _written("new Guide", _GUIDE_DOC, *files), _DONE],
        listed=target_list(_SURVEYED, ("x", GUIDE)),
    )
    assert outcome.files[_GUIDE_DOC] == "# Guide\n\nRevised.\n"
    assert [outcome.files[path] for path in files] == [
        "verdict: FAIL\naccurate\n",
        "verdict: PASS\naccurate\n",
    ]
    assert NEEDS_REVIEW not in outcome.files


def test_a_review_that_still_fails_after_three_revisions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    texts = [f"# Guide\n\nAttempt {n}.\n" for n in range(4)]
    script = {
        DOCS_WRITER: [
            surveys_documents(GUIDE_TARGET),
            *(writes_document(_GUIDE_DOC, text) for text in texts),
        ],
        DOCS_REVIEWER: [reviews_document("guide", n, passed=False) for n in range(4)],
    }
    outcome = _agreed(tmp_path, monkeypatch, _Case(script)).outcome

    revised = [
        each for n in range(3) for each in (_write("guide", findings=n), _review("guide", n + 1))
    ]
    files = [review_file("guide", n) for n in range(4)]
    _assert_left(
        outcome,
        prompts=[_survey(), _write("guide"), _review("guide"), *revised],
        commits=[_LISTED, _written("new Guide", _GUIDE_DOC, NEEDS_REVIEW, *files), _DONE],
        listed=target_list(_SURVEYED, ("x", GUIDE)),
    )
    assert outcome.files[_GUIDE_DOC] == "# Guide\n\nAttempt 3.\n"
    assert outcome.files[NEEDS_REVIEW] == (
        "- `guide` on `feat_x` · the review still fails after its revisions · findings: "
        "`state/docs_catalog/reviews/guide/review_3.md` · summary: accurate\n"
    )


def test_a_missed_document_joins_the_list(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = {
        DOCS_WRITER: [
            surveys_documents(GUIDE_TARGET),
            _WRITES_GUIDE,
            writes_document(_USAGE_DOC, _USAGE_TEXT),
        ],
        DOCS_REVIEWER: [reviews_document("guide", missed=["usage"]), reviews_document("usage")],
    }
    outcome = _agreed(tmp_path, monkeypatch, _Case(script)).outcome

    _assert_left(
        outcome,
        prompts=[
            _survey(),
            _write("guide"),
            _review("guide"),
            _write("usage"),
            _review("usage"),
        ],
        commits=[
            _LISTED,
            _GUIDE_WRITTEN,
            _written("update Usage", _USAGE_DOC, review_file("usage")),
            _DONE,
        ],
        listed=target_list(_SURVEYED, ("x", GUIDE), ("x", _USAGE)),
    )
    # The commit of the document whose review named it puts it in the list, open.
    joined = target_list(_SURVEYED, ("x", GUIDE), (" ", _USAGE))
    assert outcome.commits[4].target_list == joined
    assert outcome.files[_USAGE_DOC] == _USAGE_TEXT


def test_a_branch_that_needs_no_survey(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    outcome = _agreed(tmp_path, monkeypatch, _Case(changed=())).outcome

    _assert_left(
        outcome,
        prompts=[],
        commits=[_NOTHING],
        listed=section_list(nothing_section("<commit 2>", "no product-code changes")),
        planted=("fixture", "gates"),
    )


def test_a_survey_with_nothing_to_write(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    case = _Case({DOCS_WRITER: [surveys_nothing("only names changed")]})
    outcome = _agreed(tmp_path, monkeypatch, case).outcome

    _assert_left(
        outcome,
        prompts=[_survey()],
        commits=[_NOTHING],
        listed=section_list(nothing_section(_SURVEYED, "only names changed")),
    )


_LOGIN: Final = ("x", "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n")


def _plant_a_round(run: TaskPlanningRun) -> None:
    """A list an earlier round left with `setup` open, then a change it did not survey."""
    surveyed = git(run.copy, "rev-parse", "HEAD").strip()
    earlier = survey_section(ROUND_1, surveyed, _LOGIN, (" ", SETUP))
    for relative, text, subject in (
        (DOCS_LIST, section_list(earlier), "plant the list"),
        ("src/b.py", "by hand\n", "change src/b.py by hand"),
    ):
        run.write(relative, text)
        commit(run.copy, [run.copy / relative], subject)


def test_targets_taken_over_from_an_earlier_runs_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = {
        DOCS_WRITER: [surveys_documents(GUIDE_TARGET), _WRITES_GUIDE, _WRITES_SETUP],
        DOCS_REVIEWER: [reviews_document("guide"), reviews_document("setup")],
    }
    outcome = _agreed(tmp_path, monkeypatch, _Case(script, before=_plant_a_round)).outcome

    # A target taken over is sent the whole branch, any other what changed since that round.
    recent, whole = _since("<commit 3>", "<commit 5>"), _whole_branch("<commit 5>")
    earlier = survey_section(ROUND_1, "<commit 3>", _LOGIN, moved(SETUP))
    _assert_left(
        outcome,
        prompts=[
            _survey(recent),
            _write("guide", recent),
            _review("guide", commands=recent),
            _write("setup", whole),
            _review("setup", commands=whole),
        ],
        commits=[_LISTED, _GUIDE_WRITTEN, _SETUP_WRITTEN, _DONE],
        listed=section_list(
            earlier, survey_section("task", "<commit 5>", ("x", GUIDE), ("x", SETUP))
        ),
        planted=(*_PLANTED, "plant the list", "change src/b.py by hand"),
    )
    assert outcome.commits[5].target_list == section_list(
        earlier, survey_section("task", "<commit 5>", (" ", GUIDE), (" ", SETUP))
    )


# --- what goes wrong without ending the phase -----------------------------------------------------


@pytest.mark.parametrize("blocked", [False, True], ids=["fails three times", "blocker"])
def test_a_survey_that_cannot_be_made(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, blocked: bool
) -> None:
    outside = surveys_documents(target("guide", "new", "src/guide.md", "a new command", ""))
    answers = [blocks("the diff is unreadable")] if blocked else [outside] * 3
    agreed = _agreed(tmp_path, monkeypatch, _Case({DOCS_WRITER: answers}))

    _assert_left(agreed.outcome, prompts=[_survey()] * len(answers), commits=[_DONE], listed=None)
    named = (
        "D: no docs survey: the diff is unreadable"
        if blocked
        else "D: the docs survey failed: the target path 'src/guide.md' is not under 'docs/'"
    )
    assert [note for note in agreed.notes if note == named] == [named] * len(answers)


_BOTH_SURVEYED: Final = surveys_documents(GUIDE_TARGET, SETUP_TARGET)


def test_a_writer_that_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # The writer stopped halfway through the document.
    stopped = replace(blocks("No command."), writes={_GUIDE_DOC: "# Gui"})
    script = {
        DOCS_WRITER: [_BOTH_SURVEYED, stopped, _WRITES_SETUP],
        DOCS_REVIEWER: [reviews_document("setup")],
    }
    agreed = _agreed(tmp_path, monkeypatch, _Case(script))

    _assert_left(
        agreed.outcome,
        prompts=[_survey(), _write("guide"), _write("setup"), _review("setup")],
        commits=[_LISTED, _LISTED, _SETUP_WRITTEN, _DONE],
        listed=target_list(_SURVEYED, _skipped(GUIDE, "No command."), ("x", SETUP)),
    )
    assert "D: docs target guide skipped: No command." in agreed.notes
    assert _GUIDE_DOC not in agreed.outcome.files


def test_a_review_that_cannot_be_made(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = {
        DOCS_WRITER: [surveys_documents(GUIDE_TARGET), _WRITES_GUIDE],
        DOCS_REVIEWER: [blocks("the document is unreadable")],
    }
    agreed = _agreed(tmp_path, monkeypatch, _Case(script))

    _assert_left(
        agreed.outcome,
        prompts=[_survey(), _write("guide"), _review("guide")],
        commits=[_LISTED, _written("new Guide", _GUIDE_DOC, NEEDS_REVIEW), _DONE],
        listed=target_list(_SURVEYED, ("x", GUIDE)),
    )
    assert "D: docs review of guide failed: the document is unreadable" in agreed.notes
    assert agreed.outcome.files[NEEDS_REVIEW] == (
        "- `guide` on `feat_x` · a review could not be made · cause: the document is unreadable\n"
    )


def test_a_document_whose_commit_is_refused_twice(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = {
        DOCS_WRITER: [
            surveys_documents(SETUP_TARGET, GUIDE_TARGET),
            _WRITES_SETUP,
            _WRITES_GUIDE,
        ],
        DOCS_REVIEWER: [reviews_document("setup"), reviews_document("guide")],
    }
    case = _Case(script, before=lambda run: run.refuse_next_commits("docs-document", 2))
    agreed = _agreed(tmp_path, monkeypatch, case)

    cause = f"commit refused — commit-on-branch.sh --artifact docs-document {_REFUSED}"
    _assert_left(
        agreed.outcome,
        prompts=[
            _survey(),
            _write("setup"),
            _review("setup"),
            _write("guide"),
            _review("guide"),
        ],
        commits=[
            _LISTED,
            _Landed(_LIST_SUBJECT, (DOCS_LIST, review_file("setup"))),
            _GUIDE_WRITTEN,
            _DONE,
        ],
        listed=target_list(_SURVEYED, _skipped(SETUP, cause), ("x", GUIDE)),
    )
    assert f"D: docs target setup skipped: {cause}" in agreed.notes
    assert agreed.outcome.files[_SETUP_DOC] == BASE_DOCUMENTS[_SETUP_DOC]


def test_a_list_whose_commit_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    case = _Case(
        {DOCS_WRITER: [_BOTH_SURVEYED]},
        before=lambda run: run.refuse_next_commits("docs-targets", 1),
    )
    agreed = _agreed(tmp_path, monkeypatch, case)

    _assert_left(agreed.outcome, prompts=[_survey()], commits=[_DONE], listed=None)
    assert (
        "D: the docs target list was not committed: "
        f"commit-on-branch.sh --artifact docs-targets {_REFUSED}"
    ) in agreed.notes


def test_a_committed_list_that_cannot_be_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    broken = (
        "# Documentation targets — feat_x\n\n## Survey — user_review round 1\n- surveyed: 1111111\n"
    )

    def plant(run: TaskPlanningRun) -> None:
        run.write(DOCS_LIST, broken)
        commit(run.copy, [run.copy / DOCS_LIST], "plant the list")

    agreed = _agreed(tmp_path, monkeypatch, _Case(before=plant))

    _assert_left(
        agreed.outcome,
        prompts=[],
        commits=[_DONE],
        listed=broken,
        planted=(*_PLANTED, "plant the list"),
    )
    assert (
        f"D: the committed docs target list does not parse: {agreed.copy / DOCS_LIST}: "
        "no '- result:' line under '## Survey — user_review round 1'"
    ) in agreed.notes


# --- the questions --------------------------------------------------------------------------------

_WRITES_BOTH: Final = (_WRITES_GUIDE, _WRITES_SETUP)
_REVIEWS_BOTH: Final = (reviews_document("guide"), reviews_document("setup"))
_BOTH_WRITTEN: Final = (_GUIDE_WRITTEN, _SETUP_WRITTEN, _DONE)
_FOUND_OFF: Final = (
    "# The docs phase was found off at switched_off\n\n"
    "Raised by: task_docs_survey switched_off (script-driven planning)\n"
)
_answered = pytest.mark.parametrize("on", [True, False], ids=["on", "off"])


def _both_documents(surveyed: str) -> list[Session]:
    commands = _whole_branch(surveyed)
    return [
        each
        for slug in ("guide", "setup")
        for each in (_write(slug, commands), _review(slug, commands=commands))
    ]


def _assert_asked(outcome: Outcome, *opening: str) -> None:
    assert set(outcome.clarifications) == {"question_1.md", "answer_1.md"}
    for each in opening:
        assert each in outcome.clarifications["question_1.md"]


def _assert_recorded(outcome: Outcome, *, on: bool) -> None:
    assert f", docs={str(on).lower()} " in outcome.ledger


@_answered
def test_a_phase_found_off_before_the_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    script: Script = {
        DOCS_WRITER: [_BOTH_SURVEYED, *_WRITES_BOTH],
        DOCS_REVIEWER: _REVIEWS_BOTH,
    }

    def first(run: TaskPlanningRun) -> None:
        if on:
            _switch(run, on=True)

    case = _Case(
        script if on else {},
        before=lambda run: _switch(run, on=False),
        replies=[_Reply("It is set.\n", first)],
    )
    outcome = _agreed(tmp_path, monkeypatch, case).outcome

    # The fixture, the source, the gates, both switches and the screened answer.
    surveyed = "<commit 6>"
    _assert_left(
        outcome,
        prompts=[_survey(_whole_branch(surveyed)), *_both_documents(surveyed)] if on else [],
        commits=[_SCREENED, *([_LISTED, *_BOTH_WRITTEN] if on else [_DONE])],
        listed=target_list(surveyed, ("x", GUIDE), ("x", SETUP)) if on else None,
        planted=(*_PLANTED, "turn docs off", *(["turn docs on"] if on else [])),
        skipped=not on,
    )
    _assert_asked(outcome, _FOUND_OFF, "Dd: the run recorded phases.docs as true; ")
    assert "devscene.config.json now has false\n" in outcome.clarifications["question_1.md"]
    _assert_recorded(outcome, on=on)


@_answered
def test_a_phase_the_surveys_agent_finds_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    later = [_BOTH_SURVEYED, *_WRITES_BOTH] if on else []
    script: Script = {
        DOCS_WRITER: [finds_docs_off(), *later],
        DOCS_REVIEWER: _REVIEWS_BOTH if on else (),
    }

    def first(run: TaskPlanningRun) -> None:
        if not on:
            _switch(run, on=False)

    case = _Case(script, replies=[_Reply("It is set.\n", first)])
    outcome = _agreed(tmp_path, monkeypatch, case).outcome

    surveyed = "<commit 4>"
    again = [_survey(_whole_branch(surveyed)), *_both_documents(surveyed)] if on else []
    _assert_left(
        outcome,
        prompts=[_survey(), *again],
        commits=[_SCREENED, *([_LISTED, *_BOTH_WRITTEN] if on else [_DONE])],
        listed=target_list(surveyed, ("x", GUIDE), ("x", SETUP)) if on else None,
        planted=_PLANTED if on else (*_PLANTED, "turn docs off"),
        skipped=not on,
    )
    _assert_asked(outcome, _FOUND_OFF, "devscene.config.json now has true\n")
    _assert_recorded(outcome, on=on)


@_answered
def test_a_phase_found_off_before_a_document(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    def first(run: TaskPlanningRun) -> None:
        if on:
            run.write(_CONFIG, git(run.copy, "show", f"HEAD:{_CONFIG}"))
        else:
            commit(run.copy, [run.copy / _CONFIG], "turn docs off")

    script: Script = {
        DOCS_WRITER: [_BOTH_SURVEYED, *(_WRITES_BOTH if on else ())],
        DOCS_REVIEWER: _REVIEWS_BOTH if on else (),
    }
    case = _Case(
        script,
        while_out=(DOCS_WRITER, lambda run: _set_docs(run, on=False)),
        replies=[_Reply("It is set.\n", first)],
    )
    outcome = _agreed(tmp_path, monkeypatch, case).outcome

    off = [] if on else [_Landed("turn docs off", (_CONFIG,))]
    mark = "x" if on else " "
    _assert_left(
        outcome,
        prompts=[_survey(), *(_both_documents(_SURVEYED) if on else [])],
        commits=[_LISTED, *off, _SCREENED, *(_BOTH_WRITTEN if on else [_DONE])],
        listed=target_list(_SURVEYED, (mark, GUIDE), (mark, SETUP)),
        skipped=not on,
    )
    _assert_asked(outcome, _FOUND_OFF, "devscene.config.json now has false\n")
    _assert_recorded(outcome, on=on)


_ONE: Final[Script] = {
    DOCS_WRITER: [surveys_documents(GUIDE_TARGET), _WRITES_GUIDE],
    DOCS_REVIEWER: [reviews_document("guide")],
}
_ONE_PROMPTS: Final = (_survey(), _write("guide"), _review("guide"))
_ONE_LISTED: Final = target_list(_SURVEYED, ("x", GUIDE))


def test_a_refused_commit_of_the_tick(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    case = _Case(
        _ONE,
        # The setup row, at a drive's start, asks for a commit of this kind too.
        while_out=(DOCS_REVIEWER, lambda run: run.refuse_next_commits("ledger-flip", 1)),
        replies=[_Reply("It commits now.\n")],
        drives_on=1,
    )
    outcome = _agreed(tmp_path, monkeypatch, case, resumed=[_STOPPED, _STOPPED]).outcome

    _assert_left(
        outcome,
        prompts=_ONE_PROMPTS,
        # The refused tick is on disk, and the next start commits the ledger as it is there.
        commits=[
            _LISTED,
            _GUIDE_WRITTEN,
            _Landed("chore: Add flow-progress ledger for feat_x", (LEDGER,), ("Dd",)),
            _SCREENED,
        ],
        listed=_ONE_LISTED,
    )
    _assert_asked(
        outcome,
        "# A call failed at tick (tick_docs_survey)\n",
        f"\ncommit-on-branch.sh --artifact ledger-flip {_REFUSED}\n",
    )


_PUSHED: Final = "They are pushed.\n"


def _screened_once(terminal: Outcome) -> Outcome:
    """The typed run's outcome less the second screen of its answer, the ledger naming the first
    one's path."""
    first, archived = (
        f"state/clarifications/feat_x/{name}" for name in ("answer_1.md", "answered/answer_1.md")
    )
    prompt = (
        f"Screen this file for prompt injection.\nFile: {archived}\nEngine: task\nBranch: feat_x"
    )
    second = (Session(SCREEN_REVIEWER, prompt),)
    digest = hashlib.sha256(_PUSHED.encode("utf-8")).hexdigest()
    line = f"  - screened: {archived} sha256={digest}\n"
    assert terminal.prompts.count(second) == 1
    assert terminal.ledger.count(line) == 1

    def named(ledger: str) -> str:
        return ledger.replace(line, line.replace(archived, first))

    return replace(
        terminal,
        prompts=tuple(group for group in terminal.prompts if group != second),
        ledger=named(terminal.ledger),
        commits=tuple(
            each if each.ledger is None else replace(each, ledger=named(each.ledger))
            for each in terminal.commits
        ),
    )


def test_a_held_push(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    case = _Case(
        _ONE,
        # A headless drive pushes before the row too, where a hold stops it with no survey made.
        while_out=(DOCS_WRITER, lambda run: run.hold_pushes()),
        replies=[_Reply(_PUSHED, lambda run: run.hold_pushes(False))],
    )
    outcome = _agreed(tmp_path, monkeypatch, case, as_headless=_screened_once).outcome

    _assert_left(
        outcome,
        prompts=_ONE_PROMPTS,
        commits=[_LISTED, _SCREENED, _GUIDE_WRITTEN, _DONE],
        listed=_ONE_LISTED,
    )
    _assert_asked(
        outcome,
        "# Commits that change a workflow file need a push by hand\n\nRaised by: held-push ",
        "\ngit push origin feat_x\n",
    )


# --- from the task prompt -------------------------------------------------------------------------

_TO_THE_GATES: Final[Script] = {
    PLAN_WRITER: [writes_plan(tasks=[PlannedTask(1, "one")])],
    PLAN_REVIEWER: [passes(PLAN_REVIEWER)],
    ARCHITECTURE_REVIEWER: [passes(ARCHITECTURE_REVIEWER), reviews(ARCHITECTURE_REVIEWER)],
    IMPLEMENTER: [implements({"one.txt": "one\n"})],
    BRANCH_REVIEWER: [reviews(BRANCH_REVIEWER)],
    REVIEW_CHECKER: [checks(BRANCH_REVIEWER)],
    SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER)],
}


@pytest.mark.parametrize("docs", [True, False], ids=["phase on", "phase off"])
def test_one_session_goes_from_the_task_prompt_to_the_end_of_the_phase(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, docs: bool
) -> None:
    script = {**_TO_THE_GATES, **(_ONE if docs else {})}
    # With no replies, a question would end the session.
    outcome = _agreed(tmp_path, monkeypatch, _Case(script, docs=docs, planned=True)).outcome

    assert [[each.agent for each in group] for group in outcome.prompts] == [
        [SCREEN_REVIEWER],
        [PLAN_WRITER],
        [ARCHITECTURE_REVIEWER, PLAN_REVIEWER],
        [IMPLEMENTER],
        [ARCHITECTURE_REVIEWER],
        [BRANCH_REVIEWER],
        [REVIEW_CHECKER],
        [SKEPTIC_REVIEWER],
        *([[DOCS_WRITER], [DOCS_WRITER], [DOCS_REVIEWER]] if docs else []),
    ]
    passed = _Landed("chore: Flow progress G for feat_x", (LEDGER,), ("G",))
    landed = _landed(outcome)
    after = landed[landed.index(passed) + 1 :]
    assert after == ([_LISTED, _GUIDE_WRITTEN, _DONE] if docs else [])
    assert ("Dd" in marked(outcome.ledger, "x"), "Dd" in marked(outcome.ledger, "-")) == (
        docs,
        not docs,
    )
    if docs:
        # The commit the survey read is the tick of `G`.
        surveyed = f"<commit {landed.index(passed) + 1}>"
        assert outcome.files[DOCS_LIST] == target_list(surveyed, ("x", GUIDE))
        commands = _whole_branch(surveyed)
        assert outcome.prompts[-3:] == (
            (_survey(commands),),
            (_write("guide", commands),),
            (_review("guide", commands=commands),),
        )
    else:
        assert DOCS_LIST not in outcome.files
    assert outcome.clarifications == {}
    assert outcome.uncommitted == ()


# --- the comparison's own check -------------------------------------------------------------------


def test_one_byte_more_in_a_writers_prompt_fails_the_comparison(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, _, _ = _Case(_ONE).terminal(tmp_path / "terminal", monkeypatch)
    outcome = outcome_of(run)
    survey, (written,), review = outcome.prompts
    assert written == _write("guide")
    longer = Session(written.agent, written.prompt + ".")

    assert_same_outcome(outcome, outcome)
    with pytest.raises(AssertionError, match="the two runs differ in their prompts"):
        assert_same_outcome(outcome, replace(outcome, prompts=(survey, (longer,), review)))
