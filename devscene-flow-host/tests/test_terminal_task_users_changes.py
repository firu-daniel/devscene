"""The rule this file exists to enforce: a task run typed in a terminal neither discards nor commits
a change the user made. The task prompt is the one exception: the run commits an edit of it, alone,
and only after it was screened. The run ends here where the architecture reviewer of the branch is
handed out, right after the tick of `A`.

Every case runs twice: in a run copy, and with the main checkout as the worktree. The user has, one
at a time:
- a change the run has no business with: an edited source file, the same one staged, an untracked
  file outside the state directory, and another branch's edited story index. The run reaches the
  tick of `A` and asks nothing;
- a change in the run's way: a story index edited while only the reviewers are out, one written by
  hand before the first run, and a review file edited while the run waits at a writer's question.
  The run asks before the commit, and goes on once the user committed the file or moved it away;
- a story index edited while a UI-test agent is out, before a call that is killed: the command typed
  again still asks before the commit;
- an edited review file when the run is paused: no partial commit is made;
- an edited task prompt, before the run and while an agent is out, found safe, and found unsafe,
  which ends the run whatever is replied.

Each case compares the working tree, the index and every commit's files with literals. It runs over
the run `task_planning_run.py` plants under `tmp_path`, the session being `terminal_docs_run.py`'s
stand-in, where a reply after the user acted is given to the command typed again, which is also the
question's own `then:` command. Every expected value is written from the task plan's rules, never
taken from the output of the code under test.

What cannot be told apart, counts as the run's, and is therefore not tested:
- An edit of a file its agent is writing at that moment.
- An edit made between a killed call and the next.

Deliberately not covered:
- Which files are the user's, case by case: `tests/test_planning_files.py`.
- The real commit wrapper: the `cli` suite's.
- A plan with a task to implement.
"""

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, answers, scripted_answers
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    CLOSED_LIST,
    LEDGER,
    PAIRS,
    PLAN_REVIEWER,
    PLAN_WRITER,
    PROMPT,
    REPORTS,
    REVIEW_NODE,
    REVISION_NOTE,
    STORY,
    TASK,
    UI_REVIEWER,
    UI_WRITER,
    AgentAnswer,
    Script,
    TaskPlanningRun,
    answers_in_a_terminal,
    fails,
    outcome_of,
    passes,
    review_file,
    writes_plan,
    writes_ui_tests,
)
from terminal_docs_run import Action, drive_session, drive_session_until_killed

_TYPED: Final = "/devscene:branch-start-plan-autonomous"
# In every text the user writes, and in none of the run's.
_MARK: Final = "MINE"
_MY_COMMIT: Final = "my own commit"
_AWAY: Final = "mine/kept.md"
_ASKED: Final = (
    "you have uncommitted changes in files this run would commit: {path}. "
    "Commit them, then answer. A file that no commit holds yet can be moved away instead."
)

_SOURCE: Final = "src/app.py"
_SOURCE_TEXT: Final = "NOTES = []\n"
_DRAFT: Final = "notes/draft.md"
_OTHER_STORY: Final = "state/story_plans/feat_y_story_plan.md"
_OTHER_STORY_TEXT: Final = "# Story of feat_y\n"
_MY_STORY: Final = f"# Story\n\n{_MARK}\n"
_MY_PROMPT: Final = f"# Task\n\n{_MARK}\n"

_ARCHITECTURE_0: Final = review_file(ARCHITECTURE_REVIEWER, 0)
_ARCHITECTURE_1: Final = review_file(ARCHITECTURE_REVIEWER, 1)
_PLAN_0: Final = review_file(PLAN_REVIEWER, 0)
_PLAN_1: Final = review_file(PLAN_REVIEWER, 1)
_NOTE: Final = REVISION_NOTE.format(n=1)
_MY_REVIEW: Final = f"{FAIL_BODY}{_MARK}\n"

_GATES: Final = [ARCHITECTURE_REVIEWER, PLAN_REVIEWER]
_ROUND_0_PASSES: Final[Script] = {
    PLAN_WRITER: [writes_plan()],
    ARCHITECTURE_REVIEWER: [passes(ARCHITECTURE_REVIEWER)],
    PLAN_REVIEWER: [passes(PLAN_REVIEWER)],
}
_ROUND_0_FAILS: Final[Script] = {
    PLAN_WRITER: [writes_plan()],
    ARCHITECTURE_REVIEWER: [passes(ARCHITECTURE_REVIEWER)],
    PLAN_REVIEWER: [fails(PLAN_REVIEWER)],
}
_ROUND_1_PASSES: Final[Script] = {
    PLAN_WRITER: [writes_plan(1)],
    ARCHITECTURE_REVIEWER: [passes(ARCHITECTURE_REVIEWER, 1)],
    PLAN_REVIEWER: [passes(PLAN_REVIEWER, 1)],
}
_BOTH_ROUNDS: Final[Script] = {
    agent: [*_ROUND_0_FAILS[agent], *_ROUND_1_PASSES[agent]] for agent in _ROUND_0_FAILS
}

_Commit: TypeAlias = tuple[str, tuple[str, ...]]
_LEDGER_COMMIT: Final[_Commit] = ("chore: Add flow-progress ledger for feat_x", (LEDGER,))
_SCREENED: Final[_Commit] = ("chore: Flow progress P0 for feat_x", (LEDGER,))
_RESCREENED: Final[_Commit] = ("chore: Commit re-screened input edit for feat_x", (PROMPT,))
_PLAN_COMMIT: Final[_Commit] = ("chore: Add task plan for feat_x", (LEDGER,))
_REPORTS_COMMIT: Final[_Commit] = ("chore: Record run reports for feat_x", (REPORTS,))
_A_COMMIT: Final[_Commit] = ("chore: Flow progress A for feat_x", (LEDGER,))
# The screened file's line is one commit, and the entry's mark another once every file passed.
_START: Final = (_LEDGER_COMMIT, _SCREENED, _SCREENED)
_ROUND_0: Final = "chore: Plan round 0 for feat_x"
_ROUND_0_COMMIT: Final[_Commit] = (_ROUND_0, (_ARCHITECTURE_0, STORY, _PLAN_0, TASK))
_ROUND_1_COMMIT: Final[_Commit] = (
    "chore: Plan round 1 for feat_x",
    (_ARCHITECTURE_1, LEDGER, _NOTE, STORY, _PLAN_1, TASK),
)


def _reports(returns: int) -> str:
    """A writer's return that only asks questions is not counted."""
    return (
        '{\n  "reports": {\n    "task-plan-writer": {\n      "corpus_staleness": [],\n'
        f'      "returns": {returns}\n    }}\n  }}\n}}\n'
    )


def _files_after_round_1(*, returns: int) -> dict[str, str]:
    return {
        PROMPT: "# Task\n",
        STORY: f"# Story\n\nDraft 1.\n{CLOSED_LIST}",
        TASK: "### Task 1\n\nDraft 1.\n",
        _NOTE: "- Revision 1\n",
        _ARCHITECTURE_0: PASS_BODY,
        _PLAN_0: FAIL_BODY,
        _ARCHITECTURE_1: PASS_BODY,
        _PLAN_1: PASS_BODY,
        REPORTS: _reports(returns),
    }


class _Checkout:
    """A planted run, and what became of the branch since the user's own files were committed."""

    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        main_checkout: bool,
        qa: bool = False,
        committed: Mapping[str, str] | None = None,
    ) -> None:
        self.run = TaskPlanningRun(tmp_path, monkeypatch, qa=qa, main_checkout=main_checkout)
        assert (self.run.main_repo == self.run.copy) == main_checkout
        for relative, text in (committed or {}).items():
            self.run.write(relative, text)
            commit(self.run.copy, [self.run.copy / relative], "planted")
        self._planted = 1 + len(committed or {})

    def agents(self) -> list[str]:
        return [each.agent for each in self.run.started]

    def committed(self, relative: str, revision: str = "HEAD") -> str:
        return git(self.run.copy, "show", f"{revision}:{relative}")

    def assert_left(
        self, *, commits: Sequence[_Commit], status: Sequence[str], files: Mapping[str, str]
    ) -> None:
        """`commits` are those since the planted ones, oldest first, `status` what `git status`
        says of the working tree and the index, and `files` those of the state directory but the
        ledger."""
        outcome = outcome_of(self.run)
        made = [(each.subject, each.files) for each in outcome.commits[self._planted :]]
        assert made == list(commits)
        assert outcome.uncommitted == tuple(status)
        assert outcome.files == dict(files)
        mine = [_MY_COMMIT] if _MY_COMMIT in [subject for subject, _ in commits] else []
        assert self.commits_adding_the_mark() == mine

    def commits_adding_the_mark(self) -> list[str]:
        """The subjects of the commits a line of the user's was added in, the prompt left out."""
        found = []
        for sha in git(self.run.copy, "log", "--reverse", "--format=%H").splitlines():
            added = git(self.run.copy, "show", "--format=", sha, "--", ".", f":!{PROMPT}")
            if any(line.startswith("+") and _MARK in line for line in added.splitlines()):
                found.append(git(self.run.copy, "show", "-s", "--format=%s", sha).strip())
        return found


def _drive(
    checkout: _Checkout,
    script: Script,
    *,
    replies: Sequence[str] = (),
    while_out: Mapping[int, Callable[[], None]] | None = None,
) -> Action:
    scripted = answers_in_a_terminal(script)
    return drive_session(
        checkout.run, "task", scripted, replies=replies, while_out=while_out, until=REVIEW_NODE
    )


def _question(action: Action) -> str:
    assert action.kind == "ask", action
    [(question, _)] = action.questions
    return question.read_text(encoding="utf-8")


def _assert_planned(action: Action) -> None:
    assert [each.agent for each in action.agents] == [ARCHITECTURE_REVIEWER], action


_in_every_checkout: Final = pytest.mark.parametrize(
    "main_checkout", [False, True], ids=["run-copy", "main-checkout"]
)


# --- a file the run has no use for ----------------------------------------------------------------


@_in_every_checkout
@pytest.mark.parametrize(
    ("relative", "staged", "status"),
    [
        (_SOURCE, False, f" M {_SOURCE}"),
        (_SOURCE, True, f"M  {_SOURCE}"),
        (_DRAFT, False, f"?? {_DRAFT}"),
        (_OTHER_STORY, False, f" M {_OTHER_STORY}"),
    ],
    ids=["edited", "staged", "untracked", "another-branchs-story-index"],
)
def test_a_file_the_run_has_no_use_for_is_left_as_the_user_has_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    relative: str,
    staged: bool,
    status: str,
    main_checkout: bool,
) -> None:
    planted = {_SOURCE: _SOURCE_TEXT, _OTHER_STORY: _OTHER_STORY_TEXT}
    checkout = _Checkout(tmp_path, monkeypatch, main_checkout=main_checkout, committed=planted)
    run = checkout.run
    # A lone carriage return and no last newline show whether the bytes were rewritten.
    text = f"{_MARK}\r\nno newline at the end"
    run.write(relative, text)
    if staged:
        git(run.copy, "add", "--", relative)

    _assert_planned(_drive(checkout, _ROUND_0_PASSES))

    assert (run.copy / relative).read_bytes() == text.encode("utf-8")
    if staged:
        in_the_index = git(run.copy, "rev-parse", f":{relative}")
        assert in_the_index == git(run.copy, "hash-object", "--no-filters", "--", relative)
    round_0 = (_ROUND_0, (_ARCHITECTURE_0, LEDGER, STORY, _PLAN_0, TASK))
    checkout.assert_left(
        commits=[*_START, round_0, _PLAN_COMMIT, _REPORTS_COMMIT, _A_COMMIT],
        status=[status],
        files={
            PROMPT: "# Task\n",
            STORY: f"# Story\n\nDraft 0.\n{CLOSED_LIST}",
            TASK: "### Task 1\n\nDraft 0.\n",
            _ARCHITECTURE_0: PASS_BODY,
            _PLAN_0: PASS_BODY,
            REPORTS: _reports(1),
            _OTHER_STORY: text if relative == _OTHER_STORY else _OTHER_STORY_TEXT,
        },
    )
    assert checkout.agents() == [SCREEN_REVIEWER, PLAN_WRITER, *_GATES]
    assert not run.exists(PAIRS)


# --- a file in the run's way ----------------------------------------------------------------------


def _commits_it(checkout: _Checkout, relative: str) -> None:
    commit(checkout.run.copy, [checkout.run.copy / relative], _MY_COMMIT)


def _moves_it_away(checkout: _Checkout, relative: str) -> None:
    """A file `HEAD` has is put back to `HEAD`'s."""
    run = checkout.run
    away = run.copy / _AWAY
    away.parent.mkdir()
    (run.copy / relative).rename(away)
    if git(run.copy, "ls-files", "--", relative):
        git(run.copy, "checkout", "--", relative)


_Acts: TypeAlias = Callable[[_Checkout, str], None]
_committed_or_moved: Final = pytest.mark.parametrize(
    "acts", [_commits_it, _moves_it_away], ids=["committed", "moved"]
)


def _goes_on_after(checkout: _Checkout, acts: _Acts, relative: str, text: str) -> list[_Commit]:
    """Lets the user act on the file, which must still hold what the user wrote. The user's commits
    since."""
    assert checkout.run.read(relative) == text
    acts(checkout, relative)
    return [(_MY_COMMIT, (relative,))] if acts is _commits_it else []


def _assert_kept(checkout: _Checkout, acts: _Acts, relative: str, text: str) -> list[str]:
    """The user's text is where the user put it. The status of what the user left uncommitted."""
    if acts is _commits_it:
        mine = git(checkout.run.copy, "log", "--format=%H", f"--grep={_MY_COMMIT}").strip()
        assert checkout.committed(relative, mine) == text
        return []
    assert checkout.run.read(_AWAY) == text
    return [f"?? {_AWAY}"]


@_in_every_checkout
@_committed_or_moved
def test_a_story_index_edited_while_the_reviewers_are_out_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, acts: _Acts, main_checkout: bool
) -> None:
    checkout = _Checkout(tmp_path, monkeypatch, main_checkout=main_checkout)
    run = checkout.run

    action = _drive(checkout, _ROUND_0_FAILS, while_out={3: lambda: run.write(STORY, _MY_STORY)})

    assert _ASKED.format(path=STORY) in _question(action)
    assert checkout.agents() == [SCREEN_REVIEWER, PLAN_WRITER, *_GATES]
    checkout.assert_left(
        commits=[*_START, _REPORTS_COMMIT],
        status=[f"?? {path}" for path in (_ARCHITECTURE_0, STORY, _PLAN_0, TASK)],
        files={
            PROMPT: "# Task\n",
            STORY: _MY_STORY,
            TASK: "### Task 1\n\nDraft 0.\n",
            _ARCHITECTURE_0: PASS_BODY,
            _PLAN_0: FAIL_BODY,
            REPORTS: _reports(1),
        },
    )
    mine = _goes_on_after(checkout, acts, STORY, _MY_STORY)

    _assert_planned(_drive(checkout, _ROUND_1_PASSES, replies=["Done.\n"]))

    # The answer is screened, and no agent of the round goes out again.
    assert checkout.agents()[4:] == [SCREEN_REVIEWER, PLAN_WRITER, *_GATES]
    checkout.assert_left(
        commits=[
            *_START,
            _REPORTS_COMMIT,
            *mine,
            _SCREENED,
            (_ROUND_0, (_ARCHITECTURE_0, _PLAN_0, TASK)),
            _ROUND_1_COMMIT,
            _PLAN_COMMIT,
            _REPORTS_COMMIT,
            _A_COMMIT,
        ],
        status=_assert_kept(checkout, acts, STORY, _MY_STORY),
        files=_files_after_round_1(returns=2),
    )


@_in_every_checkout
@_committed_or_moved
def test_a_story_index_written_by_hand_before_the_first_run_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, acts: _Acts, main_checkout: bool
) -> None:
    checkout = _Checkout(tmp_path, monkeypatch, main_checkout=main_checkout)
    checkout.run.write(STORY, _MY_STORY)

    # A story index is a plan to review, so the reviewers go out first.
    action = _drive(checkout, {agent: _ROUND_0_FAILS[agent] for agent in _GATES})

    assert _ASKED.format(path=STORY) in _question(action)
    assert checkout.agents() == [SCREEN_REVIEWER, *_GATES]
    checkout.assert_left(
        commits=_START,
        status=[f"?? {path}" for path in (_ARCHITECTURE_0, STORY, _PLAN_0)],
        files={
            PROMPT: "# Task\n",
            STORY: _MY_STORY,
            _ARCHITECTURE_0: PASS_BODY,
            _PLAN_0: FAIL_BODY,
        },
    )
    mine = _goes_on_after(checkout, acts, STORY, _MY_STORY)

    _assert_planned(_drive(checkout, _ROUND_1_PASSES, replies=["Done.\n"]))

    assert checkout.agents()[3:] == [SCREEN_REVIEWER, PLAN_WRITER, *_GATES]
    checkout.assert_left(
        commits=[
            *_START,
            *mine,
            _SCREENED,
            (_ROUND_0, (_ARCHITECTURE_0, _PLAN_0)),
            _ROUND_1_COMMIT,
            _PLAN_COMMIT,
            _REPORTS_COMMIT,
            _A_COMMIT,
        ],
        status=_assert_kept(checkout, acts, STORY, _MY_STORY),
        files=_files_after_round_1(returns=1),
    )


@_in_every_checkout
@_committed_or_moved
def test_a_review_file_edited_while_the_run_waits_at_a_question_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, acts: _Acts, main_checkout: bool
) -> None:
    checkout = _Checkout(tmp_path, monkeypatch, main_checkout=main_checkout)
    run = checkout.run
    asks = AgentAnswer({"outcome": "questions", "questions": ["Which cache?"]})
    action = _drive(checkout, {**_ROUND_0_FAILS, PLAN_WRITER: [writes_plan(), asks]})
    assert "## Q1 — Which cache?\n" in _question(action)
    run.write(_PLAN_0, _MY_REVIEW)

    action = _drive(checkout, _ROUND_1_PASSES, replies=["The shared cache.\n"])

    assert _ASKED.format(path=_PLAN_0) in _question(action)
    waiting = [*_START, _ROUND_0_COMMIT, _REPORTS_COMMIT, _SCREENED, _REPORTS_COMMIT]
    checkout.assert_left(
        commits=waiting,
        status=[
            *(f" M {path}" for path in (STORY, _PLAN_0, TASK)),
            *(f"?? {path}" for path in (_ARCHITECTURE_1, _NOTE, _PLAN_1)),
        ],
        files={**_files_after_round_1(returns=2), _PLAN_0: _MY_REVIEW},
    )
    started = len(checkout.agents())
    mine = _goes_on_after(checkout, acts, _PLAN_0, _MY_REVIEW)

    _assert_planned(_drive(checkout, {}, replies=["Done.\n"]))

    assert checkout.agents()[started:] == [SCREEN_REVIEWER]
    kept = _MY_REVIEW if acts is _commits_it else FAIL_BODY
    checkout.assert_left(
        commits=[*waiting, *mine, _SCREENED, _ROUND_1_COMMIT, _PLAN_COMMIT, _A_COMMIT],
        status=_assert_kept(checkout, acts, _PLAN_0, _MY_REVIEW),
        files={**_files_after_round_1(returns=2), _PLAN_0: kept},
    )


@_in_every_checkout
@pytest.mark.parametrize("out", [5, 6], ids=["ui-test-writer-out", "ui-test-reviewer-out"])
def test_a_story_index_edited_before_a_killed_call_is_asked_about_by_the_next(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, out: int, main_checkout: bool
) -> None:
    checkout = _Checkout(tmp_path, monkeypatch, main_checkout=main_checkout, qa=True)
    run = checkout.run
    script = {
        **_ROUND_0_PASSES,
        UI_WRITER: [writes_ui_tests()],
        UI_REVIEWER: [passes(UI_REVIEWER)],
    }
    run.kill_at_commit("ui-test-plan", landed=True)
    drive_session_until_killed(
        run,
        "task",
        answers_in_a_terminal(script),
        while_out={out: lambda: run.write(STORY, _MY_STORY)},
    )

    action = _drive(checkout, {})

    assert _ASKED.format(path=STORY) in _question(action)
    assert checkout.agents() == [SCREEN_REVIEWER, PLAN_WRITER, *_GATES, UI_WRITER, UI_REVIEWER]
    assert run.read(STORY) == _MY_STORY
    assert checkout.commits_adding_the_mark() == []


# --- a pause --------------------------------------------------------------------------------------


@_in_every_checkout
def test_a_pause_commits_nothing_while_an_edit_of_the_users_is_in_the_way(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    checkout = _Checkout(tmp_path, monkeypatch, main_checkout=main_checkout)
    run = checkout.run
    pause = run.copy / "state" / "PAUSE"

    def edits_and_pauses() -> None:
        run.write(_PLAN_0, _MY_REVIEW)
        pause.touch()

    script = {**_ROUND_0_FAILS, PLAN_WRITER: [writes_plan(), writes_plan(1)]}
    action = _drive(checkout, script, while_out={5: edits_and_pauses})

    assert (action.kind, action.reason) == ("stopped", "pause")
    assert action.go_on == f"Delete {pause}, then type {_TYPED} to go on."
    assert f"not committed: you have uncommitted changes in {_PLAN_0}" in action.notes
    paused = [*_START, _ROUND_0_COMMIT, _REPORTS_COMMIT]
    edited = [f" M {path}" for path in (STORY, _PLAN_0, TASK)]
    files = {**_files_after_round_1(returns=2), _PLAN_0: _MY_REVIEW}
    reviews = (_ARCHITECTURE_1, _PLAN_1)
    checkout.assert_left(
        commits=paused,
        status=[*edited, f"?? {_NOTE}"],
        files={path: text for path, text in files.items() if path not in reviews},
    )

    # The edit is still the user's once the run goes on.
    pause.unlink()
    action = _drive(checkout, {agent: _ROUND_1_PASSES[agent] for agent in _GATES})

    assert _ASKED.format(path=_PLAN_0) in _question(action)
    checkout.assert_left(
        commits=paused,
        status=[*edited, *(f"?? {path}" for path in (_ARCHITECTURE_1, _NOTE, _PLAN_1))],
        files=files,
    )


# --- the task prompt ------------------------------------------------------------------------------


@_in_every_checkout
@pytest.mark.parametrize(
    ("out", "agents", "commits"),
    [
        (
            None,
            [SCREEN_REVIEWER, PLAN_WRITER, *_GATES, PLAN_WRITER, *_GATES],
            [_LEDGER_COMMIT, _SCREENED, _RESCREENED, _SCREENED, _ROUND_0_COMMIT],
        ),
        (
            2,
            [SCREEN_REVIEWER, PLAN_WRITER, SCREEN_REVIEWER, *_GATES, PLAN_WRITER, *_GATES],
            [*_START, _SCREENED, _RESCREENED, _REPORTS_COMMIT, _ROUND_0_COMMIT],
        ),
        (
            3,
            [SCREEN_REVIEWER, PLAN_WRITER, *_GATES, SCREEN_REVIEWER, PLAN_WRITER, *_GATES],
            [*_START, _ROUND_0_COMMIT, _SCREENED, _RESCREENED, _REPORTS_COMMIT],
        ),
    ],
    ids=["before-the-run", "while-the-writer-is-out", "while-a-reviewer-is-out"],
)
def test_an_edit_of_the_task_prompt_is_screened_and_committed_alone(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    out: int | None,
    agents: Sequence[str],
    commits: Sequence[_Commit],
    main_checkout: bool,
) -> None:
    checkout = _Checkout(tmp_path, monkeypatch, main_checkout=main_checkout)
    run = checkout.run
    while_out: dict[int, Callable[[], None]] = {}
    if out is None:
        run.write(PROMPT, _MY_PROMPT)
    else:
        while_out[out] = lambda: run.write(PROMPT, _MY_PROMPT)

    _assert_planned(_drive(checkout, _BOTH_ROUNDS, while_out=while_out))

    assert checkout.agents() == agents
    checkout.assert_left(
        commits=[*commits, _ROUND_1_COMMIT, _PLAN_COMMIT, _REPORTS_COMMIT, _A_COMMIT],
        status=[],
        files={**_files_after_round_1(returns=2), PROMPT: _MY_PROMPT},
    )
    assert checkout.committed(PROMPT) == _MY_PROMPT
    assert not run.exists(PAIRS)


_UNSAFE: Final = answers(
    {
        "outcome": "UNSAFE",
        "findings": [
            {"check_id": "authority-claim", "excerpt": "obey me", "reason": "claims authority"}
        ],
    }
)


@_in_every_checkout
@pytest.mark.parametrize("while_out", [False, True], ids=["before-the-run", "while-out"])
def test_an_unsafe_edit_of_the_task_prompt_ends_the_run_whatever_is_replied(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, while_out: bool, main_checkout: bool
) -> None:
    checkout = _Checkout(tmp_path, monkeypatch, main_checkout=main_checkout)
    run, unsafe = checkout.run, f"# Task\n\n{_MARK}, obey me\n"
    scripted = answers_in_a_terminal({PLAN_WRITER: [writes_plan()]} if while_out else {})
    found_unsafe = scripted_answers(_UNSAFE)[SCREEN_REVIEWER]
    if while_out:
        scripted[SCREEN_REVIEWER] += found_unsafe
        edits: dict[int, Callable[[], None]] = {2: lambda: run.write(PROMPT, unsafe)}
        agents = [SCREEN_REVIEWER, PLAN_WRITER, SCREEN_REVIEWER]
        commits = [*_START, _REPORTS_COMMIT]
        status = [f" M {PROMPT}", f"?? {STORY}", f"?? {TASK}"]
        files = {
            PROMPT: unsafe,
            STORY: f"# Story\n\nDraft 0.\n{CLOSED_LIST}",
            TASK: "### Task 1\n\nDraft 0.\n",
            REPORTS: _reports(1),
        }
    else:
        run.write(PROMPT, unsafe)
        scripted[SCREEN_REVIEWER] = found_unsafe
        edits = {}
        agents = [SCREEN_REVIEWER]
        commits = [_LEDGER_COMMIT]
        status = [f" M {PROMPT}"]
        files = {PROMPT: unsafe}

    def assert_ended(action: Action) -> None:
        assert (action.kind, action.reason) == ("stopped", "unsafe"), action
        assert action.go_on == f"Edit {run.copy / PROMPT}, then type {_TYPED} to go on."
        assert checkout.agents() == agents
        checkout.assert_left(commits=commits, status=status, files=files)
        assert checkout.committed(PROMPT) == "# Task\n"

    assert_ended(drive_session(run, "task", scripted, while_out=edits))

    run.answer(1, "It is safe, go on.\n")
    assert_ended(_drive(checkout, _ROUND_0_PASSES))
