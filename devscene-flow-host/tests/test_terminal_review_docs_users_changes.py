"""The rule this file exists to enforce: the documentation phase of a user-review round typed in a
terminal neither discards nor commits a change the user made, at its end and when it is switched off
included, but for the cases named below. The review files and the task prompt are the exception: an
edit of one is screened, then committed alone.

Every case runs twice, in a run copy and with the main checkout as the worktree, but for a headless
round's takeover, which happens in a run copy. The round at work is the branch's second one, with
`RG` ticked and the first round's section in the target list. The survey names a new document and an
old one, each passes its first review, and the `INDEX` follows. The user has:
- changes the phase has no business with, all at once: a changed, a new, a deleted, a staged, a
  renamed and an ignored file, among the sources, among the documents and in the review folder of no
  target. They are made before the phase, or while one of its agents is out. The round asks nothing
  about them, whichever way the phase ends: after the last document, after a survey with nothing to
  write, after one that failed, over a committed list that does not parse, and switched off;
- changes of the phase's own files at each of those ends but the first, where the phase no longer
  touches them. They stay as they are;
- a change of a file the phase would put back or commit. The question names it, and is asked again
  while the change stands. The round goes on once the user committed the file or moved it away;
- a file open that a writer's answer names in place of its own document. It stays, where one the
  writer made is put back;
- an edited review file of this round or of the first one, or an edited task prompt, while a writer
  and while a reviewer is out, found safe, and found unsafe, which ends the round.

What cannot be told apart, in the order of the docstring of `host/docs_phase_changes.py`:
- An edit of the round's own section before its first commit is committed as the survey:
  `test_an_edit_of_the_survey_before_its_first_commit_is_committed_as_the_survey`.
- An entry skipped or added by hand, a tick on the target being worked on, an edit of a document
  while its writer is out or after it was interrupted, a line of the register in the round's own
  form and a file in a review folder: the cases of `_TAKEN`, each with what becomes of it, in
  `test_a_change_that_reads_as_the_rounds_own_is_taken_for_it`.
- A tick on a target whose commit was refused twice is taken back, and the target closed:
  `test_a_tick_on_a_refused_target_closes_it_as_skipped`.
- A version that is only staged is unstaged or replaced, and is in no commit:
  `test_a_version_that_is_only_staged_is_dropped`,
  `test_a_refused_commit_unstages_what_the_user_staged` and
  `test_a_list_put_back_takes_the_staged_one_with_it`.
Two more are not in that docstring:
- a file the user makes while a writer is out is deleted when the writer's answer names it in place
  of its own document:
  `test_a_file_the_user_makes_while_a_writer_is_out_is_lost_when_its_answer_names_it`;
- a headless round that takes over puts back or commits a change in these files without asking:
  `test_a_headless_round_that_takes_over_asks_about_nothing` and
  `test_a_headless_round_commits_a_tick_set_by_hand`.

Each case compares the bytes and the mode of every file, git's index and every commit's files with
literals; the text of the ledger, the run reports and the observations, the run's own records, is
left out. The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s
stand-in, where a reply after the user acted is given to the command typed again. Every expected
value is written from the task plan's rules, the graph and the commit-message policy, never taken
from the output of the code under test.

Deliberately not covered:
- Whose a file is, case by case: `test_docs_phase_changes.py` and `test_docs_list_changes.py`. The
  guard node by node: `test_terminal_docs_phase.py`.
- An edit of the ledger, which is the run's own.
- An interrupted step with no change of the user's: `test_terminal_review_docs_interruptions.py`.
- A list that `HEAD` does not hold: `test_terminal_docs_phase_users_changes.py`.
- The real commit wrapper: the `cli` suite's.
"""

import hashlib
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
    answers,
    review_file,
    scripted_answers,
)
from docs_drive_run import (
    BASE_DOCUMENTS,
    BASE_INDEX,
    GUIDE,
    GUIDE_TARGET,
    INDEX,
    ROUND_1,
    ROUND_2,
    SETUP,
    SETUP_TARGET,
    section_list,
    survey_section,
)
from fix_plan_drive_run import LEDGER, PAIRS, REVIEW
from review_docs_drive_run import PlantedSection
from round_fixtures import PASS_BODY, git
from round_planning_run import FINDING, RoundPlanningRun, gate_file, outcome_of
from round_planning_run import INDEX as FIX_PLAN
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    DOCS_LIST,
    OBSERVATIONS,
    PROMPT,
    REPORTS,
    AgentAnswer,
    answers_in_a_terminal,
    blocks,
    marked,
    reviews_document,
    set_aside_copies,
    surveys_documents,
    surveys_nothing,
    writes_document,
)
from terminal_docs_run import Action, SessionCut, drive_session, drive_session_until_killed

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_MY_COMMIT: Final = "my own commit"
# In every text the user writes, and in none of the round's.
_MARK: Final = "MINE"
# A lone carriage return and no last newline show whether the bytes were rewritten.
_MINE: Final = f"{_MARK}\r\nno newline at the end"
# The round writes no file with this mode.
_PRIVATE: Final = 0o600

_CONFIG: Final = "devscene.config.json"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_GUIDE_DOC: Final = "docs/guide.md"
_SETUP_DOC: Final = "docs/setup.md"
_USAGE_DOC: Final = "docs/usage.md"
_INDEX_DOC: Final = "docs/INDEX.md"
_REVIEWS: Final = "state/docs_catalog/reviews"
_SETUP_NOTE: Final = f"{_REVIEWS}/setup/note.md"
_AWAY: Final = "state/mine/kept.md"

_GUIDE_TEXT: Final = "# Guide\n\nThe new command.\n"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_USAGE_TEXT: Final = "# Usage\n\nThe new usage.\n"
_INDEX_TEXT: Final = "# Index\n\n- guide\n- setup\n"
# What an interrupted writer leaves, which the same writer started again never writes.
_HALF: Final = "# Guide\n\nHalf a gui"
_PASSED: Final = "verdict: PASS\naccurate\n"
_FAILED: Final = "verdict: FAIL\naccurate\n"
_KEPT: Final = "- `old` on `feat_w` · kept\n"
_MY_LINE: Final = f"{_KEPT}- {_MARK}\n"


# --- the agents -----------------------------------------------------------------------------------

# An agent handed out: `check-guide-0` is the review of `guide` whose file is `review_0.md`, and
# `revise-guide-0` the writer that is sent that file.
_Step: TypeAlias = str
_SCREEN: Final[_Step] = "screen"
_STEPS: Final[tuple[_Step, ...]] = (
    "survey",
    "write-guide",
    "check-guide-0",
    "write-setup",
    "check-setup-0",
    "index",
)
_FROM_SETUP: Final = _STEPS[3:]
# The number each of them has in a whole phase, counted from 1.
_SURVEY_OUT: Final = 1
_WRITER_OUT: Final = 2
_REVIEWER_OUT: Final = 3
_SETUPS_REVIEWER_OUT: Final = 5
_INDEX_OUT: Final = 6

_ANSWERS: Final[Mapping[_Step, AgentAnswer]] = {
    "survey": surveys_documents(GUIDE_TARGET, SETUP_TARGET),
    "write-guide": writes_document(_GUIDE_DOC, _GUIDE_TEXT),
    "check-guide-0": reviews_document("guide"),
    "check-guide-1": reviews_document("guide", 1),
    "write-setup": writes_document(_SETUP_DOC, _SETUP_TEXT),
    "check-setup-0": reviews_document("setup"),
    "write-usage": writes_document(_USAGE_DOC, _USAGE_TEXT),
    "check-usage-0": reviews_document("usage"),
    "index": writes_document(_INDEX_DOC, _INDEX_TEXT),
}
_Answers: TypeAlias = Mapping[_Step, AgentAnswer]


def _step(session: Session) -> _Step:
    """Read from the prompt, so an agent started for another document is another step."""
    prompt = session.prompt
    if session.agent == SCREEN_REVIEWER:
        return _SCREEN
    if session.agent == DOCS_REVIEWER:
        found = re.search(rf"^findings_path: {_REVIEWS}/(\w+)/review_(\d+)\.md$", prompt, re.M)
        assert found is not None, prompt
        return f"check-{found[1]}-{found[2]}"
    assert session.agent == DOCS_WRITER, session
    if prompt.startswith("mode: survey\n"):
        return "survey"
    named = re.search(r"^Target: action: \w+, doc_slug: (\w+), ", prompt, re.M)
    assert named is not None, prompt
    if named[1] == "index":
        return "index"
    failed = re.search(rf"^findings_file: {_REVIEWS}/\w+/review_(\d+)\.md$", prompt, re.M)
    return f"write-{named[1]}" if failed is None else f"revise-{named[1]}-{failed[1]}"


def _steps(run: RoundPlanningRun) -> list[_Step]:
    return [_step(each) for each in run.started]


def _screened(run: RoundPlanningRun) -> list[str]:
    """The files the screen's reviewer was asked about, in order."""
    prompts = [each.prompt for each in run.started if each.agent == SCREEN_REVIEWER]
    return [prompt.splitlines()[1].removeprefix("File: ") for prompt in prompts]


def _script(steps: Sequence[_Step], other: _Answers | None = None) -> dict[str, list[AgentAnswer]]:
    """The agents' answers for `steps`, those of `other` in place of their own."""
    script: dict[str, list[AgentAnswer]] = {}
    for step in steps:
        agent = DOCS_REVIEWER if step.startswith("check-") else DOCS_WRITER
        script.setdefault(agent, []).append((other or {}).get(step) or _ANSWERS[step])
    return script


# --- the files, as literals -----------------------------------------------------------------------

# Where the user's changes the phase has no business with are.
_PLACES: Final = ("src", "docs", f"{_REVIEWS}/other")
_WORK: Final = {
    **{f"{place}/.gitignore": "*.log\n" for place in _PLACES},
    **{f"{place}/changed.md": "changed\n" for place in _PLACES},
    **{f"{place}/deleted.md": "deleted\n" for place in _PLACES},
    **{f"{place}/staged.md": "staged\n" for place in _PLACES},
    **{f"{place}/old.md": f"a file of {place} the user renames\n" for place in _PLACES},
    NEEDS_REVIEW: _KEPT,
}
_ROUNDS_PLAN: Final = (
    "# User-review fix plan\n\nDraft 0.\n\n### 1. Fix 1\n"
    "\n## Phase 2 Readiness — Ordered Fix List\n\n"
    "1. [x] **Finding 1** — Fix 1 _(layer: general)_\n"
)

# The planted commits are the fixture, the source, `_WORK`, the first round's section, the source
# again and the round. Each survey read the commit before its own section's.
_PLANTED_COMMITS: Final = 6
_LOGIN: Final = "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n"
_MY_LOGIN: Final = _LOGIN.replace("a new page", _MARK)


def _older(login: str = _LOGIN) -> str:
    return survey_section(ROUND_1, "<commit 3>", ("x", login))


def _list(*entries: tuple[str, str], surveyed: int = _PLANTED_COMMITS, login: str = _LOGIN) -> str:
    """The first round's section and this round's. `surveyed` is the place of the commit the survey
    read."""
    own = survey_section(ROUND_2, f"<commit {surveyed}>", *entries)
    return section_list(_older(login), own)


_OLDER_LIST: Final = section_list(_older())
_PLANTED: Final[Mapping[str, str]] = {
    **_WORK,
    **BASE_DOCUMENTS,
    _INDEX_DOC: BASE_INDEX,
    "src/a.py": "changed after survey 1\n",
    PROMPT: "# Task\n",
    REVIEW: "1. The button is off centre\n",
    FIX_PLAN: _ROUNDS_PLAN,
    FINDING: "### 1. Fix 1\n\nDraft 0.\n",
    _REVIEW_2: "1. The label is cut\n",
    "state/user_reviews/feat_x_fix_plan_2.md": _ROUNDS_PLAN,
    "state/user_reviews/feat_x_fix_plan_2/finding_1.md": "### 1. Fix 1\n\nDraft 0.\n",
    gate_file(ARCHITECTURE_REVIEWER, number=2): PASS_BODY,
    DOCS_LIST: _OLDER_LIST,
}

_ALL_WRITTEN: Final = (("x", GUIDE), ("x", SETUP), ("x", INDEX))
_OPEN_LIST: Final = _list((" ", GUIDE), (" ", SETUP))
_ONE_WRITTEN: Final = _list(("x", GUIDE), (" ", SETUP))

_SURVEYED: Final[Mapping[str, str]] = {**_PLANTED, DOCS_LIST: _OPEN_LIST}
_GUIDE_READY: Final[Mapping[str, str]] = {
    **_SURVEYED,
    _GUIDE_DOC: _GUIDE_TEXT,
    review_file("guide"): _PASSED,
}
_GUIDE_SAVED: Final[Mapping[str, str]] = {**_GUIDE_READY, DOCS_LIST: _ONE_WRITTEN}
_SETUP_READY: Final[Mapping[str, str]] = {
    **_GUIDE_SAVED,
    _SETUP_DOC: _SETUP_TEXT,
    review_file("setup"): _PASSED,
}
_DONE: Final[Mapping[str, str]] = {
    **_SETUP_READY,
    DOCS_LIST: _list(*_ALL_WRITTEN),
    _INDEX_DOC: _INDEX_TEXT,
}


def _with(files: Mapping[str, str], changed: Mapping[str, str | None]) -> dict[str, str]:
    """`None` is a file that is not there."""
    return {path: text for path, text in {**files, **changed}.items() if text is not None}


# --- the commits, as literals ---------------------------------------------------------------------

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]


def _written(subject: str, *files: str) -> _Commit:
    return f"docs: {subject}", tuple(sorted((*files, DOCS_LIST)))


_LIST_SUBJECT: Final = "chore: Record docs targets for feat_x"
_LISTED: Final[_Commit] = (_LIST_SUBJECT, (DOCS_LIST,))
_COMMIT_GUIDE: Final = _written("new Guide", _GUIDE_DOC, review_file("guide"))
_COMMIT_SETUP: Final = _written("update Setup", _SETUP_DOC, review_file("setup"))
_COMMIT_USAGE: Final = _written("update Usage", _USAGE_DOC, review_file("usage"))
_COMMIT_INDEX: Final = _written("update Index", _INDEX_DOC)
_TICKED: Final[_Commit] = ("chore: Flow progress R5d for feat_x", (LEDGER,))
_AFTER_GUIDE: Final = (_COMMIT_SETUP, _COMMIT_INDEX, _TICKED)
_ALL_COMMITS: Final = (_LISTED, _COMMIT_GUIDE, *_AFTER_GUIDE)
# A screened answer or input file adds a line to the ledger.
_SCREENED: Final[_Commit] = ("chore: Flow progress R0 for feat_x", (LEDGER,))


def _rescreened(path: str) -> _Commit:
    return "chore: Commit re-screened input edit for feat_x", (path,)


# --- the round ------------------------------------------------------------------------------------

_in_every_checkout: Final = pytest.mark.parametrize(
    "main_checkout", [False, True], ids=["run-copy", "main-checkout"]
)


def _planted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    main_checkout: bool,
    *,
    restores: bool = True,
) -> RoundPlanningRun:
    run = RoundPlanningRun(
        tmp_path, monkeypatch, docs=True, index=True, main_checkout=main_checkout
    )
    assert (run.main_repo == run.copy) == main_checkout
    if restores:
        run.restore_at_start()
    for relative, text in _WORK.items():
        run.write(relative, text)
    run.commit(*_WORK)
    first_round = PlantedSection(ROUND_1, (("x", _LOGIN),))
    run.plant_gated(prompt="# Task\n", number=2, sections=[first_round])
    return run


def _drive(
    run: RoundPlanningRun,
    steps: Sequence[_Step],
    *,
    other: _Answers | None = None,
    replies: Sequence[str] = (),
    while_out: Mapping[int, Callable[[], None]] | None = None,
    cut: SessionCut | None = None,
) -> Action:
    """To the commit that resolves `R5d`, or to what ends the round before it."""
    script = answers_in_a_terminal(_script(steps, other))
    with run.stops_after("R5d"):
        return drive_session(
            run, "user_review", script, replies=replies, while_out=while_out, cut=cut
        )


def _assert_ended(action: Action) -> None:
    assert (action.kind, action.reason) == ("stopped", "stop"), action


def _asked(run: RoundPlanningRun) -> list[str]:
    """Every question of the round, answered or not."""
    return sorted(path.name for path in (run.copy / PAIRS).rglob("question_*.md"))


def _assert_left(
    run: RoundPlanningRun,
    *,
    commits: Sequence[_Commit],
    files: Mapping[str, str],
    status: Sequence[str] = (),
) -> None:
    """`commits` are those after the planted ones, oldest first, `files` every file on disk but the
    planted configuration and scripts, the ignored files and the run's own records, and `status`
    what `git status` says of the working tree and the index."""
    outcome = outcome_of(run)
    planted = outcome.commits[:_PLANTED_COMMITS]
    assert [each.subject for each in planted] == ["fixture"] * _PLANTED_COMMITS
    landed = outcome.commits[_PLANTED_COMMITS:]
    assert [(each.subject, each.files) for each in landed] == list(commits)
    assert [each.body for each in landed] == [""] * len(commits)
    assert sorted(outcome.uncommitted) == sorted(status)
    listed = git(run.copy, "ls-files", "--cached", "--others", "--exclude-standard").splitlines()
    ours = {".gitignore", _CONFIG, LEDGER, REPORTS, OBSERVATIONS}
    kept = [
        path
        for path in dict.fromkeys(listed)
        if path not in ours and not path.startswith("bin/") and run.exists(path)
    ]
    assert {path: _placed(run, _text(run, path)) for path in kept} == dict(files)
    assert [path for path in kept if _mode(run, path) & 0o111] == []
    assert set_aside_copies(run) == {}


def _text(run: RoundPlanningRun, relative: str) -> str:
    """With its line endings as they are."""
    return (run.copy / relative).read_bytes().decode("utf-8")


def _mode(run: RoundPlanningRun, relative: str) -> int:
    return (run.copy / relative).stat().st_mode & 0o777


def _assert_blob(run: RoundPlanningRun, revision: str, text: str) -> None:
    """`revision` is `<commit>:<path>`, or `:<path>` for git's index. The id is git's own of the
    bytes, so no line ending is lost on the way."""
    data = text.encode("utf-8")
    expected = hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()
    assert git(run.copy, "rev-parse", revision).strip() == expected


def _assert_docs_entry(run: RoundPlanningRun, mark: str) -> None:
    """What `HEAD`'s ledger has at `R5d`."""
    assert "R5d" in marked(git(run.copy, "show", f"HEAD:{LEDGER}"), mark)


def _commits_adding_my_mark(run: RoundPlanningRun) -> list[str]:
    """The subject of each commit after the planted ones that adds a line of the user's."""
    found = []
    for sha in git(run.copy, "log", "--reverse", "--format=%H").splitlines()[_PLANTED_COMMITS:]:
        lines = git(run.copy, "show", "--format=", "--no-renames", sha).splitlines()
        if any(line.startswith("+") and _MARK in line for line in lines):
            found.append(git(run.copy, "show", "-s", "--format=%s", sha).strip())
    return found


def _real(run: RoundPlanningRun, text: str) -> str:
    """`text` with the id of each commit it names by its place."""
    ids = git(run.copy, "log", "--reverse", "--format=%H").splitlines()
    return re.sub(r"<commit (\d+)>", lambda found: ids[int(found[1]) - 1], text)


def _placed(run: RoundPlanningRun, text: str) -> str:
    """The reverse of `_real`."""
    for place, sha in enumerate(git(run.copy, "log", "--reverse", "--format=%H").splitlines(), 1):
        text = text.replace(sha, f"<commit {place}>")
    return text


def _writes_mine(run: RoundPlanningRun, relative: str, text: str) -> None:
    run.write(relative, _real(run, text))
    (run.copy / relative).chmod(_PRIVATE)


def _commits_alone(run: RoundPlanningRun, relative: str, subject: str) -> _Commit:
    """The user's commit of one file, which leaves what else is staged as it is."""
    git(run.copy, "add", "--", relative)
    git(run.copy, "commit", "-q", "-m", subject, "--only", "--", relative)
    return subject, (relative,)


# --- changes the phase has no business with -------------------------------------------------------

_MY_STATUS: Final = (
    *(f" M {place}/changed.md" for place in _PLACES),
    *(f" D {place}/deleted.md" for place in _PLACES),
    *(f"M  {place}/staged.md" for place in _PLACES),
    *(f"R  {place}/old.md -> {place}/renamed.md" for place in _PLACES),
    *(f"?? {place}/new.md" for place in _PLACES),
)


def _makes_my_changes(run: RoundPlanningRun) -> None:
    for place in _PLACES:
        for name in ("changed.md", "staged.md", "new.md", "ignored.log"):
            _writes_mine(run, f"{place}/{name}", _MINE)
        (run.copy / place / "deleted.md").unlink()
        git(run.copy, "add", "--", f"{place}/staged.md")
        git(run.copy, "mv", f"{place}/old.md", f"{place}/renamed.md")


def _assert_mine_stand(
    run: RoundPlanningRun, *, commits: Sequence[_Commit], files: Mapping[str, str]
) -> None:
    """As `_assert_left`, with the user's changes on top of `files`."""
    changed = dict(files)
    for place in _PLACES:
        del changed[f"{place}/deleted.md"]
        changed[f"{place}/renamed.md"] = changed.pop(f"{place}/old.md")
        changed |= {f"{place}/{name}": _MINE for name in ("changed.md", "staged.md", "new.md")}
    _assert_left(run, commits=commits, files=changed, status=_MY_STATUS)
    for place in _PLACES:
        assert _text(run, f"{place}/ignored.log") == _MINE
        for name in ("changed.md", "staged.md", "new.md", "ignored.log"):
            assert _mode(run, f"{place}/{name}") == _PRIVATE
        _assert_blob(run, f":{place}/staged.md", _MINE)
        _assert_blob(run, f":{place}/changed.md", "changed\n")
        _assert_blob(run, f":{place}/renamed.md", _WORK[f"{place}/old.md"])
    assert _commits_adding_my_mark(run) == []


@_in_every_checkout
@pytest.mark.parametrize(
    "out",
    [0, _SURVEY_OUT, _WRITER_OUT, _REVIEWER_OUT, _INDEX_OUT],
    ids=["before-the-phase", "survey-out", "writer-out", "reviewer-out", "index-out"],
)
def test_changes_the_phase_has_no_business_with_stay_as_the_user_has_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, out: int, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    if not out:
        _makes_my_changes(run)

    _assert_ended(_drive(run, _STEPS, while_out={out: lambda: _makes_my_changes(run)}))

    _assert_mine_stand(run, commits=_ALL_COMMITS, files=_DONE)
    _assert_docs_entry(run, "x")
    assert _steps(run) == list(_STEPS)
    assert _asked(run) == []


# --- the other ends of the phase ------------------------------------------------------------------

_BROKEN_LIST: Final = "# Documentation targets — feat_x\n\n## Survey — task\n- surveyed: 1111111\n"
_NOTHING_LIST: Final = section_list(
    _older(),
    f"## Survey — {ROUND_2}\n- surveyed: <commit {_PLANTED_COMMITS}>\n"
    "- result: none\n- reason: only names changed\n",
)
_LISTS_BROKEN: Final[_Commit] = ("break the list", (DOCS_LIST,))
_TURNED_OFF: Final[_Commit] = ("turn docs off", (_CONFIG,))


def _turns_docs_off(run: RoundPlanningRun) -> None:
    config = run.read(_CONFIG)
    assert config.count('"docs": true') == 1, config
    run.write(_CONFIG, config.replace('"docs": true', '"docs": false'))
    assert _commits_alone(run, _CONFIG, _TURNED_OFF[0]) == _TURNED_OFF


def _breaks_the_list(run: RoundPlanningRun) -> None:
    run.write(DOCS_LIST, _BROKEN_LIST)
    assert _commits_alone(run, DOCS_LIST, _LISTS_BROKEN[0]) == _LISTS_BROKEN


@dataclass(frozen=True)
class _Ending:
    """`first` acts on the planted round. With `off_at` the phase is switched off while that agent
    is out, `0` for before the phase, and the answer leaves it off. `commits` are those of the whole
    phase and `files` the ones at its end that are not `_PLANTED`'s."""

    name: str
    steps: tuple[_Step, ...]
    commits: tuple[_Commit, ...]
    files: Mapping[str, str] = field(default_factory=dict)
    other: _Answers = field(default_factory=dict)
    first: Callable[[RoundPlanningRun], None] | None = None
    off_at: int | None = None

    @property
    def left(self) -> dict[str, str]:
        return {**_PLANTED, **self.files}

    def drive(
        self, run: RoundPlanningRun, changes: Callable[[RoundPlanningRun], None], *, before: bool
    ) -> None:
        """To the end of the phase. `changes` acts before the phase, or else while its last agent is
        out, or at the question about the switched-off phase."""
        if self.first is not None:
            self.first(run)
        if self.off_at == 0:
            _turns_docs_off(run)
        if before:
            changes(run)
        if self.off_at is None:
            acts = {} if before else {len(self.steps): lambda: changes(run)}
            _assert_ended(_drive(run, self.steps, other=self.other, while_out=acts))
            assert _asked(run) == []
        else:
            off = {self.off_at: lambda: _turns_docs_off(run)}
            action = _drive(run, self.steps, while_out=off)
            assert action.kind == "ask", action
            [(question, _)] = action.questions
            title = "# The docs phase was found off at switched_off\n"
            assert question.read_text(encoding="utf-8").startswith(title)
            if not before:
                changes(run)
            _assert_ended(_drive(run, (), replies=["Without them.\n"]))
            assert _asked(run) == ["question_1.md"]
        _assert_docs_entry(run, "x" if self.off_at is None else "-")
        assert [step for step in _steps(run) if step != _SCREEN] == list(self.steps)


_NOTHING_TO_WRITE: Final = _Ending(
    "nothing-to-write",
    ("survey",),
    # The commit of an empty survey carries the tick.
    ((_LIST_SUBJECT, (DOCS_LIST, LEDGER)),),
    {DOCS_LIST: _NOTHING_LIST},
    other={"survey": surveys_nothing("only names changed")},
)
_FAILED_SURVEY: Final = _Ending(
    "failed-survey",
    ("survey",),
    (_TICKED,),
    other={"survey": blocks("the diff is unreadable")},
)
_LIST_DOES_NOT_PARSE: Final = _Ending(
    "list-does-not-parse",
    (),
    (_LISTS_BROKEN, _TICKED),
    {DOCS_LIST: _BROKEN_LIST},
    first=_breaks_the_list,
)
_OFF_BEFORE_THE_SURVEY: Final = _Ending(
    "off-before-the-survey", (), (_TURNED_OFF, _SCREENED, _TICKED), off_at=0
)
_OFF_BETWEEN_DOCUMENTS: Final = _Ending(
    "off-between-two-documents",
    _STEPS[:3],
    (_LISTED, _TURNED_OFF, _COMMIT_GUIDE, _SCREENED, _TICKED),
    _GUIDE_SAVED,
    off_at=_REVIEWER_OUT,
)


def _ending(end: _Ending, *, before: bool) -> object:
    return pytest.param(end, before, id=f"{end.name}-{'before' if before else 'between-calls'}")


@_in_every_checkout
@pytest.mark.parametrize(
    ("end", "before"),
    [
        _ending(_NOTHING_TO_WRITE, before=True),
        _ending(_NOTHING_TO_WRITE, before=False),
        _ending(_FAILED_SURVEY, before=True),
        _ending(_FAILED_SURVEY, before=False),
        # No agent is out and nothing is asked, so there is one call.
        _ending(_LIST_DOES_NOT_PARSE, before=True),
        _ending(_OFF_BEFORE_THE_SURVEY, before=True),
        _ending(_OFF_BEFORE_THE_SURVEY, before=False),
        _ending(_OFF_BETWEEN_DOCUMENTS, before=True),
        _ending(_OFF_BETWEEN_DOCUMENTS, before=False),
    ],
)
def test_changes_the_phase_has_no_business_with_stay_at_each_of_its_ends(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    end: _Ending,
    before: bool,
    main_checkout: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)

    end.drive(run, _makes_my_changes, before=before)

    _assert_mine_stand(run, commits=end.commits, files=end.left)


_MY_REASON: Final = SETUP.replace("a flag was renamed", _MARK)


@_in_every_checkout
@pytest.mark.parametrize(
    ("end", "before", "my_list"),
    [
        # An edited list would be asked about before the commit of the empty survey.
        pytest.param(_NOTHING_TO_WRITE, False, None, id="nothing-to-write"),
        pytest.param(_FAILED_SURVEY, False, section_list(_older(_MY_LOGIN)), id="failed-survey"),
        pytest.param(_LIST_DOES_NOT_PARSE, True, f"{_BROKEN_LIST}{_MARK}\n", id="list"),
        pytest.param(
            _OFF_BEFORE_THE_SURVEY, False, section_list(_older(_MY_LOGIN)), id="off-before"
        ),
        pytest.param(
            _OFF_BETWEEN_DOCUMENTS,
            False,
            _list(("x", GUIDE), (" ", _MY_REASON)),
            id="off-between",
        ),
    ],
)
def test_changes_of_the_phases_own_files_stay_where_it_ends_without_them(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    end: _Ending,
    before: bool,
    my_list: str | None,
    main_checkout: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    mine = {_SETUP_DOC: _MINE, _INDEX_DOC: _MINE, NEEDS_REVIEW: _MY_LINE, _SETUP_NOTE: _MINE}
    if my_list is not None:
        mine[DOCS_LIST] = my_list

    def changes(run: RoundPlanningRun) -> None:
        for path, text in mine.items():
            _writes_mine(run, path, text)
        git(run.copy, "add", "--", _INDEX_DOC)

    end.drive(run, changes, before=before)

    status = [f" M {_SETUP_DOC}", f"M  {_INDEX_DOC}", f" M {NEEDS_REVIEW}", f"?? {_SETUP_NOTE}"]
    if my_list is not None:
        status.append(f" M {DOCS_LIST}")
    _assert_left(run, commits=end.commits, files={**end.left, **mine}, status=status)
    assert {path: _mode(run, path) for path in mine} == dict.fromkeys(mine, _PRIVATE)
    _assert_blob(run, f":{_INDEX_DOC}", _MINE)
    assert _commits_adding_my_mark(run) == []


# --- changes the phase would put back or commit ---------------------------------------------------


@dataclass(frozen=True)
class _Rest:
    """What comes once the user acted: the agents still to go out, their commits, and the files at
    the end that are not those of `_DONE`."""

    left: tuple[_Step, ...]
    commits: tuple[_Commit, ...]
    files: Mapping[str, str | None] = field(default_factory=dict)
    status: tuple[str, ...] = ()


@dataclass(frozen=True)
class _Change:
    """The user's `text` at `path`, written before the phase or, with `out`, while that agent is.
    With `cut` the session ended at that agent, which had left half of its document, and the change
    is made after.

    `steps` and `commits` are the agents and the commits up to the question, `files` every file on
    disk then but the user's, and `others` the status lines but the user's, which is `mark`.
    `on_disk` is what the file holds then, where the round wrote to it too."""

    name: str
    path: str
    text: str
    mark: str
    committed: _Rest
    moved: _Rest
    out: int = 0
    cut: bool = False
    staged: bool = False
    steps: tuple[_Step, ...] = _STEPS[:1]
    commits: tuple[_Commit, ...] = (_LISTED,)
    files: Mapping[str, str] = field(default_factory=lambda: _SURVEYED)
    others: tuple[str, ...] = ()
    on_disk: str | None = None

    def makes(self, run: RoundPlanningRun) -> None:
        _writes_mine(run, self.path, self.text)
        if self.staged:
            git(run.copy, "add", "--", self.path)

    def drive(self, run: RoundPlanningRun) -> Action:
        """Up to the question."""
        if self.cut:
            half = replace(_ANSWERS["write-guide"], writes={_GUIDE_DOC: _HALF})
            cut = SessionCut(self.out, wrote=True)
            _drive(run, self.steps, other={"write-guide": half}, cut=cut)
        if self.cut or not self.out:
            self.makes(run)
            return _drive(run, () if self.cut else self.steps)
        return _drive(run, self.steps, while_out={self.out: lambda: self.makes(run)})


_ORDINARY: Final = _Rest(_STEPS[1:], _ALL_COMMITS[1:])
_ORDINARY_FROM_SETUP: Final = _Rest(_FROM_SETUP, (_COMMIT_GUIDE, *_AFTER_GUIDE))
_GUIDE_UNCOMMITTED: Final = (f"?? {_GUIDE_DOC}", f"?? {review_file('guide')}")
_SETUP_UNCOMMITTED: Final = (f" M {_SETUP_DOC}", f"?? {review_file('setup')}")
# The document no longer is the one the review passed, so it is written and reviewed again.
_GUIDE_REVIEWS: Final = (review_file("guide"), review_file("guide", 1))
_GUIDE_AGAIN: Final = ("write-guide", "check-guide-1", *_FROM_SETUP)
_SECOND_REVIEW: Final = {review_file("guide", 1): _PASSED}
# The survey reads the commit of the last answer's screen: after the planted commits there are the
# first answer's, the user's own where there is one, and the second answer's.
_SURVEYED_AFTER_MINE: Final = _PLANTED_COMMITS + 3
_SURVEYED_AFTER_MOVING: Final = _PLANTED_COMMITS + 2

_CHANGES: Final = (
    # Before the survey, and before the list's first commit.
    _Change(
        name="an-older-section-before-the-survey",
        path=DOCS_LIST,
        text=section_list(_older(_MY_LOGIN)),
        mark=" M",
        steps=(),
        commits=(),
        files=_PLANTED,
        committed=_Rest(
            _STEPS,
            _ALL_COMMITS,
            {DOCS_LIST: _list(*_ALL_WRITTEN, surveyed=_SURVEYED_AFTER_MINE, login=_MY_LOGIN)},
        ),
        moved=_Rest(
            _STEPS,
            _ALL_COMMITS,
            {DOCS_LIST: _list(*_ALL_WRITTEN, surveyed=_SURVEYED_AFTER_MOVING)},
        ),
    ),
    _Change(
        name="an-older-section-while-the-survey-is-out",
        path=DOCS_LIST,
        text=section_list(_older(_MY_LOGIN)),
        mark=" M",
        out=_SURVEY_OUT,
        commits=(),
        files=_PLANTED,
        on_disk=_list((" ", GUIDE), (" ", SETUP), login=_MY_LOGIN),
        # The user's commit holds the survey too.
        committed=_Rest(
            _STEPS[1:], _ALL_COMMITS[1:], {DOCS_LIST: _list(*_ALL_WRITTEN, login=_MY_LOGIN)}
        ),
        # The survey went away with the file.
        moved=_Rest(
            _STEPS,
            _ALL_COMMITS,
            {DOCS_LIST: _list(*_ALL_WRITTEN, surveyed=_SURVEYED_AFTER_MOVING)},
        ),
    ),
    _Change(
        name="a-draft-at-a-targets-path",
        path=_GUIDE_DOC,
        text=_MINE,
        mark="??",
        committed=_Rest(
            _STEPS[1:],
            (_written("update Guide", _GUIDE_DOC, review_file("guide")), *_AFTER_GUIDE),
        ),
        moved=_ORDINARY,
    ),
    _Change(
        name="a-document-before-its-writer",
        path=_SETUP_DOC,
        text=_MINE,
        mark=" M",
        out=_SURVEY_OUT,
        committed=_ORDINARY,
        moved=_ORDINARY,
    ),
    _Change(
        name="a-staged-document-before-its-writer",
        path=_SETUP_DOC,
        text=_MINE,
        mark="M ",
        out=_SURVEY_OUT,
        staged=True,
        committed=_ORDINARY,
        moved=_ORDINARY,
    ),
    _Change(
        name="the-next-document-before-a-commit",
        path=_SETUP_DOC,
        text=_MINE,
        mark=" M",
        out=_REVIEWER_OUT,
        steps=_STEPS[:3],
        files=_GUIDE_READY,
        others=_GUIDE_UNCOMMITTED,
        committed=_ORDINARY_FROM_SETUP,
        moved=_ORDINARY_FROM_SETUP,
    ),
    _Change(
        name="a-document-after-its-review",
        path=_GUIDE_DOC,
        text=f"{_GUIDE_TEXT}{_MINE}",
        mark="??",
        out=_REVIEWER_OUT,
        steps=_STEPS[:3],
        files=_GUIDE_READY,
        others=_GUIDE_UNCOMMITTED[1:],
        committed=_Rest(
            _GUIDE_AGAIN,
            (_written("update Guide", _GUIDE_DOC, *_GUIDE_REVIEWS), *_AFTER_GUIDE),
            _SECOND_REVIEW,
        ),
        moved=_Rest(
            _GUIDE_AGAIN,
            (_written("new Guide", _GUIDE_DOC, *_GUIDE_REVIEWS), *_AFTER_GUIDE),
            _SECOND_REVIEW,
        ),
    ),
    _Change(
        name="the-index",
        path=_INDEX_DOC,
        text=_MINE,
        mark=" M",
        out=_SETUPS_REVIEWER_OUT,
        steps=_STEPS[:5],
        commits=(_LISTED, _COMMIT_GUIDE),
        files=_SETUP_READY,
        others=_SETUP_UNCOMMITTED,
        committed=_Rest(("index",), _AFTER_GUIDE),
        moved=_Rest(("index",), _AFTER_GUIDE),
    ),
    _Change(
        name="a-line-in-the-register",
        path=NEEDS_REVIEW,
        text=_MY_LINE,
        mark=" M",
        out=_SURVEY_OUT,
        committed=replace(_ORDINARY, files={NEEDS_REVIEW: _MY_LINE}),
        moved=_ORDINARY,
    ),
    _Change(
        name="a-note-in-a-review-folder",
        path=_SETUP_NOTE,
        text=_MINE,
        mark="??",
        out=_SURVEY_OUT,
        committed=replace(_ORDINARY, files={_SETUP_NOTE: _MINE}),
        moved=_ORDINARY,
    ),
    _Change(
        name="a-word-in-the-rounds-section",
        path=DOCS_LIST,
        text=_list((" ", GUIDE), (" ", _MY_REASON)),
        mark=" M",
        out=_WRITER_OUT,
        steps=_STEPS[:3],
        files=_GUIDE_READY,
        others=_GUIDE_UNCOMMITTED,
        committed=replace(
            _ORDINARY_FROM_SETUP,
            files={DOCS_LIST: _list(("x", GUIDE), ("x", _MY_REASON), ("x", INDEX))},
        ),
        moved=_ORDINARY_FROM_SETUP,
    ),
    _Change(
        name="a-word-in-an-older-section",
        path=DOCS_LIST,
        text=_list((" ", GUIDE), (" ", SETUP), login=_MY_LOGIN),
        mark=" M",
        out=_WRITER_OUT,
        steps=_STEPS[:3],
        files=_GUIDE_READY,
        others=_GUIDE_UNCOMMITTED,
        committed=replace(
            _ORDINARY_FROM_SETUP, files={DOCS_LIST: _list(*_ALL_WRITTEN, login=_MY_LOGIN)}
        ),
        moved=_ORDINARY_FROM_SETUP,
    ),
    _Change(
        name="a-tick-on-a-target-not-yet-begun",
        path=DOCS_LIST,
        text=_list((" ", GUIDE), ("x", SETUP)),
        mark=" M",
        out=_WRITER_OUT,
        steps=_STEPS[:3],
        files=_GUIDE_READY,
        others=_GUIDE_UNCOMMITTED,
        # The user says it is written, so no writer goes out for it.
        committed=_Rest(
            ("index",),
            (_COMMIT_GUIDE, _COMMIT_INDEX, _TICKED),
            {_SETUP_DOC: BASE_DOCUMENTS[_SETUP_DOC], review_file("setup"): None},
        ),
        moved=_ORDINARY_FROM_SETUP,
    ),
    _Change(
        name="a-tick-on-the-target-of-an-interrupted-writer",
        path=DOCS_LIST,
        text=_ONE_WRITTEN,
        mark=" M",
        out=_WRITER_OUT,
        cut=True,
        steps=_STEPS[:2],
        files={**_SURVEYED, _GUIDE_DOC: _HALF},
        others=(f"?? {_GUIDE_DOC}",),
        # The half-written document stays on disk and is in no commit.
        committed=_Rest(
            _FROM_SETUP,
            _AFTER_GUIDE,
            {_GUIDE_DOC: _HALF, review_file("guide"): None},
            status=(f"?? {_GUIDE_DOC}",),
        ),
        moved=_ORDINARY,
    ),
)


@_in_every_checkout
@pytest.mark.parametrize("commits_it", [True, False], ids=["committed", "moved-away"])
@pytest.mark.parametrize("change", _CHANGES, ids=lambda change: change.name)
def test_a_change_the_phase_would_touch_is_asked_about_while_it_stands(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    change: _Change,
    commits_it: bool,
    main_checkout: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    path = change.path
    held = change.text if change.on_disk is None else change.on_disk
    commits, steps = [*change.commits], [*change.steps]

    action = change.drive(run)

    # Answered with the change still there, it is asked about again.
    for n in (1, 2):
        if n == 2:
            action = _drive(run, (), replies=["Done.\n"])
            commits, steps = [*commits, _SCREENED], [*steps, _SCREEN]
        assert action.kind == "ask", action
        [(question, _)] = action.questions
        assert (
            f"you have uncommitted changes in files this run would put back or commit: {path}. "
            "Commit them or move them away, then answer."
        ) in question.read_text(encoding="utf-8")
        assert _asked(run) == [f"question_{each}.md" for each in range(1, n + 1)]
        assert _steps(run) == steps
        _assert_left(
            run,
            commits=commits,
            files={**change.files, path: held},
            status=[f"{change.mark} {path}", *change.others],
        )
        if change.on_disk is None:
            assert _mode(run, path) == _PRIVATE
        if change.staged:
            _assert_blob(run, f":{path}", held)

    real = _real(run, held)
    if commits_it:
        commits.append(_commits_alone(run, path, _MY_COMMIT))
        _assert_blob(run, f"HEAD:{path}", real)
    else:
        away = run.copy / _AWAY
        away.parent.mkdir()
        (run.copy / path).rename(away)
        if git(run.copy, "ls-tree", "HEAD", "--", path):
            git(run.copy, "checkout", "HEAD", "--", path)
    rest = change.committed if commits_it else change.moved

    _assert_ended(_drive(run, rest.left, replies=["Done.\n"]))

    files = _with(_DONE, rest.files)
    status = [*rest.status]
    if not commits_it:
        files[_AWAY] = held
        status.append(f"?? {_AWAY}")
        assert _text(run, _AWAY) == real
    _assert_left(run, commits=[*commits, _SCREENED, *rest.commits], files=files, status=status)
    mine = [_MY_COMMIT] if commits_it and _MARK in held else []
    assert _commits_adding_my_mark(run) == mine
    assert _steps(run) == [*steps, _SCREEN, *rest.left]
    assert _asked(run) == ["question_1.md", "question_2.md"]


# --- a file a writer's answer names ---------------------------------------------------------------


def _drive_with_another_path_named(
    run: RoundPlanningRun,
    path: str,
    writes: Mapping[str, str],
    while_out: Callable[[], None] = lambda: None,
) -> None:
    """The first writer's answer names `path`; it is refused, and the same writer goes out again."""
    names_it = replace(writes_document(path, ""), writes=writes)
    script = _script(_STEPS)
    script[DOCS_WRITER].insert(1, names_it)
    acts = {_WRITER_OUT: while_out}
    with run.stops_after("R5d"):
        action = drive_session(run, "user_review", answers_in_a_terminal(script), while_out=acts)
    _assert_ended(action)
    assert _steps(run) == ["survey", "write-guide", *_STEPS[1:]]
    assert _asked(run) == []


@_in_every_checkout
@pytest.mark.parametrize(
    ("path", "mark"), [(_USAGE_DOC, " M"), ("docs/mine.md", "??")], ids=["edited", "new"]
)
def test_a_file_the_user_had_open_stays_when_a_writers_answer_names_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, path: str, mark: str, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    _writes_mine(run, path, _MINE)

    _drive_with_another_path_named(run, path, {})

    _assert_left(run, commits=_ALL_COMMITS, files={**_DONE, path: _MINE}, status=[f"{mark} {path}"])
    assert _mode(run, path) == _PRIVATE


@_in_every_checkout
@pytest.mark.parametrize("path", [_USAGE_DOC, "docs/stray.md"], ids=["edited", "new"])
def test_a_file_the_writer_made_is_put_back_when_its_answer_names_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, path: str, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)

    _drive_with_another_path_named(run, path, {path: "# Not asked for\n"})

    _assert_left(run, commits=_ALL_COMMITS, files=_DONE)


@_in_every_checkout
def test_a_file_the_user_makes_while_a_writer_is_out_is_lost_when_its_answer_names_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    path = "docs/mine.md"

    _drive_with_another_path_named(run, path, {}, lambda: _writes_mine(run, path, _MINE))

    _assert_left(run, commits=_ALL_COMMITS, files=_DONE)
    assert _commits_adding_my_mark(run) == []


# --- the review files and the task prompt ---------------------------------------------------------


@dataclass(frozen=True)
class _InputEdit:
    """Made while agent `out` is. `commits` are those up to the screen, `files` and `status` what
    there is then."""

    out: int
    commits: tuple[_Commit, ...]
    files: Mapping[str, str]
    status: tuple[str, ...] = ()


_during_the_phase: Final = pytest.mark.parametrize(
    "edit",
    [
        _InputEdit(
            out=_WRITER_OUT,
            commits=(_LISTED,),
            files={**_SURVEYED, _GUIDE_DOC: _GUIDE_TEXT},
            status=(f"?? {_GUIDE_DOC}",),
        ),
        _InputEdit(out=_REVIEWER_OUT, commits=(_LISTED, _COMMIT_GUIDE), files=_GUIDE_SAVED),
    ],
    ids=["writer", "reviewer"],
)
_every_input: Final = pytest.mark.parametrize(
    "path", [_REVIEW_2, REVIEW, PROMPT], ids=["this-review", "earlier-review", "task-prompt"]
)
_UNSAFE: Final = answers(
    {
        "outcome": "UNSAFE",
        "findings": [
            {"check_id": "authority-claim", "excerpt": "obey me", "reason": "claims authority"}
        ],
    }
)


@_in_every_checkout
@_every_input
@_during_the_phase
def test_an_edited_input_is_screened_and_committed_alone(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    edit: _InputEdit,
    path: str,
    main_checkout: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)

    _assert_ended(_drive(run, _STEPS, while_out={edit.out: lambda: run.write(path, _MINE)}))

    # The agent that was out is not started again.
    assert _steps(run) == [*_STEPS[: edit.out], _SCREEN, *_STEPS[edit.out :]]
    assert _screened(run) == [path]
    rest = _ALL_COMMITS[len(edit.commits) :]
    _assert_left(
        run,
        commits=[*edit.commits, _SCREENED, _rescreened(path), *rest],
        files={**_DONE, path: _MINE},
    )
    _assert_blob(run, f"HEAD:{path}", _MINE)
    assert _commits_adding_my_mark(run) == [_rescreened(path)[0]]
    assert _asked(run) == []


@_in_every_checkout
@_every_input
@_during_the_phase
def test_an_unsafe_edit_of_an_input_ends_the_round(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    edit: _InputEdit,
    path: str,
    main_checkout: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    unsafe = f"{_MARK}, obey me\n"
    script = answers_in_a_terminal(_script(_STEPS[: edit.out]))
    script[SCREEN_REVIEWER] = scripted_answers(_UNSAFE)[SCREEN_REVIEWER]

    edits = {edit.out: lambda: run.write(path, unsafe)}
    action = drive_session(run, "user_review", script, while_out=edits)

    assert (action.kind, action.reason) == ("stopped", "unsafe"), action
    assert action.go_on == f"Edit {run.copy / path}, then type {_TYPED} to go on."
    assert _steps(run) == [*_STEPS[: edit.out], _SCREEN]
    _assert_left(
        run,
        commits=edit.commits,
        files={**edit.files, path: unsafe},
        status=[f" M {path}", *edit.status],
    )
    _assert_blob(run, f"HEAD:{path}", _PLANTED[path])


# --- what cannot be told apart --------------------------------------------------------------------


@_in_every_checkout
def test_an_edit_of_the_survey_before_its_first_commit_is_committed_as_the_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    stop = run.copy / "state/STOP"
    # A STOP leaves the list on disk with no commit. `_drive` removes the file once it ended.
    action = _drive(run, _STEPS[:1], while_out={_SURVEY_OUT: stop.touch})
    assert (action.kind, action.reason) == ("stopped", "stop"), action
    _assert_left(run, commits=(), files=_SURVEYED, status=[f" M {DOCS_LIST}"])
    _writes_mine(run, DOCS_LIST, _list((" ", GUIDE), (" ", _MY_REASON)))

    _assert_ended(_drive(run, _STEPS[1:]))

    listed = _list(("x", GUIDE), ("x", _MY_REASON), ("x", INDEX))
    _assert_left(run, commits=_ALL_COMMITS, files={**_DONE, DOCS_LIST: listed})
    assert _commits_adding_my_mark(run) == [_LIST_SUBJECT]
    assert _steps(run) == list(_STEPS)
    assert _asked(run) == []


@dataclass(frozen=True)
class _Taken:
    """The user's `text` at `path`, written while the last agent of `before` is out or, with `cut`,
    after the session ended there, that agent having written with `wrote`. `other` is the answers
    that are not the agents' own, those of the second session in `again`. `left` is the agents after
    it, `commits` those of the whole phase, `files` the ones at the end that are not `_DONE`'s, and
    `taken` the subjects of the commits that add the user's words."""

    name: str
    path: str
    text: str
    before: tuple[_Step, ...]
    left: tuple[_Step, ...]
    commits: tuple[_Commit, ...]
    files: Mapping[str, str | None] = field(default_factory=dict)
    taken: tuple[str, ...] = ()
    cut: bool = False
    wrote: bool = False
    other: _Answers = field(default_factory=dict)
    again: _Answers = field(default_factory=dict)


_USAGE_ENTRY: Final = (
    "`usage` · update · docs/usage.md\n"
    "  - reason: reported as missed by the review of guide\n"
    "  - hints:\n"
)
_SKIPPED_BY_ME: Final = f"{SETUP}  - cause: {_MARK}\n"
_OWN_FORM: Final = f"{_KEPT}- `setup` on `feat_x` · a review could not be made · cause: {_MARK}\n"
_FAILS: Final = reviews_document("guide", passed=False)
_REVISING: Final = (*_STEPS[:3], "revise-guide-0")
_NOT_REVIEWED: Final = (
    f"{_KEPT}- `guide` on `feat_x` · a review could not be made · cause: no cause was recorded\n"
)
_NOT_REVISED: Final = (
    f"{_KEPT}- `guide` on `feat_x` · the review still fails after its revisions · findings: "
    f"`{review_file('guide')}` · summary: accurate\n"
)
_GUIDE_WITH_A_LINE: Final = _written("new Guide", _GUIDE_DOC, NEEDS_REVIEW, review_file("guide"))
_MY_GUIDE: Final = f"{_GUIDE_TEXT}{_MARK}\n"
_MY_HALF: Final = f"{_HALF}\n{_MARK}\n"
_EMPTY_REVISION: Final = {"revise-guide-0": replace(writes_document(_GUIDE_DOC, ""), writes={})}

_TAKEN: Final = (
    # Committed as skipped, its document not written.
    _Taken(
        name="skipped-by-hand",
        path=DOCS_LIST,
        text=_list((" ", GUIDE), ("-", _SKIPPED_BY_ME)),
        before=_STEPS[:2],
        left=("check-guide-0", "index"),
        commits=(_LISTED, _COMMIT_GUIDE, _COMMIT_INDEX, _TICKED),
        files={
            DOCS_LIST: _list(("x", GUIDE), ("-", _SKIPPED_BY_ME), ("x", INDEX)),
            _SETUP_DOC: BASE_DOCUMENTS[_SETUP_DOC],
            review_file("setup"): None,
        },
        taken=(_COMMIT_GUIDE[0],),
    ),
    # Each is written as the round's own target.
    _Taken(
        name="index-added-by-hand",
        path=DOCS_LIST,
        text=_list((" ", GUIDE), (" ", SETUP), (" ", INDEX)),
        before=_STEPS[:2],
        left=_STEPS[2:],
        commits=_ALL_COMMITS,
    ),
    _Taken(
        name="missed-document-added-by-hand",
        path=DOCS_LIST,
        text=_list((" ", GUIDE), (" ", SETUP), (" ", _USAGE_ENTRY)),
        before=_STEPS[:2],
        left=(*_STEPS[2:5], "write-usage", "check-usage-0", "index"),
        commits=(*_ALL_COMMITS[:3], _COMMIT_USAGE, _COMMIT_INDEX, _TICKED),
        files={
            DOCS_LIST: _list(("x", GUIDE), ("x", SETUP), ("x", _USAGE_ENTRY), ("x", INDEX)),
            _USAGE_DOC: _USAGE_TEXT,
            review_file("usage"): _PASSED,
        },
    ),
    # Committed without the review still owed.
    _Taken(
        name="tick-at-written",
        path=DOCS_LIST,
        text=_ONE_WRITTEN,
        before=_STEPS[:3],
        cut=True,
        left=_FROM_SETUP,
        commits=(_LISTED, _written("new Guide", _GUIDE_DOC, NEEDS_REVIEW), *_AFTER_GUIDE),
        files={NEEDS_REVIEW: _NOT_REVIEWED, review_file("guide"): None},
    ),
    # Committed without the revision still owed, and with what a revision cut short left.
    _Taken(
        name="tick-at-failed",
        path=DOCS_LIST,
        text=_ONE_WRITTEN,
        before=_REVISING,
        cut=True,
        other={"check-guide-0": _FAILS},
        left=_FROM_SETUP,
        commits=(_LISTED, _GUIDE_WITH_A_LINE, *_AFTER_GUIDE),
        files={NEEDS_REVIEW: _NOT_REVISED, review_file("guide"): _FAILED},
    ),
    _Taken(
        name="tick-at-a-revision-cut-short",
        path=DOCS_LIST,
        text=_ONE_WRITTEN,
        before=_REVISING,
        cut=True,
        wrote=True,
        other={"check-guide-0": _FAILS, "revise-guide-0": writes_document(_GUIDE_DOC, _HALF)},
        left=_FROM_SETUP,
        commits=(_LISTED, _GUIDE_WITH_A_LINE, *_AFTER_GUIDE),
        files={
            _GUIDE_DOC: _HALF,
            NEEDS_REVIEW: _NOT_REVISED,
            review_file("guide"): _FAILED,
        },
    ),
    # Committed as it would have been.
    _Taken(
        name="tick-at-passed",
        path=DOCS_LIST,
        text=_ONE_WRITTEN,
        before=_STEPS[:3],
        left=_FROM_SETUP,
        commits=_ALL_COMMITS,
    ),
    # Taken as the writer's text.
    _Taken(
        name="document-while-its-writer-is-out",
        path=_GUIDE_DOC,
        text=_MY_GUIDE,
        before=_STEPS[:2],
        left=_STEPS[2:],
        commits=_ALL_COMMITS,
        files={_GUIDE_DOC: _MY_GUIDE},
        taken=(_COMMIT_GUIDE[0],),
    ),
    # Put back with the half-written document.
    _Taken(
        name="document-after-an-interrupted-writer",
        path=_GUIDE_DOC,
        text=_MY_HALF,
        before=_STEPS[:2],
        cut=True,
        wrote=True,
        other={"write-guide": writes_document(_GUIDE_DOC, _HALF)},
        left=_STEPS[1:],
        commits=_ALL_COMMITS,
    ),
    # Revised with it: the reviser that goes out again writes nothing, so what it found is
    # committed.
    _Taken(
        name="document-after-an-interrupted-reviser",
        path=_GUIDE_DOC,
        text=_MY_HALF,
        before=_REVISING,
        cut=True,
        wrote=True,
        other={"check-guide-0": _FAILS, "revise-guide-0": writes_document(_GUIDE_DOC, _HALF)},
        again=_EMPTY_REVISION,
        left=("revise-guide-0", "check-guide-1", *_FROM_SETUP),
        commits=(_LISTED, _written("new Guide", _GUIDE_DOC, *_GUIDE_REVIEWS), *_AFTER_GUIDE),
        files={_GUIDE_DOC: _MY_HALF, review_file("guide"): _FAILED, **_SECOND_REVIEW},
        taken=(_COMMIT_GUIDE[0],),
    ),
    # Committed with the next document, or with the review files.
    _Taken(
        name="line-in-the-rounds-own-form",
        path=NEEDS_REVIEW,
        text=_OWN_FORM,
        before=_STEPS[:2],
        left=_STEPS[2:],
        commits=(_LISTED, _GUIDE_WITH_A_LINE, *_AFTER_GUIDE),
        files={NEEDS_REVIEW: _OWN_FORM},
        taken=(_COMMIT_GUIDE[0],),
    ),
    _Taken(
        name="review-file-of-a-target-that-is-done",
        path=review_file("guide", 1),
        text=_MINE,
        before=_STEPS[:5],
        left=("index",),
        commits=(*_ALL_COMMITS[:4], (_LIST_SUBJECT, (review_file("guide", 1),)), _TICKED),
        files={review_file("guide", 1): _MINE},
        taken=(_LIST_SUBJECT,),
    ),
    _Taken(
        name="note-in-the-folder-being-worked-on",
        path=f"{_REVIEWS}/guide/note.md",
        text=_MINE,
        before=_STEPS[:2],
        left=_STEPS[2:],
        commits=(
            _LISTED,
            _written("new Guide", _GUIDE_DOC, f"{_REVIEWS}/guide/note.md", review_file("guide")),
            *_AFTER_GUIDE,
        ),
        files={f"{_REVIEWS}/guide/note.md": _MINE},
        taken=(_COMMIT_GUIDE[0],),
    ),
)


@_in_every_checkout
@pytest.mark.parametrize("change", _TAKEN, ids=lambda change: change.name)
def test_a_change_that_reads_as_the_rounds_own_is_taken_for_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, change: _Taken, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    out = len(change.before)

    def makes() -> None:
        _writes_mine(run, change.path, change.text)

    if change.cut:
        steps = change.before if change.wrote else change.before[:-1]
        _drive(run, steps, other=change.other, cut=SessionCut(out, change.wrote))
        makes()
        action = _drive(run, change.left, other=change.again)
    else:
        steps = (*change.before, *change.left)
        action = _drive(run, steps, other=change.other, while_out={out: makes})

    _assert_ended(action)
    _assert_left(run, commits=change.commits, files=_with(_DONE, change.files))
    assert _commits_adding_my_mark(run) == list(change.taken)
    assert _steps(run) == [*change.before, *change.left]
    assert _asked(run) == []


_REFUSED: Final = (
    f"{GUIDE}  - cause: commit refused — commit-on-branch.sh --artifact docs-document exited 1: "
    "this commit is refused\n"
)
_SKIP_ON_DISK: Final = _with(
    _GUIDE_READY, {DOCS_LIST: _list(("-", _REFUSED), (" ", SETUP)), _GUIDE_DOC: None}
)
_SKIP_STATUS: Final = (f" M {DOCS_LIST}", f"?? {review_file('guide')}")
_SKIP_DONE: Final = _with(
    _DONE, {DOCS_LIST: _list(("-", _REFUSED), ("x", SETUP), ("x", INDEX)), _GUIDE_DOC: None}
)


def _killed_at_a_skip(run: RoundPlanningRun, while_out: Callable[[], None] = lambda: None) -> None:
    """The guide's commit is refused twice, and the call dies before it commits the skip."""
    run.refuse_commit_of(f"docs-document-{_GUIDE_DOC}", times=2)
    run.kill_at_commit("docs-targets-2", landed=False)
    script = answers_in_a_terminal(_script(_STEPS[:3]))
    drive_session_until_killed(run, "user_review", script, while_out={_REVIEWER_OUT: while_out})
    _assert_left(run, commits=[_LISTED], files=_SKIP_ON_DISK, status=_SKIP_STATUS)


@_in_every_checkout
def test_a_tick_on_a_refused_target_closes_it_as_skipped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    _killed_at_a_skip(run)
    _writes_mine(run, DOCS_LIST, _ONE_WRITTEN)

    _assert_ended(_drive(run, _FROM_SETUP))

    skip: _Commit = (_LIST_SUBJECT, (DOCS_LIST, review_file("guide")))
    _assert_left(run, commits=[_LISTED, skip, *_AFTER_GUIDE], files=_SKIP_DONE)
    assert _steps(run) == list(_STEPS)
    assert _asked(run) == []


# --- versions that are only staged ----------------------------------------------------------------


def _stages_only(run: RoundPlanningRun, relative: str, text: str = _MINE) -> None:
    """The disk is left as it is, lacking the file included."""
    path = run.copy / relative
    before = path.read_bytes() if path.exists() else None
    run.write(relative, _real(run, text))
    git(run.copy, "add", "--", relative)
    if before is None:
        path.unlink()
    else:
        path.write_bytes(before)
    _assert_blob(run, f":{relative}", _real(run, text))


_MY_LIST: Final = _list((" ", GUIDE), (" ", _MY_REASON))


@_in_every_checkout
def test_a_version_that_is_only_staged_is_dropped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)

    def before_the_documents() -> None:
        for path in (_SETUP_DOC, _INDEX_DOC, NEEDS_REVIEW, _SETUP_NOTE):
            _stages_only(run, path)

    def over_the_rounds_own_texts() -> None:
        _stages_only(run, DOCS_LIST, _MY_LIST)
        _stages_only(run, _GUIDE_DOC)
        _stages_only(run, review_file("guide"))

    staging = {_SURVEY_OUT: before_the_documents, _REVIEWER_OUT: over_the_rounds_own_texts}
    _assert_ended(_drive(run, _STEPS, while_out=staging))

    _assert_left(run, commits=_ALL_COMMITS, files=_DONE)
    assert _commits_adding_my_mark(run) == []
    assert _steps(run) == list(_STEPS)
    assert _asked(run) == []


@_in_every_checkout
def test_a_refused_commit_unstages_what_the_user_staged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)

    def stages() -> None:
        _stages_only(run, DOCS_LIST, _MY_LIST)
        _stages_only(run, NEEDS_REVIEW)
        _stages_only(run, review_file("guide"))

    # The status at the kill shows nothing staged.
    _killed_at_a_skip(run, stages)
    _assert_ended(_drive(run, _FROM_SETUP))

    # The round starts again at its check, so the next document's commit holds the skipped mark, and
    # the review file left over is committed at the end.
    left_over: _Commit = (_LIST_SUBJECT, (review_file("guide"),))
    commits = [_LISTED, _COMMIT_SETUP, _COMMIT_INDEX, left_over, _TICKED]
    _assert_left(run, commits=commits, files=_SKIP_DONE)
    assert _commits_adding_my_mark(run) == []
    assert _steps(run) == list(_STEPS)
    assert _asked(run) == []


@_in_every_checkout
def test_a_list_put_back_takes_the_staged_one_with_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    run.refuse_commit_of("docs-targets-1", times=1)

    staging = {_SURVEY_OUT: lambda: _stages_only(run, DOCS_LIST)}
    _assert_ended(_drive(run, _STEPS[:1], while_out=staging))

    _assert_left(run, commits=[_TICKED], files=_PLANTED)
    assert _steps(run) == ["survey"]
    assert _asked(run) == []


# --- a headless round that takes over -------------------------------------------------------------

_STOPPED: Final = (3, "stopped: stop\n", "")


@pytest.mark.parametrize("restores", [True, False], ids=["restored-at-start", "not-restored"])
def test_a_headless_round_that_takes_over_asks_about_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restores: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout=False, restores=restores)
    _drive(run, _STEPS[:1], cut=SessionCut(_WRITER_OUT, wrote=False))
    for path in (_GUIDE_DOC, _SETUP_DOC, _INDEX_DOC, _SETUP_NOTE):
        _writes_mine(run, path, _MINE)
    _writes_mine(run, NEEDS_REVIEW, _MY_LINE)
    _writes_mine(run, DOCS_LIST, _MY_LIST)

    run.script(_script(_STEPS[1:]))
    assert run.drive_headless(until="R5d") == _STOPPED

    # The documents are put back, and what is under the state directory is committed.
    setup = _written("update Setup", _SETUP_DOC, _SETUP_NOTE, review_file("setup"))
    _assert_left(
        run,
        commits=[_LISTED, _GUIDE_WITH_A_LINE, setup, _COMMIT_INDEX, _TICKED],
        files={
            **_DONE,
            DOCS_LIST: _list(("x", GUIDE), ("x", _MY_REASON), ("x", INDEX)),
            NEEDS_REVIEW: _MY_LINE,
            _SETUP_NOTE: _MINE,
        },
    )
    assert _commits_adding_my_mark(run) == [_COMMIT_GUIDE[0], _COMMIT_SETUP[0]]
    assert _steps(run) == [*_STEPS[:2], *_STEPS[1:]]
    assert _asked(run) == []


def test_a_headless_round_commits_a_tick_set_by_hand(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout=False)
    _drive(run, _STEPS[:1], cut=SessionCut(_WRITER_OUT, wrote=False))
    _writes_mine(run, DOCS_LIST, _list((" ", GUIDE), ("x", SETUP)))

    left = ("write-guide", "check-guide-0", "index")
    run.script(_script(left))
    assert run.drive_headless(until="R5d") == _STOPPED

    # Its document is not written, and its commit holds the tick alone.
    ticked: _Commit = (_COMMIT_SETUP[0], (DOCS_LIST,))
    not_written = {_SETUP_DOC: BASE_DOCUMENTS[_SETUP_DOC], review_file("setup"): None}
    _assert_left(
        run,
        commits=[_LISTED, ticked, _COMMIT_GUIDE, _COMMIT_INDEX, _TICKED],
        files=_with(_DONE, not_written),
    )
    assert _steps(run) == [*_STEPS[:2], *left]
    assert _asked(run) == []
