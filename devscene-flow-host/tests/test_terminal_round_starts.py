"""The rule this file exists to enforce: a user-review round typed in a terminal starts over
whatever the branch's earlier runs left, a round already planned goes to its first open fix, a round
whose fixes are all committed goes to its first open step and touches nothing, and at the hand-off
the session finds all it needs for the steps after the fixes.

- A first round over a finished task run and a second round over a finished first one, each after a
  headless and after a typed run: the ledger is the new round's and carries every `screened:` line
  over, only the new review file is screened, no graph question is asked though the older ledger
  recorded another hash, and no walk of the older round is left. A finished task run's own walks
  stay as they are: no round reads them.
- A file of the older run is neither changed nor in a commit of the new round. A fix the older round
  had started is not gone on with, and what it left uncommitted is in no commit of the new round.
- A headless run that takes such a round over starts at `R3` with that round's first finding.
- A planned round typed again hands out the implementer of its first open finding first, or no agent
  when none is open.
- A round with `R3` resolved, typed again, ends in its first open entry with no question, no agent,
  no gate round and no commit, and every file a later step left uncommitted keeps its bytes.
- A tick of `RU`, `R4`, `R5s` or `R5o` that no commit holds is taken back, so its step comes next,
  and what the step wrote keeps its bytes.
- At the hand-off, on a fresh and on a resumed round, with findings and with none: the round's
  number is in the ledger's first line, its index and folder are at `HEAD` with every entry `[x]`,
  no file is uncommitted, and an answered pair of a later phase is where it was.
- In every case the agent CLI first on `PATH` is never called: the typed route starts no agent
  session.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Where a
case is not about the fixes, the plan lists its finding as `[x]`. Every expected value is a literal
written from the task plan's rules, the ledger's template and `unit-commit-lib.sh` → `ucl_artifact`
and `ucl_subject`.

Deliberately not covered:
- An older round that stopped or parked before its plan was committed, a cut at each step of the
  planning, and a change of route before the plan is committed.
- What an interrupted fix of the same round leaves, and a file the user changes during the fixes.
"""

from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER
from fix_item_drive_run import Fix
from fix_plan_drive_run import LEDGER, PAIRS, REVIEW
from round_fixtures import git
from round_planning_run import (
    ARCHIVED_ANSWER,
    FINDING,
    INDEX,
    LAYER_REVIEWER,
    OLD_DIGEST,
    ROUND_WRITER,
    RoundPlanningRun,
    fix_review_file,
    gate,
    gate_file,
    reviews_fix,
    screened_line,
    writes_round_plan,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    IMPLEMENTER,
    OBSERVATIONS,
    PROMPT,
    STATISTICS,
    UI_INDEX,
    AgentAnswer,
    Script,
    answers_in_a_terminal,
    blocks,
    forbid_agent_cli,
    implements,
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
_FIX_SUBJECT: Final = "fix: User review finding 1 — Centre the button."
_FIXED_SUBJECT: Final = "chore: Flow progress R3 for feat_x"
_PLANNED: Final = ("R0", "R1", "R2")
_FIXED: Final = (*_PLANNED, "R3")

_BUTTON: Final = Fix(1, "Centre the button")
_LABEL: Final = Fix(2, "Share the label")
_SOURCE: Final = "src/a.py"
_IMPLEMENT: Final = (
    "Implement {title} from {finding}.\n"
    "layer: app\nlayers[].path: src\nlayers[].conventions: app.md"
)
_IMPLEMENT_1: Final = _IMPLEMENT.format(title="1. Centre the button", finding=FINDING)
_IMPLEMENT_2: Final = _IMPLEMENT.format(
    title="2. Share the label", finding="state/user_reviews/feat_x_fix_plan/finding_2.md"
)

_ROUND_WALKS: Final = {"user_review_setup", "user_review_fix_planning", "user_review_fixes"}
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
    "user_review_ui_test_plan",
    "user_review_run_gates",
    "user_review_docs_survey",
    "user_review_branch_statistics",
    "user_review_improvement_observations",
    "user_review_clarification_digest",
    "user_review_run_complete",
}
_AFTER: Final = pytest.mark.parametrize("typed", [False, True], ids=["headless", "typed"])


@pytest.fixture(autouse=True)
def _no_agent_session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    called = forbid_agent_cli(tmp_path, monkeypatch)
    yield
    assert not called.exists(), called.read_text(encoding="utf-8")


def _planning(number: int) -> list[str]:
    """The subjects of a planning whose first draft passes."""
    return [
        f"chore: Fix plan {number} round 0 partial for feat_x",
        f"chore: Fix plan {number} round 0 for feat_x",
        _PLAN_SUBJECT,
    ]


def _plans(plan: AgentAnswer, number: int = 1) -> dict[str, list[AgentAnswer]]:
    """The answers of a planning whose first draft, `plan`, passes."""
    return {
        ROUND_WRITER: [plan],
        ARCHITECTURE_REVIEWER: [gate(ARCHITECTURE_REVIEWER, number=number)],
    }


def _type(
    run: RoundPlanningRun,
    script: Script | None = None,
    *,
    cut: SessionCut | None = None,
    until: str | None = None,
) -> Action:
    """Types the round's command. Without a `script` no agent has an answer, so one handed out
    before `until` fails the case."""
    answers = {} if script is None else answers_in_a_terminal(script)
    return drive_session(run, "user_review", answers, cut=cut, until=until)


def _head(run: RoundPlanningRun) -> str:
    return git(run.copy, "rev-parse", "HEAD").strip()


def _since(run: RoundPlanningRun, before: str) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%s", f"{before}..HEAD").splitlines()


def _committed_since(run: RoundPlanningRun, before: str) -> set[str]:
    log = git(run.copy, "log", "--no-renames", "--format=", "--name-only", f"{before}..HEAD")
    return set(log.split())


def _uncommitted(run: RoundPlanningRun) -> list[str]:
    return git(run.copy, "status", "--porcelain", "--untracked-files=all").splitlines()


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


def _assert_ready_for_the_session(
    run: RoundPlanningRun, number: int, *, files: set[str], listed: str
) -> None:
    """`files` is the round's index and folder at `HEAD`, `listed` its readiness list."""
    ledger = git(run.copy, "show", f"HEAD:{LEDGER}")
    assert run.read(LEDGER) == ledger
    assert ledger.splitlines()[0] == _HEADER.format(number=number)
    assert marked(ledger, "x") == _FIXED
    index = INDEX if number == 1 else _INDEX_2
    folder = f"{index.removesuffix('.md')}/"
    held = git(run.copy, "ls-tree", "-r", "--name-only", "HEAD", "--", index, folder)
    assert set(held.splitlines()) == files
    text = git(run.copy, "show", f"HEAD:{index}")
    readiness = text.partition("## Phase 2 Readiness — Ordered Fix List\n\n")[2]
    assert readiness.partition("\n## ")[0] == listed
    assert _uncommitted(run) == []


_ONE_LISTED: Final = "1. [x] **Finding 1** — Fix 1 _(layer: general)_\n"


# --- a new round over an earlier run --------------------------------------------------------------


@_AFTER
def test_a_first_round_over_a_finished_task_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, typed: bool
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True)
    older = run.plant_finished_task(typed=typed)
    assert older[LEDGER].splitlines()[0] == "# Flow progress — feat_x   (engine: task)"
    assert marked(older[LEDGER], "-") == _task_skips(typed)
    walks, before = run.walks(), _head(run)
    assert set(walks) == _TASK_WALKS

    action = _type(run, _plans(writes_round_plan()))

    assert (action.kind, action.next_entry) == ("done", "RU")
    assert run.questions() == []
    assert _since(run, before) == [
        _LEDGER_SUBJECT,
        _SCREENED_SUBJECT,
        _SCREENED_SUBJECT,
        *_planning(1),
        _FIXED_SUBJECT,
    ]
    ledger = run.read(LEDGER)
    assert OLD_DIGEST not in ledger
    assert marked(ledger, " ") == ("RU", "R4", "RG", "R5s", "R5o", "R5c", "R5")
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
    _assert_ready_for_the_session(run, 1, files={INDEX, FINDING}, listed=_ONE_LISTED)


def _task_skips(typed: bool) -> tuple[str, ...]:
    """A headless task run skips the interactive tests, a typed one has them ticked."""
    skips = ("A1.5g", "A1.5f")
    return (*skips, "Dd") if typed else (*skips, "E", "Dd")


def _before_round_2(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
) -> tuple[RoundPlanningRun, dict[str, str], str]:
    """A run with round 2's review file, round 1's files and the commit round 1 ended at."""
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    older = run.plant_finished_round(typed=typed)
    before = _head(run)
    assert set(run.walks()) == (_ROUND_WALKS if typed else _ROUND_WALKS | _LATER_WALKS)
    run.write(_REVIEW_2, _REVIEW_2_TEXT)
    return run, older, before


@_AFTER
def test_a_second_round_over_a_finished_first_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, typed: bool
) -> None:
    run, older, before = _before_round_2(tmp_path, monkeypatch, typed=typed)
    assert older[LEDGER].splitlines()[0] == _HEADER.format(number=1)
    assert marked(older[LEDGER], " ") == ()

    action = _type(run, _plans(writes_round_plan(number=2), 2))

    assert (action.kind, action.next_entry) == ("done", "RG")
    assert run.questions() == []
    assert _since(run, before) == [
        _LEDGER_SUBJECT,
        _SCREENED_SUBJECT,
        _SCREENED_SUBJECT,
        *_planning(2),
        _FIXED_SUBJECT,
    ]
    ledger = run.read(LEDGER)
    assert OLD_DIGEST not in ledger
    assert marked(ledger, " ") == ("RG", "R5s", "R5o", "R5c", "R5")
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
    _assert_ready_for_the_session(run, 2, files={_INDEX_2, _FINDING_2}, listed=_ONE_LISTED)


@_AFTER
def test_a_headless_run_that_takes_the_round_over_starts_at_its_first_finding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, typed: bool
) -> None:
    run, older, before = _before_round_2(tmp_path, monkeypatch, typed=typed)
    plan = writes_round_plan(fixes=[_BUTTON], number=2)
    assert _type(run, _plans(plan, 2), until="implement").kind == "dispatch"
    handed_off = len(run.started)
    run.script({IMPLEMENTER: [blocks("no access")]})

    assert run.drive_headless() == (3, "stopped: park\n", "")

    (only,) = run.started[handed_off:]
    assert only.agent == IMPLEMENTER
    assert only.prompt.splitlines()[0] == f"Implement 1. Centre the button from {_FINDING_2}."
    assert " on Finding 1 of user-review round 2.\n" in run.question(1)
    ledger = run.read(LEDGER)
    assert ledger.splitlines()[0] == _HEADER.format(number=2)
    assert marked(ledger, "x") == _PLANNED
    assert _since(run, before).count(_PLAN_SUBJECT) == 1
    # A headless drive adds its own section to the branch's one observations file.
    older = {path: text for path, text in older.items() if path != OBSERVATIONS}
    _assert_older_files_untouched(run, older, before)


def test_a_fix_an_older_round_had_started_is_neither_gone_on_with_nor_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    run.plant_planned(_BUTTON, _LABEL, typed=True)
    left = implements({_SOURCE: "a = 9\n", "src/older.py": "older = 1\n"})
    cut = _type(run, {IMPLEMENTER: [left]}, cut=SessionCut(1, wrote=True))
    assert [each.prompt for each in cut.agents] == [_IMPLEMENT_1]
    assert "user_review_fixes" in run.walks()
    before, started = _head(run), len(run.started)
    run.write(_REVIEW_2, _REVIEW_2_TEXT)
    script = {
        **_plans(writes_round_plan(fixes=[_BUTTON], number=2), 2),
        IMPLEMENTER: [implements({"src/b.py": "b = 1\n"})],
        LAYER_REVIEWER: [reviews_fix(1)],
    }

    # The changed file is asked about before the planning, and the user puts it back.
    action = drive_session(
        run,
        "user_review",
        answers_in_a_terminal(script),
        replies=["Put back.\n"],
        before_reply={1: lambda: run.write(_SOURCE, "a = 1\n")},
    )

    assert (action.kind, action.next_entry) == ("done", "RG")
    question = run.read(f"{PAIRS}/answered/question_1.md")
    assert question.startswith("# The working copy has modified files\n")
    assert "\n```text\nsrc/a.py\n```\n" in question
    assert _agents(run)[started:] == [
        *[SCREEN_REVIEWER] * 2,
        ROUND_WRITER,
        ARCHITECTURE_REVIEWER,
        IMPLEMENTER,
        LAYER_REVIEWER,
    ]
    assert run.started[-2].prompt == _IMPLEMENT.format(
        title="1. Centre the button", finding=_FINDING_2
    )
    assert _since(run, before) == [
        _LEDGER_SUBJECT,
        *[_SCREENED_SUBJECT] * 3,
        *_planning(2),
        _FIX_SUBJECT,
        _FIXED_SUBJECT,
    ]
    assert run.read(LEDGER).splitlines()[0] == _HEADER.format(number=2)
    # The older round's plan keeps both its fixes open.
    assert run.read(INDEX).count(". [ ] **Finding ") == 2
    assert _committed_since(run, before) == {
        LEDGER,
        _REVIEW_2,
        _INDEX_2,
        _FINDING_2,
        gate_file(ARCHITECTURE_REVIEWER, number=2),
        "src/b.py",
        fix_review_file(1),
    }
    assert _uncommitted(run) == ["?? src/older.py"]
    assert run.read("src/older.py") == "older = 1\n"


# --- a round already planned ----------------------------------------------------------------------


def test_a_planned_round_with_no_fix_made_goes_to_its_first_finding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    run.plant_planned(_BUTTON, _LABEL, typed=True)
    head = _head(run)

    action = _type(run, until="implement")

    assert [(each.agent, each.prompt) for each in action.agents] == [(IMPLEMENTER, _IMPLEMENT_1)]
    assert (_head(run), run.started) == (head, [])
    assert _uncommitted(run) == []
    assert marked(run.read(LEDGER), "x") == _PLANNED


def test_a_planned_round_with_its_first_fix_committed_goes_to_the_second(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    run.plant_planned(_BUTTON, _LABEL, typed=True)
    planned = _head(run)
    first = {IMPLEMENTER: [implements({_SOURCE: "a = 2\n"})], LAYER_REVIEWER: [reviews_fix(1)]}
    # The third agent is the second finding's implementer.
    _type(run, first, cut=SessionCut(3, wrote=False))
    assert _since(run, planned) == [_FIX_SUBJECT]
    assert _committed_since(run, planned) == {_SOURCE, INDEX, fix_review_file(1)}
    head, started = _head(run), len(run.started)

    action = _type(run, until="implement")

    assert [(each.agent, each.prompt) for each in action.agents] == [(IMPLEMENTER, _IMPLEMENT_2)]
    assert (_head(run), run.started[started:]) == (head, [])
    assert _uncommitted(run) == []
    assert run.read(_SOURCE) == "a = 2\n"
    assert marked(run.read(LEDGER), "x") == _PLANNED


def test_a_planned_round_with_nothing_to_fix_hands_out_no_agent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    run.plant_planned(typed=True)
    planned = _head(run)

    action = _type(run)

    assert (action.kind, action.next_entry) == ("done", "RG")
    assert run.started == []
    assert _since(run, planned) == [_FIXED_SUBJECT]
    assert _committed_since(run, planned) == {LEDGER}
    _assert_ready_for_the_session(run, 1, files={INDEX, FINDING}, listed=_ONE_LISTED)


# --- a round whose fixes are all committed --------------------------------------------------------

_UI_PLAN: Final = "# UI tests\n\n1. [ ] **Test 1** — The button\n"
_TEST_FIX_PLAN: Final = "state/test_fix_plans/feat_x_user_review_1_round_1.md"


def _fixed_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, resolved: Sequence[str]
) -> RoundPlanningRun:
    """`HEAD` holds a UI-test plan and the round's ledger with `R3` and `resolved` ticked."""
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True)
    run.plant_planned(typed=True)
    _tick(run, "R3", *resolved)
    run.write(UI_INDEX, _UI_PLAN)
    run.commit(LEDGER, UI_INDEX)
    return run


def _tick(run: RoundPlanningRun, *entries: str) -> None:
    ledger = run.read(LEDGER)
    for entry in entries:
        assert ledger.count(f"- [ ] {entry}. ") == 1, entry
        ledger = ledger.replace(f"- [ ] {entry}. ", f"- [x] {entry}. ")
    run.write(LEDGER, ledger)


@pytest.mark.parametrize(
    ("resolved", "next_entry"),
    [((), "RU"), (("RU",), "R4"), (("RU", "R4"), "RG"), (("RU", "R4", "RG"), "R5s")],
    ids=["ru-open", "r4-open", "rg-open", "r5s-open"],
)
def test_a_fixed_round_goes_to_its_first_open_entry_and_touches_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, resolved: tuple[str, ...], next_entry: str
) -> None:
    run = _fixed_round(tmp_path, monkeypatch, resolved)
    leftovers = {
        _SOURCE: "a = 2\n",
        "src/new.py": "new = 1\n",
        _TEST_FIX_PLAN: "# Test fix plan\n\n## Phase 2 Read",
        UI_INDEX: f"{_UI_PLAN}2. [ ] **Test 2** — The label\n",
    }
    for path, text in leftovers.items():
        run.write(path, text)
    head, ledger = _head(run), run.read(LEDGER)

    action = _type(run)

    assert (action.kind, action.next_entry) == ("done", next_entry)
    assert run.questions() == []
    assert run.started == []
    assert _head(run) == head
    assert {path: run.read(path) for path in leftovers} == leftovers
    assert _uncommitted(run) == [
        " M src/a.py",
        f" M {UI_INDEX}",
        "?? src/new.py",
        f"?? {_TEST_FIX_PLAN}",
    ]
    assert run.read(LEDGER) == ledger
    assert ledger.splitlines()[0] == _HEADER.format(number=1)
    assert marked(ledger, "x") == (*_FIXED, *resolved)
    assert not run.exists("state/test_run_logs")


@pytest.mark.parametrize(
    ("entry", "resolved", "artifact", "text", "status"),
    [
        ("RU", (), UI_INDEX, f"{_UI_PLAN}2. [ ] **Test 2** — The label\n", " M"),
        ("R4", ("RU",), UI_INDEX, "# UI tests\n\n1. [x] **Test 1** — The button\n", " M"),
        ("R5s", ("RU", "R4", "RG"), STATISTICS, "# Statistics\n", "??"),
        ("R5o", ("RU", "R4", "RG", "R5s"), OBSERVATIONS, "# User-review fix round 1\n", "??"),
    ],
    ids=["RU", "R4", "R5s", "R5o"],
)
def test_a_tick_no_commit_holds_is_taken_back_and_its_step_comes_next(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    entry: str,
    resolved: tuple[str, ...],
    artifact: str,
    text: str,
    status: str,
) -> None:
    run = _fixed_round(tmp_path, monkeypatch, resolved)
    head, committed = _head(run), run.read(LEDGER)
    assert marked(committed, "x") == (*_FIXED, *resolved)
    run.write(artifact, text)
    _tick(run, entry)

    action = _type(run)

    assert (action.kind, action.next_entry) == ("done", entry)
    assert run.questions() == []
    assert run.started == []
    # No commit was made, so none holds the tick.
    assert _head(run) == head
    assert run.read(LEDGER) == committed
    assert run.read(artifact) == text
    assert _uncommitted(run) == [f"{status} {artifact}"]


# --- what the session finds at the hand-off -------------------------------------------------------


@pytest.mark.parametrize("findings", [True, False], ids=["a-finding", "no-findings"])
@pytest.mark.parametrize("resumed", [False, True], ids=["fresh", "resumed"])
def test_the_hand_off_leaves_what_the_session_needs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, resumed: bool, findings: bool
) -> None:
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    question, answer = f"{PAIRS}/question_1.md", f"{PAIRS}/answer_1.md"
    pair = {
        question: "# Asked\n\nRaised by: user_review_run_gates write (script-driven planning)\n",
        answer: "The shared cache.\n",
    }
    for path, text in pair.items():
        run.write(path, text)
    before = _head(run)
    plan = writes_round_plan(fixes=[_BUTTON]) if findings else writes_round_plan(findings=0)
    script = {
        **_plans(plan),
        IMPLEMENTER: [implements({_SOURCE: "a = 2\n"})],
        LAYER_REVIEWER: [reviews_fix(1)],
    }
    if resumed:
        # The review file's screen, the answer's, then the writer, who never returns.
        cut = _type(run, script, cut=SessionCut(3, wrote=False))
        assert [each.agent for each in cut.agents] == [ROUND_WRITER]

    action = _type(run, script)

    assert (action.kind, action.next_entry) == ("done", "RG")
    assert _agents(run) == [
        *[SCREEN_REVIEWER] * 2,
        *[ROUND_WRITER] * (2 if resumed else 1),
        ARCHITECTURE_REVIEWER,
        *([IMPLEMENTER, LAYER_REVIEWER] if findings else []),
    ]
    assert _since(run, before) == [
        _LEDGER_SUBJECT,
        *[_SCREENED_SUBJECT] * 3,
        *_planning(1),
        *([_FIX_SUBJECT] if findings else []),
        _FIXED_SUBJECT,
    ]
    assert git(run.copy, "show", f"HEAD:{_SOURCE}") == ("a = 2\n" if findings else "a = 1\n")
    listed = "1. [x] **Finding 1** — Centre the button. _(layer: app)_\n"
    _assert_ready_for_the_session(
        run,
        1,
        files={INDEX, FINDING} if findings else {INDEX},
        listed=listed if findings else "No findings.\n",
    )
    assert {path: run.read(path) for path in pair} == pair
    assert not run.exists(f"{PAIRS}/answered")
