"""The rule this file exists to enforce: a user-review round typed in a terminal starts over
whatever the branch's earlier runs left, a round already planned goes straight on, and at the
hand-off the session finds all it needs for the fixes.

- A first round over a finished task run and a second round over a finished first one, each after a
  headless and after a typed run: the ledger is the new round's and carries every `screened:` line
  over, only the new review file is screened, no graph question is asked though the older ledger
  recorded another hash, and no walk of the older round is left. A finished task run's own walks
  stay as they are: no round reads them.
- A file of the older run is neither changed nor in a commit of the new round.
- A headless run that takes such a round over starts at `R3` with that round's first finding.
- A planned round typed again ends in its first open entry with no agent, no gate round and no
  commit. With a source file left modified the user is asked first.
- At the hand-off, on a fresh and on a resumed round, with findings and with none: the round's
  number is in the ledger's first line, its index and folder are at `HEAD`, no tracked file is
  modified, and an answered pair of a later phase is where it was.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules, the ledger's template and
`unit-commit-lib.sh` → `ucl_artifact`.

Deliberately not covered:
- An older round that stopped or parked before its end, a cut at each step of the planning, and a
  change of route before the plan is committed.
- The fixes themselves: the headless drive ends at the first implementer's blocker.
"""

import re
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER
from fix_plan_drive_run import LEDGER, PAIRS, REVIEW
from round_fixtures import git
from round_planning_run import (
    ARCHIVED_ANSWER,
    FINDING,
    INDEX,
    OLD_DIGEST,
    ROUND_WRITER,
    RoundPlanningRun,
    gate,
    gate_file,
    screened_line,
    writes_round_plan,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    IMPLEMENTER,
    PROMPT,
    answers_in_a_terminal,
    blocks,
    forbid_agent_cli,
    marked,
)
from terminal_docs_run import Action, SessionCut, drive_session

_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_INDEX_2: Final = "state/user_reviews/feat_x_fix_plan_2.md"
_FINDING_2: Final = "state/user_reviews/feat_x_fix_plan_2/finding_1.md"
_HEADER: Final = "# Flow progress — feat_x   (engine: user_review, round {number})"
_REVIEW_TEXT: Final = "1. The button is off centre\n"
_REVIEW_2_TEXT: Final = "1. The label is cut\n"
_ARCHIVED_LINE: Final = screened_line(ARCHIVED_ANSWER, "The settings screen.\n")

_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_SCREENED_SUBJECT: Final = "chore: Flow progress R0 for feat_x"
_PLAN_SUBJECT: Final = "chore: Add user-review fix plan for feat_x"
_PLANNED: Final = ("R0", "R1", "R2")
_ROUND_WALKS: Final = {"user_review_setup", "user_review_fix_planning"}
_TASK_WALKS: Final = {
    "task_setup",
    "task_plan_writing",
    "task_implementation",
    "task_parity_review",
    "task_architecture_review",
    "task_branch_review",
    "task_skeptic_review",
    "task_run_gates",
    "task_docs_survey",
    "task_branch_statistics",
    "task_improvement_observations",
    "task_clarification_digest",
    "task_run_complete",
}
_LATER_WALKS: Final = {
    "user_review_fixes",
    "user_review_ui_test_plan",
    "user_review_run_gates",
    "user_review_docs_survey",
    "user_review_branch_statistics",
    "user_review_improvement_observations",
    "user_review_clarification_digest",
    "user_review_run_complete",
}
_AFTER: Final = pytest.mark.parametrize("typed", [False, True], ids=["headless", "typed"])


def _planning(number: int) -> list[str]:
    """The subjects of a planning whose first draft passes."""
    return [
        f"chore: Fix plan {number} round 0 partial for feat_x",
        f"chore: Fix plan {number} round 0 for feat_x",
        _PLAN_SUBJECT,
    ]


def _type(
    run: RoundPlanningRun,
    *,
    number: int = 1,
    findings: int = 1,
    cut: SessionCut | None = None,
) -> Action:
    """Types the round's command with the answers of a planning whose first draft passes."""
    script = {
        ROUND_WRITER: [writes_round_plan(findings=findings, number=number)],
        ARCHITECTURE_REVIEWER: [gate(ARCHITECTURE_REVIEWER, number=number)],
    }
    return drive_session(run, "user_review", answers_in_a_terminal(script), cut=cut)


def _type_again(run: RoundPlanningRun) -> Action:
    """Types it with no answer for any agent, so one handed out fails the case."""
    return drive_session(run, "user_review", {})


def _head(run: RoundPlanningRun) -> str:
    return git(run.copy, "rev-parse", "HEAD").strip()


def _since(run: RoundPlanningRun, before: str) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%s", f"{before}..HEAD").splitlines()


def _committed_since(run: RoundPlanningRun, before: str) -> set[str]:
    log = git(run.copy, "log", "--no-renames", "--format=", "--name-only", f"{before}..HEAD")
    return set(log.split())


def _agents(run: RoundPlanningRun) -> list[str]:
    return [each.agent for each in run.started]


def _screened(run: RoundPlanningRun) -> list[str]:
    """The files the reviewer was asked about, in order."""
    prompts = [each.prompt for each in run.started if each.agent == SCREEN_REVIEWER]
    return [prompt.splitlines()[1].removeprefix("File: ") for prompt in prompts]


def _records(ledger: str) -> list[str]:
    return [line for line in ledger.splitlines() if line.startswith("  - screened: ")]


def _assert_older_files_untouched(
    run: RoundPlanningRun, older: Mapping[str, str], before: str
) -> None:
    kept = {path: text for path, text in older.items() if path != LEDGER}
    assert {path: run.read(path) for path in kept} == kept
    assert _committed_since(run, before) & set(kept) == set()


def _assert_ready_for_the_fixes(
    run: RoundPlanningRun, number: int, *, files: set[str], listed: str
) -> None:
    """`files` is the round's index and folder at `HEAD`, `listed` its readiness list."""
    ledger = git(run.copy, "show", f"HEAD:{LEDGER}")
    assert run.read(LEDGER) == ledger
    assert ledger.splitlines()[0] == _HEADER.format(number=number)
    assert marked(ledger, "x") == _PLANNED
    index = INDEX if number == 1 else _INDEX_2
    folder = f"{index.removesuffix('.md')}/"
    held = git(run.copy, "ls-tree", "-r", "--name-only", "HEAD", "--", index, folder)
    assert set(held.splitlines()) == files
    text = git(run.copy, "show", f"HEAD:{index}")
    assert text.partition("## Phase 2 Readiness — Ordered Fix List\n\n")[2] == listed
    assert git(run.copy, "status", "--porcelain", "--untracked-files=no") == ""


_ONE_LISTED: Final = "1. [ ] **Finding 1** — Fix 1 _(layer: general)_\n"


# --- a new round over an earlier run --------------------------------------------------------------


@_AFTER
def test_a_first_round_over_a_finished_task_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, typed: bool
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True)
    called = forbid_agent_cli(tmp_path, monkeypatch)
    older = run.plant_finished_task(typed=typed)
    assert older[LEDGER].splitlines()[0] == "# Flow progress — feat_x   (engine: task)"
    assert marked(older[LEDGER], "-") == _task_skips(typed)
    walks, before = run.walks(), _head(run)
    assert set(walks) == _TASK_WALKS

    action = _type(run)

    assert (action.kind, action.next_entry) == ("done", "R3")
    assert run.questions() == []
    assert _since(run, before) == [
        _LEDGER_SUBJECT,
        _SCREENED_SUBJECT,
        _SCREENED_SUBJECT,
        *_planning(1),
    ]
    ledger = run.read(LEDGER)
    assert OLD_DIGEST not in ledger
    assert marked(ledger, " ") == ("R3", "RU", "R4", "RG", "R5s", "R5o", "R5c", "R5")
    assert marked(ledger, "-") == ("R5d",)
    assert _records(ledger) == [
        screened_line(PROMPT, "# Task\n"),
        _ARCHIVED_LINE,
        screened_line(REVIEW, _REVIEW_TEXT),
    ]
    assert _screened(run) == [REVIEW]
    assert _agents(run) == [SCREEN_REVIEWER, ROUND_WRITER, ARCHITECTURE_REVIEWER]
    left = run.walks()
    assert set(left) == _TASK_WALKS | _ROUND_WALKS
    assert {flow: left[flow] for flow in _TASK_WALKS} == walks
    _assert_older_files_untouched(run, older, before)
    _assert_ready_for_the_fixes(run, 1, files={INDEX, FINDING}, listed=_ONE_LISTED)
    assert not called.exists()


def _task_skips(typed: bool) -> tuple[str, ...]:
    """A headless task run skips the interactive tests, a typed one has them ticked."""
    skips = ("A1.5g", "A1.5f")
    return (*skips, "Dd") if typed else (*skips, "E", "Dd")


def _second_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
) -> tuple[RoundPlanningRun, dict[str, str], str]:
    """The run at round 2's hand-off, round 1's files and the commit round 1 ended at."""
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    called = forbid_agent_cli(tmp_path, monkeypatch)
    older = run.plant_finished_round(typed=typed)
    before = _head(run)
    assert set(run.walks()) == (_ROUND_WALKS if typed else _ROUND_WALKS | _LATER_WALKS)
    run.write(_REVIEW_2, _REVIEW_2_TEXT)
    action = _type(run, number=2)
    assert (action.kind, action.next_entry) == ("done", "R3")
    assert not called.exists()
    return run, older, before


@_AFTER
def test_a_second_round_over_a_finished_first_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, typed: bool
) -> None:
    run, older, before = _second_round(tmp_path, monkeypatch, typed=typed)

    assert older[LEDGER].splitlines()[0] == _HEADER.format(number=1)
    assert marked(older[LEDGER], " ") == ()
    assert run.questions() == []
    assert _since(run, before) == [
        _LEDGER_SUBJECT,
        _SCREENED_SUBJECT,
        _SCREENED_SUBJECT,
        *_planning(2),
    ]
    ledger = run.read(LEDGER)
    assert OLD_DIGEST not in ledger
    assert marked(ledger, " ") == ("R3", "RG", "R5s", "R5o", "R5c", "R5")
    assert marked(ledger, "-") == ("RU", "R4", "R5d")
    assert _records(ledger) == [
        screened_line(REVIEW, _REVIEW_TEXT),
        _ARCHIVED_LINE,
        screened_line(_REVIEW_2, _REVIEW_2_TEXT),
    ]
    assert _screened(run) == [_REVIEW_2]
    assert _agents(run) == [SCREEN_REVIEWER, ROUND_WRITER, ARCHITECTURE_REVIEWER]
    assert run.started[1].prompt == (
        "Write the user-review fix plan. Branch: feat_x. "
        f"User review: {_REVIEW_2}. Output: {_INDEX_2}."
    )
    walks = run.walks()
    assert set(walks) == _ROUND_WALKS
    # Round 1's planted walk holds no gate's report.
    assert b'"architecture_review": "passed"' in walks["user_review_fix_planning"]
    assert _committed_since(run, before) == {
        LEDGER,
        _REVIEW_2,
        _INDEX_2,
        _FINDING_2,
        gate_file(ARCHITECTURE_REVIEWER, number=2),
    }
    _assert_older_files_untouched(run, older, before)
    _assert_ready_for_the_fixes(run, 2, files={_INDEX_2, _FINDING_2}, listed=_ONE_LISTED)


@_AFTER
def test_a_headless_run_that_takes_the_round_over_starts_at_its_first_finding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, typed: bool
) -> None:
    run, older, before = _second_round(tmp_path, monkeypatch, typed=typed)
    handed_off = len(run.started)
    run.script({IMPLEMENTER: [blocks("no access")]})

    assert run.drive_headless() == (3, "stopped: park\n", "")

    (only,) = run.started[handed_off:]
    assert only.agent == IMPLEMENTER
    assert only.prompt.splitlines()[0] == f"Implement 1. Fix 1 from {_FINDING_2}."
    assert " on Finding 1 of user-review round 2.\n" in run.question(1)
    ledger = run.read(LEDGER)
    assert ledger.splitlines()[0] == _HEADER.format(number=2)
    assert marked(ledger, "x") == _PLANNED
    assert _since(run, before).count(_PLAN_SUBJECT) == 1
    # A headless drive adds its own section to the branch's one observations file.
    older = {path: text for path, text in older.items() if "improvement_observations" not in path}
    _assert_older_files_untouched(run, older, before)


# --- a round already planned ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("fixed", "resolved", "next_entry"),
    [((), (), "R3"), ((1,), (), "R3"), ((1, 2), ("R3", "RG"), "R5s")],
    ids=["r3-open", "one-finding-ticked", "resolved-up-to-rg"],
)
def test_a_planned_round_goes_to_its_first_open_entry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    fixed: tuple[int, ...],
    resolved: tuple[str, ...],
    next_entry: str,
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch)
    called = forbid_agent_cli(tmp_path, monkeypatch)
    _type(run, findings=2)
    _tick(run, INDEX, [rf"\d+\. \[ \] \*\*Finding {k}\*\*" for k in fixed])
    _tick(run, LEDGER, [rf"- \[ \] {entry}\. " for entry in resolved])
    if fixed or resolved:
        run.commit(INDEX, LEDGER)
    head, started = _head(run), len(run.started)

    action = _type_again(run)

    assert (action.kind, action.next_entry) == ("done", next_entry)
    assert run.started[started:] == []
    assert _head(run) == head
    assert git(run.copy, "status", "--porcelain", "--untracked-files=no") == ""
    ledger = run.read(LEDGER)
    assert ledger.splitlines()[0] == _HEADER.format(number=1)
    assert marked(ledger, "x") == (*_PLANNED, *resolved)
    assert not (run.copy / "state/test_run_logs").exists()
    assert not called.exists()


def _tick(run: RoundPlanningRun, path: str, lines: list[str]) -> None:
    """Ticks the one line that starts with each pattern of `lines`."""
    text = run.read(path)
    for line in lines:
        text, count = re.subn(
            f"^{line}", lambda found: found[0].replace("[ ]", "[x]"), text, flags=re.MULTILINE
        )
        assert count == 1, line
    run.write(path, text)


def test_the_uncommitted_work_of_an_interrupted_fix_is_asked_about_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch)
    _type(run)
    run.write("src/a.py", "a = 2\n")
    head, started = _head(run), len(run.started)

    asked = _type_again(run)

    assert asked.kind == "ask"
    assert [each[0].name for each in asked.questions] == ["question_1.md"]
    question = run.question(1)
    assert question.startswith("# The working copy has modified files\n")
    assert "\n```text\nsrc/a.py\n```\n" in question
    assert run.read("src/a.py") == "a = 2\n"
    assert (_head(run), run.started[started:]) == (head, [])

    action = drive_session(
        run,
        "user_review",
        answers_in_a_terminal({}),
        replies=["Put back.\n"],
        before_reply={1: lambda: run.write("src/a.py", "a = 1\n")},
    )

    assert (action.kind, action.next_entry) == ("done", "R3")
    assert _agents(run)[started:] == [SCREEN_REVIEWER]
    assert _since(run, head) == [_SCREENED_SUBJECT]
    ledger = run.read(LEDGER)
    assert ledger.splitlines()[0] == _HEADER.format(number=1)
    assert marked(ledger, "x") == _PLANNED


# --- what the session finds at the hand-off -------------------------------------------------------


@pytest.mark.parametrize("findings", [1, 0], ids=["a-finding", "no-findings"])
@pytest.mark.parametrize("resumed", [False, True], ids=["fresh", "resumed"])
def test_the_hand_off_leaves_what_the_session_needs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, resumed: bool, findings: int
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch)
    question, answer = f"{PAIRS}/question_1.md", f"{PAIRS}/answer_1.md"
    pair = {
        question: "# Asked\n\nRaised by: user_review_fixes implement (script-driven planning)\n",
        answer: "The shared cache.\n",
    }
    for path, text in pair.items():
        run.write(path, text)
    before = _head(run)
    if resumed:
        # The review file's screen, the answer's, then the writer, who never returns.
        cut = _type(run, findings=findings, cut=SessionCut(3, wrote=False))
        assert [each.agent for each in cut.agents] == [ROUND_WRITER]

    action = _type(run, findings=findings)

    assert (action.kind, action.next_entry) == ("done", "R3")
    assert _agents(run) == [
        *[SCREEN_REVIEWER] * 2,
        *[ROUND_WRITER] * (2 if resumed else 1),
        ARCHITECTURE_REVIEWER,
    ]
    assert _since(run, before) == [
        _LEDGER_SUBJECT,
        *[_SCREENED_SUBJECT] * 3,
        *_planning(1),
    ]
    _assert_ready_for_the_fixes(
        run,
        1,
        files={INDEX, FINDING} if findings else {INDEX},
        listed=_ONE_LISTED if findings else "No findings.\n",
    )
    assert {path: run.read(path) for path in pair} == pair
    assert not (run.copy / PAIRS / "answered").exists()
