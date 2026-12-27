"""The rule this file exists to enforce: a user-review round typed in a terminal, up to its
committed fix plan, neither discards nor commits a change the user made. An input file is the one
exception: an edit of the review file or of the task prompt is screened before the next agent goes
out, and is then committed. A round that is not stopped ends once `R3` is ticked, with no fix left
to implement: the plan's one finding is `[x]`.

Every case runs twice: in a run copy, and with the main checkout as the worktree. The round's first
review fails and its revision passes. The user edits one file before the first call, while the
screen's reviewer, the writer or the first gate is out, or between a stop and the next `run`:
- a file in the run's way: a source file, the lessons ledger, the plan's index, a finding, a file in
  the gate's findings folder and a revision note. The run asks once, and goes on once the user
  committed the file or moved it away;
- the improvement observations, when a commit holds them. The run asks once, as for a source file;
- a file the run does not touch from there on: an untracked file outside the state directory at each
  of those moments, a source file once the writer is out, and the lessons ledger once the last gate
  is. The run asks nothing;
- a line in the lessons ledger where the next writer adds a lesson too: the lessons commit adds the
  writer's line alone;
- the review file and the task prompt, found safe, and found unsafe, which ends the run whatever is
  replied.

What cannot be told apart and counts as the run's, each asserted as what happens today:
- An edit of a file its agent is writing at that moment goes into the run's next commit:
  `test_an_edit_of_a_file_its_agent_is_writing_goes_into_the_runs_commit`.
- An edit made between a killed call and the next is committed, but one of the lessons ledger is put
  back: `test_an_edit_made_after_a_killed_call_counts_as_the_runs`.
- An edit made after a headless run was killed with its writer out, before a session takes over, is
  put back, but one in the gate's findings folder is committed:
  `test_an_edit_made_after_a_killed_headless_run_counts_as_the_runs`.

Each case compares every file on disk, git's status and every commit's files with literals, the text
of the ledger left out, and looks for the user's text in what every commit added. A `git` first on
`PATH` records each command, and none is one that puts a file back or sets it aside. The runs are
`round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in, where a reply after
the user acted is given to the command typed again. Every expected value is written from the task
plan's rules, the graphs and `unit-commit-lib.sh` → `ucl_artifact`, never taken from the output of
the code under test.

Deliberately not covered:
- Whose a file is, case by case: `test_fix_plan_files.py`.
- The commits a stop makes over a file of the user's: `test_terminal_fix_planning.py`.
- The real commit wrapper: the `cli` suite's.
"""

import hashlib
import os
import shlex
import shutil
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, answers, scripted_answers
from fix_plan_drive_run import LEDGER, PAIRS, REVIEW, WRITER, Cut
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from round_planning_run import (
    FINDING,
    INDEX,
    LESSONS,
    ROUND_WRITER,
    RoundPlanningRun,
    gate,
    gate_file,
    revision_note,
    writes_round_plan,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    OBSERVATIONS,
    PROMPT,
    AgentAnswer,
    answers_in_a_terminal,
)
from terminal_docs_run import Action, drive_session, drive_session_until_killed

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
# In every text the user writes, and in none of the run's.
_MARK: Final = "MINE"
_MY_COMMIT: Final = "my own commit"
_AWAY: Final = "mine/kept.md"

_SOURCE: Final = "src/a.py"
_DRAFT: Final = "notes/draft.md"
_NOTES: Final = "state/architecture_user_review_reviews/feat_x/user_review_1/notes.md"
_NOTE: Final = revision_note(1)
_REVIEW_0: Final = gate_file(ARCHITECTURE_REVIEWER)
_REVIEW_1: Final = gate_file(ARCHITECTURE_REVIEWER, 1)

# A carriage return and no last newline show whether the bytes were rewritten.
_MINE: Final = f"{_MARK}\r\nno newline at the end"
# A plan with no fix left, for an index no writer replaces: the fixes read it.
_MY_PLAN: Final = (
    f"{_MARK}\r\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
    "1. [x] **Finding 1** — Fix 1 _(layer: general)_"
)
_LESSONS_TEXT: Final = "# Lessons\n"
_MY_LESSONS: Final = f"{_LESSONS_TEXT}{_MARK}\n"
_THEIR_LESSON: Final = "- **Centre every button** _(taught by: feat_x)_"
_OBSERVED: Final = "# Seen before\n"
_MY_OBSERVED: Final = f"{_OBSERVED}{_MARK}\n"


def _mine(path: str) -> str:
    return {LESSONS: _MY_LESSONS, OBSERVATIONS: _MY_OBSERVED}.get(path, _MINE)


# --- the round, as literals -----------------------------------------------------------------------

# The agents of an undisturbed round, in order. Each goes out alone.
_STEPS: Final = (
    SCREEN_REVIEWER,
    ROUND_WRITER,
    ARCHITECTURE_REVIEWER,
    ROUND_WRITER,
    ARCHITECTURE_REVIEWER,
)

_Commit: TypeAlias = tuple[str, tuple[str, ...]]
_SCREENED: Final[_Commit] = ("chore: Flow progress R0 for feat_x", (LEDGER,))
_RESCREENED: Final[_Commit] = ("chore: Commit re-screened input edit for feat_x", (PROMPT,))
_LESSONS_COMMIT: Final[_Commit] = ("chore: Record lessons for feat_x", (LESSONS,))
_DRAFT_0: Final = "chore: Fix plan 1 round 0 partial for feat_x"
_ROUND_0: Final = "chore: Fix plan 1 round 0 for feat_x"
_DRAFT_1: Final = "chore: Fix plan 1 round 1 partial for feat_x"
_PLAN_COMMIT: Final[_Commit] = ("chore: Add user-review fix plan for feat_x", (LEDGER, REVIEW))
# The screened file's line is one commit, and the entry's mark another once every file passed.
_COMMITS: Final[tuple[_Commit, ...]] = (
    ("chore: Add flow-progress ledger for feat_x", (LEDGER,)),
    _SCREENED,
    _SCREENED,
    (_DRAFT_0, (INDEX, FINDING)),
    (_ROUND_0, (_REVIEW_0,)),
    (_DRAFT_1, (_NOTE, INDEX, FINDING)),
    ("chore: Fix plan 1 round 1 for feat_x", (_REVIEW_1, LEDGER)),
    _PLAN_COMMIT,
    ("chore: Flow progress R3 for feat_x", (LEDGER,)),
)
# How many of `_COMMITS` there are once the round started, and once each of its files landed.
_STARTED: Final = 3
_DRAFTED: Final = 4
_ROUND_CLOSED: Final = 5
_REVISED: Final = 6

_FILES: Final = {
    _SOURCE: "a = 1\n",
    LESSONS: _LESSONS_TEXT,
    REVIEW: "1. The button is off centre\n",
    INDEX: (
        "# User-review fix plan\n\nDraft 1.\n\n### 1. Fix 1\n\n"
        "## Phase 2 Readiness — Ordered Fix List\n\n"
        "1. [x] **Finding 1** — Fix 1 _(layer: general)_\n"
    ),
    FINDING: "### 1. Fix 1\n\nDraft 1.\n",
    _NOTE: "- Revision 1\n",
    _REVIEW_0: FAIL_BODY,
    _REVIEW_1: PASS_BODY,
}


# --- the questions, as literals -------------------------------------------------------------------

_TREE: Final = (
    "# The working copy has modified files\n"
    "\n"
    "Raised by: user_review_setup check_tree (script-driven planning)\n"
    "\n"
    "The run's working copy has modified tracked files, so the fixes cannot start: these changes "
    "would be swept into a fix's commit.\n"
    "\n"
    "```text\n"
    "{path}\n"
    "```\n"
    "\n"
    "In the run's working copy, commit each change to `feat_x` or discard it, then answer.\n"
    "\n"
    "## Q1 — Have the modified files been committed or discarded?\n"
    "\n"
    "Answering re-runs the check; a file still modified parks again."
)
_RESTORE: Final = (
    "# The fix plan's writer would discard your uncommitted changes\n"
    "\n"
    "Raised by: user_review_fix_planning commit_lessons (script-driven planning)\n"
    "\n"
    "Fix plan: state/user_reviews/feat_x_fix_plan.md\n"
    "\n"
    "The fix plan's writer starts from the last commit, and that would discard your uncommitted "
    "changes in these files:\n"
    "\n"
    "- `{path}`\n"
    "\n"
    "No writer was started, and the files are as you left them.\n"
    "\n"
    "## Q1 — Are your changes in these files committed?\n"
    "\n"
    "Commit them, then answer. A file that no commit holds yet can be moved away instead. Fix "
    "planning looks at the files again before it goes on.\n"
)


def _refused(node: str, function: str) -> str:
    return (
        f"# A call failed at {node} ({function})\n"
        "\n"
        f"Raised by: user_review_fix_planning {node} (script-driven planning)\n"
        "\n"
        "Fix plan: state/user_reviews/feat_x_fix_plan.md\n"
        "\n"
        f"The function `{function}` at `{node}` failed:\n"
        "\n"
        "```text\n"
        "you have uncommitted changes in files this run would commit: {path}. "
        "Commit them, then answer. A file that no commit holds yet can be moved away instead.\n"
        "```\n"
        "\n"
        f"## Q1 — Re-run `{node}`?\n"
        "\n"
        f"Answering re-runs `{node}` once its cause is fixed; the function checks before it acts.\n"
    )


_DRAFT_REFUSED: Final = _refused("commit_draft", "commit_fix_plan_draft")
_FAILED_ROUND_REFUSED: Final = _refused("commit_round_fail", "commit_fix_plan_round")
_PASSED_ROUND_REFUSED: Final = _refused("commit_round_pass", "commit_fix_plan_round")


# --- the run --------------------------------------------------------------------------------------

_BEFORE: Final = "before-the-first-call"
_SCREEN: Final = "screen-out"
_WRITING: Final = "writer-out"
_GATE: Final = "gate-out"
_STOP: Final = "after-a-stop"
_LAST_GATE: Final = "last-gate-out"
_MOMENTS: Final = (_BEFORE, _SCREEN, _WRITING, _GATE, _STOP)
# The agent out at each moment, by its number in `_STEPS`, counted from 1.
_OUT: Final = {_SCREEN: 1, _WRITING: 2, _GATE: 3, _LAST_GATE: 5}

_PUTS_BACK: Final = {
    *("apply", "checkout", "checkout-index", "clean", "mv", "read-tree", "reset", "restore"),
    *("rm", "stash", "switch"),
}


class _Round:
    """A planted round whose lessons ledger is committed, and the task prompt too when it has one.
    An agent's answer is used up over the drives of a case."""

    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        main_checkout: bool,
        *,
        lessons: Sequence[str | None] = (None, None),
        prompt: bool = False,
        observed: bool = False,
        text: str | None = None,
    ) -> None:
        """`lessons` is the text each of the two writers leaves in the lessons ledger. With
        `observed` a commit holds the improvement observations. `text` is what the user writes, by
        default `_mine`'s."""
        self._text = text
        self.run = RoundPlanningRun(tmp_path, monkeypatch, main_checkout=main_checkout)
        assert (self.run.main_repo == self.run.copy) == main_checkout
        planted = {LESSONS: _LESSONS_TEXT}
        if prompt:
            planted[PROMPT] = "# Task\n"
        if observed:
            planted[OBSERVATIONS] = _OBSERVED
        for relative, text in planted.items():
            self.run.write(relative, text)
        self.run.commit(*planted)
        self._planted = len(self._shas())
        self._screens = 2 if prompt else 1
        self.script: dict[str, list[AgentAnswer]] = {
            ROUND_WRITER: [writes_round_plan(n, lessons=lessons[n]) for n in (0, 1)],
            ARCHITECTURE_REVIEWER: [
                gate(ARCHITECTURE_REVIEWER, passed=False),
                gate(ARCHITECTURE_REVIEWER, 1),
            ],
        }
        self.answers = answers_in_a_terminal(self.script)
        self._git_log = tmp_path / "git-commands.log"
        self._record_git(tmp_path / "recording-git" / "git", monkeypatch)

    def _record_git(self, path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        real = shutil.which("git")
        assert real is not None
        path.parent.mkdir()
        path.write_text(
            "#!/usr/bin/env bash\n"
            f"printf '%s\\n' \"$*\" >>{shlex.quote(str(self._git_log))}\n"
            f'exec {shlex.quote(real)} "$@"\n',
            encoding="utf-8",
        )
        path.chmod(0o755)
        monkeypatch.setenv("PATH", str(path.parent), prepend=os.pathsep)

    # --- the session and the user ---------------------------------------------------------------

    def mine(self, path: str) -> str:
        return _mine(path) if self._text is None else self._text

    def drive(
        self,
        *,
        replies: Sequence[str] = (),
        while_out: Mapping[int, Callable[[], None]] | None = None,
    ) -> Action:
        return drive_session(
            self.run, "user_review", self.answers, replies=replies, while_out=while_out
        )

    def drive_with_an_edit(self, path: str, moment: str) -> Action:
        """The action the round ends in once the user wrote `path` at `moment`."""

        def edits() -> None:
            self.run.write(path, self.mine(path))

        if moment == _BEFORE:
            edits()
            return self.drive()
        if moment != _STOP:
            # The prompt is screened first, and the review file after it.
            before = self._screens - 1 if moment != _SCREEN else 0
            return self.drive(while_out={_OUT[moment] + before: edits})
        pause = self.run.copy / "state" / "PAUSE"
        out = _OUT[_GATE] + self._screens - 1
        action = self.drive(while_out={out: pause.touch})
        assert (action.kind, action.reason) == ("stopped", "pause"), action
        pause.unlink()
        edits()
        return self.drive()

    # --- what is there --------------------------------------------------------------------------

    def _shas(self) -> list[str]:
        return git(self.run.copy, "log", "--reverse", "--format=%H").splitlines()

    def commits(self) -> list[_Commit]:
        """Those since the planted ones, oldest first."""
        made = []
        for sha in self._shas()[self._planted :]:
            subject, _, files = git(
                self.run.copy, "show", "--format=%s", "--name-only", "--no-renames", sha
            ).partition("\n")
            made.append((subject, tuple(files.split())))
        return made

    def added_in(self, text: str) -> list[str]:
        """The subjects of the commits that add a line holding `text`."""
        found = []
        for sha in self._shas()[self._planted :]:
            subject, _, patch = git(self.run.copy, "show", "--format=%s", sha).partition("\n")
            if any(line.startswith("+") and text in line for line in patch.splitlines()):
                found.append(subject)
        return found

    def committed_by_me(self, path: str) -> bool:
        """The user's commit holds the user's bytes, unchanged."""
        [sha] = git(self.run.copy, "log", "--format=%H", f"--grep={_MY_COMMIT}").splitlines()
        data = self.mine(path).encode("utf-8")
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        return git(self.run.copy, "rev-parse", f"{sha}:{path}").strip() == blob

    def agents(self) -> list[str]:
        return [each.agent for each in self.run.started]

    def bytes_of(self, path: str) -> bytes:
        return (self.run.copy / path).read_bytes()

    def status(self) -> list[str]:
        return git(self.run.copy, "status", "--porcelain", "--untracked-files=all").splitlines()

    def files(self) -> dict[str, str]:
        """Every file git does not ignore, less the ledger, the observations and what is planted for
        the run itself."""
        listed = git(
            self.run.copy, "ls-files", "--cached", "--others", "--exclude-standard"
        ).splitlines()
        apart = {LEDGER, OBSERVATIONS, ".gitignore", "devscene.config.json"}
        return {
            path: self.bytes_of(path).decode("utf-8")
            for path in listed
            if path not in apart and not path.startswith("bin/")
        }

    def questions(self) -> list[str]:
        """Every question of the round, an answered and archived one included."""
        return [path.name for path in (self.run.copy / PAIRS).rglob("question_*.md")]

    # --- what every case holds ------------------------------------------------------------------

    def assert_asked(
        self, action: Action, question: str, path: str, *, agents: Sequence[str], landed: int
    ) -> None:
        assert action.kind == "ask", action
        [(asked, _)] = action.questions
        assert asked.read_text(encoding="utf-8") == question.replace("{path}", path)
        assert self.agents() == list(agents)
        assert self.commits() == list(_COMMITS[:landed])
        assert self.bytes_of(path) == self.mine(path).encode("utf-8")

    def assert_planned(
        self,
        action: Action,
        *,
        agents: Sequence[str],
        commits: Sequence[_Commit],
        files: Mapping[str, str],
        mine_in: Sequence[str] = (),
        status: Sequence[str] = (),
        asked: int = 0,
    ) -> None:
        """`files` are those that differ from `_FILES`, and `mine_in` the commits that add the
        user's text."""
        assert (action.kind, action.next_entry) == ("done", "RG"), action
        assert self.agents() == list(agents)
        assert self.commits() == list(commits)
        assert self.added_in(_MARK) == list(mine_in)
        assert self.files() == {**_FILES, **files}
        assert self.status() == list(status)
        assert len(self.questions()) == asked
        self.run.assert_no_refused_commit()
        self.assert_no_file_put_back_by_git()

    def assert_no_file_put_back_by_git(self) -> None:
        commands = self._git_log.read_text(encoding="utf-8").splitlines()
        # The wrapper's own, so the run's commands are among those recorded.
        assert any(" add -A -- " in command for command in commands)
        for command in commands:
            assert _PUTS_BACK.isdisjoint(_subcommand(command)), command


def _subcommand(command: str) -> set[str]:
    """The first word that is no option of `git` itself, as a set of one, or of none."""
    words = iter(command.split(" "))
    for word in words:
        if word in ("-C", "-c"):
            next(words)
        elif not word.startswith("-"):
            return {word}
    return set()


_in_every_checkout: Final = pytest.mark.parametrize(
    "main_checkout", [False, True], ids=["run-copy", "main-checkout"]
)


# --- a file in the run's way ----------------------------------------------------------------------


@dataclass(frozen=True)
class _InTheWay:
    """The run asks once `out` of `_STEPS` went out and `landed` of `_COMMITS` were made. `stays`
    tells that no agent writes the file afterwards, and `text` is what the user wrote, by default
    `_mine`'s."""

    path: str
    moment: str
    question: str
    out: int
    landed: int
    stays: bool = False
    text: str | None = None


_IN_THE_WAY: Final = {
    "source": [
        _InTheWay(_SOURCE, _BEFORE, _TREE, 1, _STARTED, stays=True),
        _InTheWay(_SOURCE, _SCREEN, _TREE, 1, _STARTED, stays=True),
        _InTheWay(_SOURCE, _STOP, _TREE, 3, _ROUND_CLOSED, stays=True),
    ],
    "lessons": [
        _InTheWay(LESSONS, _BEFORE, _TREE, 1, _STARTED, stays=True),
        _InTheWay(LESSONS, _SCREEN, _TREE, 1, _STARTED, stays=True),
        _InTheWay(LESSONS, _GATE, _RESTORE, 3, _ROUND_CLOSED, stays=True),
        _InTheWay(LESSONS, _STOP, _RESTORE, 3, _ROUND_CLOSED, stays=True),
    ],
    "index": [
        _InTheWay(INDEX, _BEFORE, _RESTORE, 1, _STARTED),
        _InTheWay(INDEX, _SCREEN, _RESTORE, 1, _STARTED),
        _InTheWay(INDEX, _GATE, _FAILED_ROUND_REFUSED, 3, _DRAFTED),
        _InTheWay(INDEX, _STOP, _RESTORE, 3, _ROUND_CLOSED),
        _InTheWay(INDEX, _LAST_GATE, _PASSED_ROUND_REFUSED, 5, _REVISED, stays=True, text=_MY_PLAN),
    ],
    "finding": [
        _InTheWay(FINDING, _BEFORE, _RESTORE, 1, _STARTED),
        _InTheWay(FINDING, _SCREEN, _RESTORE, 1, _STARTED),
        _InTheWay(FINDING, _GATE, _FAILED_ROUND_REFUSED, 3, _DRAFTED),
        _InTheWay(FINDING, _STOP, _RESTORE, 3, _ROUND_CLOSED),
    ],
    "findings-folder": [
        _InTheWay(_NOTES, _BEFORE, _DRAFT_REFUSED, 2, _STARTED, stays=True),
        _InTheWay(_NOTES, _SCREEN, _DRAFT_REFUSED, 2, _STARTED, stays=True),
        _InTheWay(_NOTES, _WRITING, _DRAFT_REFUSED, 2, _STARTED, stays=True),
        _InTheWay(_NOTES, _STOP, _DRAFT_REFUSED, 4, _ROUND_CLOSED, stays=True),
    ],
    "revision-note": [
        _InTheWay(_NOTE, _BEFORE, _RESTORE, 1, _STARTED),
        _InTheWay(_NOTE, _SCREEN, _RESTORE, 1, _STARTED),
        _InTheWay(_NOTE, _GATE, _FAILED_ROUND_REFUSED, 3, _DRAFTED),
        _InTheWay(_NOTE, _STOP, _RESTORE, 3, _ROUND_CLOSED),
    ],
}


@_in_every_checkout
@pytest.mark.parametrize(
    "case",
    [
        pytest.param(case, id=f"{name}-{case.moment}")
        for name, cases in _IN_THE_WAY.items()
        for case in cases
    ],
)
def test_a_file_in_the_runs_way_is_asked_about_until_the_user_committed_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: _InTheWay, main_checkout: bool
) -> None:
    planned = _Round(tmp_path, monkeypatch, main_checkout, text=case.text)
    path = case.path

    action = planned.drive_with_an_edit(path, case.moment)

    planned.assert_asked(action, case.question, path, agents=_STEPS[: case.out], landed=case.landed)
    assert planned.added_in(_MARK) == []
    commit(planned.run.copy, [planned.run.copy / path], _MY_COMMIT)
    steps, commits = _STEPS[case.out :], _COMMITS[case.landed :]
    if path == INDEX and case.out == 1:
        # A committed index is a plan to review, so no writer drafts one first.
        steps, commits = steps[1:], commits[1:]
        del planned.answers[ROUND_WRITER][0]

    action = planned.drive(replies=["Done.\n"])

    planned.assert_planned(
        action,
        # The answer is screened, which adds a line to the ledger.
        agents=[*_STEPS[: case.out], SCREEN_REVIEWER, *steps],
        commits=[*_COMMITS[: case.landed], (_MY_COMMIT, (path,)), _SCREENED, *commits],
        files={path: planned.mine(path)} if case.stays else {},
        mine_in=[_MY_COMMIT],
        asked=1,
    )
    assert planned.committed_by_me(path)


@_in_every_checkout
@pytest.mark.parametrize(
    "case",
    [
        pytest.param(_InTheWay(INDEX, _BEFORE, _RESTORE, 1, _STARTED), id="index"),
        pytest.param(
            _InTheWay(_NOTES, _WRITING, _DRAFT_REFUSED, 2, _STARTED), id="findings-folder"
        ),
        pytest.param(
            _InTheWay(_NOTE, _GATE, _FAILED_ROUND_REFUSED, 3, _DRAFTED), id="revision-note"
        ),
    ],
)
def test_the_run_goes_on_once_the_user_moved_the_file_away(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: _InTheWay, main_checkout: bool
) -> None:
    planned = _Round(tmp_path, monkeypatch, main_checkout)
    run = planned.run
    action = planned.drive_with_an_edit(case.path, case.moment)
    planned.assert_asked(
        action, case.question, case.path, agents=_STEPS[: case.out], landed=case.landed
    )
    (run.copy / _AWAY).parent.mkdir()
    (run.copy / case.path).rename(run.copy / _AWAY)

    action = planned.drive(replies=["Done.\n"])

    planned.assert_planned(
        action,
        agents=[*_STEPS[: case.out], SCREEN_REVIEWER, *_STEPS[case.out :]],
        commits=[*_COMMITS[: case.landed], _SCREENED, *_COMMITS[case.landed :]],
        files={_AWAY: _MINE},
        status=[f"?? {_AWAY}"],
        asked=1,
    )


# --- the improvement observations -----------------------------------------------------------------


@_in_every_checkout
@pytest.mark.parametrize(
    ("moment", "out", "landed"),
    [
        pytest.param(_BEFORE, 1, _STARTED, id=_BEFORE),
        pytest.param(_SCREEN, 1, _STARTED, id=_SCREEN),
        pytest.param(_STOP, 3, _ROUND_CLOSED, id=_STOP),
    ],
)
def test_an_edit_of_the_observations_is_asked_about_until_the_user_committed_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    moment: str,
    out: int,
    landed: int,
    main_checkout: bool,
) -> None:
    planned = _Round(tmp_path, monkeypatch, main_checkout, observed=True)

    action = planned.drive_with_an_edit(OBSERVATIONS, moment)

    planned.assert_asked(action, _TREE, OBSERVATIONS, agents=_STEPS[:out], landed=landed)
    assert planned.added_in(_MARK) == []
    commit(planned.run.copy, [planned.run.copy / OBSERVATIONS], _MY_COMMIT)

    action = planned.drive(replies=["Done.\n"])

    planned.assert_planned(
        action,
        agents=[*_STEPS[:out], SCREEN_REVIEWER, *_STEPS[out:]],
        commits=[
            *_COMMITS[:landed],
            (_MY_COMMIT, (OBSERVATIONS,)),
            _SCREENED,
            *_COMMITS[landed:],
        ],
        files={},
        mine_in=[_MY_COMMIT],
        asked=1,
    )
    assert planned.committed_by_me(OBSERVATIONS)


# --- a file the run does not touch from there on --------------------------------------------------


@_in_every_checkout
@pytest.mark.parametrize(
    ("path", "moment", "status"),
    [
        *(pytest.param(_DRAFT, each, f"?? {_DRAFT}", id=f"untracked-{each}") for each in _MOMENTS),
        *(
            pytest.param(_SOURCE, each, f" M {_SOURCE}", id=f"source-{each}")
            for each in (_WRITING, _GATE, _LAST_GATE)
        ),
        pytest.param(LESSONS, _LAST_GATE, f" M {LESSONS}", id=f"lessons-{_LAST_GATE}"),
    ],
)
def test_a_file_the_run_does_not_touch_is_left_as_the_user_has_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    moment: str,
    status: str,
    main_checkout: bool,
) -> None:
    planned = _Round(tmp_path, monkeypatch, main_checkout)
    action = planned.drive_with_an_edit(path, moment)
    planned.assert_planned(
        action, agents=_STEPS, commits=_COMMITS, files={path: _mine(path)}, status=[status]
    )


# --- the lessons ledger, where the writer adds a lesson too ---------------------------------------


@_in_every_checkout
@pytest.mark.parametrize(
    ("moment", "question", "out", "landed"),
    [
        pytest.param(_BEFORE, _TREE, 1, _STARTED, id=_BEFORE),
        pytest.param(_SCREEN, _TREE, 1, _STARTED, id=_SCREEN),
        pytest.param(_GATE, _RESTORE, 3, _ROUND_CLOSED, id=_GATE),
        pytest.param(_STOP, _RESTORE, 3, _ROUND_CLOSED, id=_STOP),
    ],
)
def test_the_lessons_commit_adds_the_writers_line_alone(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    moment: str,
    question: str,
    out: int,
    landed: int,
    main_checkout: bool,
) -> None:
    both = f"{_MY_LESSONS}{_THEIR_LESSON}\n"
    # The next writer to go out adds its line under the user's.
    lessons = (both, None) if out == 1 else (None, both)
    planned = _Round(tmp_path, monkeypatch, main_checkout, lessons=lessons)
    action = planned.drive_with_an_edit(LESSONS, moment)
    planned.assert_asked(action, question, LESSONS, agents=_STEPS[:out], landed=landed)
    commit(planned.run.copy, [planned.run.copy / LESSONS], _MY_COMMIT)

    action = planned.drive(replies=["Done.\n"])

    planned.assert_planned(
        action,
        agents=[*_STEPS[:out], SCREEN_REVIEWER, *_STEPS[out:]],
        commits=[
            *_COMMITS[:landed],
            (_MY_COMMIT, (LESSONS,)),
            _SCREENED,
            _LESSONS_COMMIT,
            *_COMMITS[landed:],
        ],
        files={LESSONS: both},
        mine_in=[_MY_COMMIT],
        asked=1,
    )
    assert planned.committed_by_me(LESSONS)
    assert planned.added_in(_THEIR_LESSON) == [_LESSONS_COMMIT[0]]


# --- the review file and the task prompt ----------------------------------------------------------

_BOTH_SCREENED: Final = (SCREEN_REVIEWER, *_STEPS)
# With a task prompt, whose line in the ledger is a commit of its own.
_PROMPT_COMMITS: Final = (_COMMITS[0], _SCREENED, *_COMMITS[1:])


@_in_every_checkout
@pytest.mark.parametrize(
    ("moment", "screened_after", "landed"),
    [
        pytest.param(_BEFORE, None, None, id=_BEFORE),
        pytest.param(_SCREEN, 1, None, id=_SCREEN),
        pytest.param(_WRITING, 2, _DRAFTED, id=_WRITING),
        pytest.param(_GATE, 3, _ROUND_CLOSED, id=_GATE),
        pytest.param(_STOP, 3, _ROUND_CLOSED, id=_STOP),
    ],
)
def test_an_edit_of_the_review_file_is_screened_and_committed_with_the_plan(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    moment: str,
    screened_after: int | None,
    landed: int | None,
    main_checkout: bool,
) -> None:
    """`screened_after` is how many of `_STEPS` went out before the edit's own screen, and `landed`
    how many of `_COMMITS` were made before that screen's line."""
    planned = _Round(tmp_path, monkeypatch, main_checkout)
    agents, commits = list(_STEPS), list(_COMMITS)
    if screened_after is not None:
        agents.insert(screened_after, SCREEN_REVIEWER)
    if landed is not None:
        commits.insert(landed, _SCREENED)

    action = planned.drive_with_an_edit(REVIEW, moment)

    planned.assert_planned(
        action, agents=agents, commits=commits, files={REVIEW: _MINE}, mine_in=[_PLAN_COMMIT[0]]
    )


@_in_every_checkout
@pytest.mark.parametrize(
    ("moment", "screened_after", "commits"),
    [
        pytest.param(
            _BEFORE,
            None,
            [*_PROMPT_COMMITS[:3], _RESCREENED, *_PROMPT_COMMITS[3:]],
            id=_BEFORE,
        ),
        pytest.param(
            _SCREEN,
            1,
            [*_PROMPT_COMMITS[:3], _RESCREENED, *_PROMPT_COMMITS[3:]],
            id=_SCREEN,
        ),
        pytest.param(
            _WRITING,
            3,
            [*_PROMPT_COMMITS[:5], _SCREENED, _RESCREENED, *_PROMPT_COMMITS[5:]],
            id=_WRITING,
        ),
        *(
            pytest.param(
                moment,
                4,
                [*_PROMPT_COMMITS[:6], _SCREENED, _RESCREENED, *_PROMPT_COMMITS[6:]],
                id=moment,
            )
            for moment in (_GATE, _STOP)
        ),
    ],
)
def test_an_edit_of_the_task_prompt_is_screened_and_committed_alone(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    moment: str,
    screened_after: int | None,
    commits: Sequence[_Commit],
    main_checkout: bool,
) -> None:
    planned = _Round(tmp_path, monkeypatch, main_checkout, prompt=True)
    agents = list(_BOTH_SCREENED)
    if screened_after is not None:
        agents.insert(screened_after, SCREEN_REVIEWER)

    action = planned.drive_with_an_edit(PROMPT, moment)

    planned.assert_planned(
        action, agents=agents, commits=commits, files={PROMPT: _MINE}, mine_in=[_RESCREENED[0]]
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
@pytest.mark.parametrize("path", [REVIEW, PROMPT], ids=["review-file", "task-prompt"])
@pytest.mark.parametrize(
    ("moment", "out", "landed"),
    [
        pytest.param(_BEFORE, 0, 1, id=_BEFORE),
        pytest.param(_SCREEN, 1, 1, id=_SCREEN),
        pytest.param(_WRITING, 2, _DRAFTED, id=_WRITING),
        pytest.param(_GATE, 3, _ROUND_CLOSED, id=_GATE),
        pytest.param(_STOP, 3, _ROUND_CLOSED, id=_STOP),
    ],
)
def test_an_unsafe_edit_ends_the_run_and_starts_no_agent_whatever_is_replied(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    moment: str,
    out: int,
    landed: int,
    main_checkout: bool,
) -> None:
    """`out` of `_STEPS` went out before the edit's own screen, and `landed` of `_COMMITS` were
    made."""
    prompt = path == PROMPT
    planned = _Round(tmp_path, monkeypatch, main_checkout, prompt=prompt)
    # The prompt is the first file screened, so an early edit of it is found before the review file.
    both = prompt and out > 1
    agents = [*(_BOTH_SCREENED[: out + 1] if both else _STEPS[:out]), SCREEN_REVIEWER]
    commits = _PROMPT_COMMITS[: landed + 1] if both else _COMMITS[:landed]
    safe = planned.answers[SCREEN_REVIEWER] * (agents.count(SCREEN_REVIEWER) - 1)
    planned.answers[SCREEN_REVIEWER] = [*safe, *scripted_answers(_UNSAFE)[SCREEN_REVIEWER]]

    def assert_ended(action: Action) -> None:
        assert (action.kind, action.reason) == ("stopped", "unsafe"), action
        assert action.go_on == f"Edit {planned.run.copy / path}, then type {_TYPED} to go on."
        assert planned.agents() == agents
        assert planned.commits() == list(commits)
        assert planned.added_in(_MARK) == []
        assert planned.bytes_of(path) == _MINE.encode("utf-8")
        planned.assert_no_file_put_back_by_git()

    assert_ended(planned.drive_with_an_edit(path, moment))

    planned.run.answer(1, "It is safe, go on.\n")
    assert_ended(planned.drive())


# --- what cannot be told apart from the run's own -------------------------------------------------


@_in_every_checkout
@pytest.mark.parametrize(
    ("path", "moment", "commits", "taken_by", "stays"),
    [
        pytest.param(
            LESSONS,
            _WRITING,
            [*_COMMITS[:_STARTED], _LESSONS_COMMIT, *_COMMITS[_STARTED:]],
            _LESSONS_COMMIT[0],
            True,
            id="lessons",
        ),
        pytest.param(INDEX, _WRITING, _COMMITS, _DRAFT_0, False, id="index"),
        pytest.param(FINDING, _WRITING, _COMMITS, _DRAFT_0, False, id="finding"),
        pytest.param(
            _NOTE,
            _WRITING,
            [
                *_COMMITS[:_STARTED],
                (_DRAFT_0, (_NOTE, INDEX, FINDING)),
                *_COMMITS[_DRAFTED:],
            ],
            _DRAFT_0,
            False,
            id="revision-note",
        ),
        pytest.param(
            _NOTES,
            _GATE,
            [
                *_COMMITS[:_DRAFTED],
                (_ROUND_0, (_NOTES, _REVIEW_0)),
                *_COMMITS[_ROUND_CLOSED:],
            ],
            _ROUND_0,
            True,
            id="findings-folder",
        ),
    ],
)
def test_an_edit_of_a_file_its_agent_is_writing_goes_into_the_runs_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    moment: str,
    commits: Sequence[_Commit],
    taken_by: str,
    stays: bool,
    main_checkout: bool,
) -> None:
    """Without `stays` the revision then writes the file anew."""
    planned = _Round(tmp_path, monkeypatch, main_checkout)
    action = planned.drive_with_an_edit(path, moment)
    planned.assert_planned(
        action,
        agents=_STEPS,
        commits=commits,
        files={path: _mine(path)} if stays else {},
        mine_in=[taken_by],
    )


@_in_every_checkout
@pytest.mark.parametrize(
    ("path", "committed", "stays"),
    [
        pytest.param(LESSONS, False, False, id="lessons"),
        pytest.param(INDEX, True, False, id="index"),
        pytest.param(FINDING, True, False, id="finding"),
        pytest.param(_NOTE, True, False, id="revision-note"),
        pytest.param(_NOTES, True, True, id="findings-folder"),
    ],
)
def test_an_edit_made_after_a_killed_call_counts_as_the_runs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    committed: bool,
    stays: bool,
    main_checkout: bool,
) -> None:
    """The call is killed right after the failed round's commit, which the next call makes again and
    which then takes the edit. The writer's start puts the lessons ledger back."""
    planned = _Round(tmp_path, monkeypatch, main_checkout)
    planned.run.kill_at_commit("fix-plan-round", landed=True)
    drive_session_until_killed(planned.run, "user_review", planned.answers)
    assert planned.commits() == list(_COMMITS[:_ROUND_CLOSED])
    planned.run.write(path, _mine(path))

    action = planned.drive()

    again: list[_Commit] = [(_ROUND_0, (path,))] if committed else []
    planned.assert_planned(
        action,
        agents=_STEPS,
        commits=[*_COMMITS[:_ROUND_CLOSED], *again, *_COMMITS[_ROUND_CLOSED:]],
        files={path: _mine(path)} if stays else {},
        mine_in=[subject for subject, _ in again],
    )


@_in_every_checkout
@pytest.mark.parametrize(
    "path",
    [LESSONS, INDEX, FINDING, _NOTE, _NOTES],
    ids=["lessons", "index", "finding", "revision-note", "findings-folder"],
)
def test_an_edit_made_after_a_killed_headless_run_counts_as_the_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, path: str, main_checkout: bool
) -> None:
    """The run is killed while its writer revises the plan. The writer's next start puts back every
    file but the one in the gate's folder, which the revision's commit takes."""
    planned = _Round(tmp_path, monkeypatch, main_checkout)
    planned.run.script(planned.script)
    planned.run.drive_until_killed(Cut(WRITER, 2, {INDEX: "# Half a"}))
    assert planned.commits() == list(_COMMITS[:_ROUND_CLOSED])
    planned.run.write(path, _mine(path))
    for agent in (ROUND_WRITER, ARCHITECTURE_REVIEWER):
        del planned.answers[agent][0]

    action = planned.drive()

    taken = path == _NOTES
    draft: _Commit = (_DRAFT_1, (_NOTES, _NOTE, INDEX, FINDING)) if taken else _COMMITS[5]
    planned.assert_planned(
        action,
        agents=[*_STEPS[:4], *_STEPS[3:]],
        commits=[*_COMMITS[:_ROUND_CLOSED], draft, *_COMMITS[_REVISED:]],
        files={path: _MINE} if taken else {},
        mine_in=[_DRAFT_1] if taken else [],
        # A killed run never commits its observations, and a session leaves them alone.
        status=[f"?? {OBSERVATIONS}"],
    )
