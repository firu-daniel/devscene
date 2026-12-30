"""The rule this file exists to enforce: `decide_fix_plan_entry` decides by its seven numbered
rules, first match first, reading no other user-review round's files, and counts the failed rounds
from the files and the committed answers record, whatever walk was lost; `interrupted_paths` is
every path a drive writes, except for a saved step at which everything was committed.
`resumed_fix_plan_entry` continues a saved dispatch or set, a writer with the pairs its prompt
carried alone, and refuses any other saved step.

Every record is planted under `tmp_path` in a git repository of its own; the graph is the real
`cli/templates/scripts/flows/user_review_fix_planning.graph.json`, read only, bound to the round,
and every saved walk is produced by driving the real `Walker`. Parity is off, so a round's set is
`architecture_review` alone, unless a case turns it on. Every expected value is a literal written
from the task plan, never taken from the code under test.

Deliberately not covered:
- The wording of `lost_walk`, which is the store's: only that a reason is carried.
"""

import json
import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import (
    Call,
    Dispatch,
    DispatchSet,
    End,
    GateRecord,
    Interrupt,
    RoundResume,
    Step,
    Stop,
    Walker,
    load_graph_file,
)

from devscene_flow_host.host.fix_plan_entry import (
    decide_fix_plan_entry,
    interrupted_paths,
    resumed_fix_plan_entry,
)
from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.planning_entry import (
    ContinueWalk,
    PlanningDone,
    PlanningEntry,
    StartWalk,
    StillParked,
)
from devscene_flow_host.host.store import walk_state_path
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.errors import RecordError
from round_fixtures import FAIL_BODY, commit, init_repo, plant_review

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "user_review_fix_planning.graph.json"
)
_FLOW: Final = "user_review_fix_planning"
_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_INDEX_2: Final = "state/user_reviews/feat_x_fix_plan_2.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_ARCH: Final = "state/architecture_user_review_reviews/feat_x/user_review_1"
_EVERY_PATH: Final = (
    "state/user_reviews/feat_x_fix_plan.md",
    "state/user_reviews/feat_x_fix_plan/",
    "state/business_parity_user_review_reviews/feat_x/user_review_1/",
    "state/architecture_user_review_reviews/feat_x/user_review_1/",
    "state/plan_revisions/feat_x/",
    "state/lessons.md",
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(root: Path, rel: str, body: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


def _open(root: Path, number: int = 1) -> Walker:
    return open_walker(root, "feat_x", bind_review_round(load_graph_file(_GRAPH), number))


def _plant(root: Path, *, r1: str = " ", r2: str = " ", plan: bool = True) -> Walker:
    """`plan` commits round 1's plan index."""
    init_repo(root)
    config = {"defaultBranch": "main", "stateDir": "state", "phases": {"parity": False}}
    planted = [
        _write(root, "devscene.config.json", json.dumps(config)),
        _write(
            root,
            "state/flow_progress/feat_x_progress.md",
            "# Flow progress\n\n"
            f"- [{r1}] R1. Fix plan converged\n"
            f"- [{r2}] R2. Fix plan committed\n"
            "- [ ] R3. Next\n",
        ),
    ]
    if plan:
        planted.append(_write(root, _INDEX, "plan\n"))
    commit(root, planted, "start")
    return _open(root)


def _question(root: Path, n: int, node: str, index: str = _INDEX) -> str:
    raised_by = f"{_FLOW} {node} (script-driven planning)"
    _write(
        root,
        f"{_CLARIFICATIONS}/question_{n}.md",
        f"# Question\n\nRaised by: {raised_by}\n\nFix plan: {index}\n\n## Q1 - Which?\n",
    )
    return raised_by


def _pair(root: Path, n: int, node: str, index: str = _INDEX) -> AnsweredPair:
    raised_by = _question(root, n, node, index)
    _write(root, f"{_CLARIFICATIONS}/answer_{n}.md", "an answer\n")
    return AnsweredPair(
        index=n,
        question=f"{_CLARIFICATIONS}/question_{n}.md",
        answer=f"{_CLARIFICATIONS}/answer_{n}.md",
        raised_by=raised_by,
    )


def _fail_rounds(root: Path, last: int, notes: tuple[int, ...]) -> None:
    """Round 1's review rounds 0 to `last` failed, and its notes `notes`, all committed."""
    planted = [plant_review(root / _ARCH, n, FAIL_BODY) for n in range(last + 1)]
    planted += [_note(root, n) for n in notes]
    commit(root, planted, "rounds")


def _note(root: Path, n: int) -> Path:
    return _write(root, f"state/plan_revisions/feat_x/fix_plan_1_revision_{n}.md", "note\n")


def _apply(root: Path, line: str) -> None:
    record = _write(
        root, "state/plan_revisions/feat_x/fix_plan_1_answers.md", f"# Answers\n\n{line}\n"
    )
    commit(root, [record], "answers")


def _lose_walk(root: Path) -> None:
    path = walk_state_path(root, "state", "feat_x", _FLOW)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{", encoding="utf-8")


def _decide(walker: Walker, root: Path) -> PlanningEntry:
    return decide_fix_plan_entry(walker, root, "state", "feat_x")


def _walk(walker: Walker, entry: str, *outcomes: str) -> Step:
    step = walker.start(entry)
    for outcome in outcomes:
        step = walker.next(outcome)
    return step


def _closing(n: int, counter: int) -> RoundResume:
    """Round `n` closing `FAIL` at once from its one review file."""
    return RoundResume(
        "fix_plan_round",
        n,
        (GateRecord("architecture_review", "FAIL", f"{_ARCH}/review_{n}.md"),),
        counters={"iteration": counter},
    )


def _revision(walker: Walker) -> Step:
    """Round 0 closes `FAIL`, so the writer is dispatched with `revision`."""
    walker.start("fix_plan_round")
    walker.next("FAIL", "architecture_review", f"{_ARCH}/review_0.md")
    walker.next("committed")
    step = walker.next("pushed")
    assert isinstance(step, Dispatch), step
    assert step.prompt_variant == "revision"
    return step


# --- Rule 1: both entries resolved ---------------------------------------------------------------


def test_both_entries_resolved_with_no_walk_is_done(tmp_path: Path) -> None:
    assert _decide(_plant(tmp_path, r1="x", r2="x"), tmp_path) == PlanningDone()


def test_both_entries_resolved_with_a_saved_dispatch_is_done(tmp_path: Path) -> None:
    walker = _plant(tmp_path, r1="x", r2="-")
    assert isinstance(_walk(walker, "fix_plan_writer"), Dispatch)
    assert _decide(walker, tmp_path) == PlanningDone()


def test_both_entries_resolved_with_a_saved_call_continues(tmp_path: Path) -> None:
    walker = _plant(tmp_path, r1="x", r2="x")
    assert isinstance(_walk(walker, "commit_fix_plan", "committed"), Call)
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


def test_both_entries_resolved_with_an_answered_function_park_continues(tmp_path: Path) -> None:
    walker = _plant(tmp_path, r1="x", r2="x")
    assert isinstance(_walk(walker, "commit_fix_plan", "committed", "push_held"), Interrupt)
    _pair(tmp_path, 1, "push_fix_plan")
    assert _decide(walker, tmp_path) == ContinueWalk("answered", ())


def test_both_entries_resolved_with_an_open_function_park_is_still_parked(tmp_path: Path) -> None:
    walker = _plant(tmp_path, r1="x", r2="x")
    assert isinstance(_walk(walker, "commit_fix_plan", "committed", "push_held"), Interrupt)
    # An earlier failure's answer never answers the park that is open.
    _pair(tmp_path, 1, "push_fix_plan")
    _question(tmp_path, 2, "push_fix_plan")
    assert _decide(walker, tmp_path) == StillParked("push_fix_plan")


# --- Rule 2: an open park ------------------------------------------------------------------------


@pytest.mark.parametrize("node", ["fix_plan_writer", "commit_draft", "fix_plan_round"])
def test_an_open_park_is_still_parked_at_its_node(tmp_path: Path, node: str) -> None:
    walker = _plant(tmp_path)
    _question(tmp_path, 1, node)
    assert _decide(walker, tmp_path) == StillParked(node)


# --- Rule 3: a saved call ------------------------------------------------------------------------


def test_a_saved_call_continues_before_the_writers_pairs(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    assert isinstance(_walk(walker, "fix_plan_writer", "returned"), Call)
    _pair(tmp_path, 1, "fix_plan_writer")
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


@pytest.mark.parametrize("answer_on_disk", [True, False])
def test_a_function_park_continues_with_or_without_its_answer(
    tmp_path: Path, answer_on_disk: bool
) -> None:
    walker = _plant(tmp_path)
    assert isinstance(_walk(walker, "fix_plan_writer", "returned", "error"), Interrupt)
    if answer_on_disk:
        _pair(tmp_path, 1, "commit_lessons")
    assert _decide(walker, tmp_path) == ContinueWalk("answered", ())


@pytest.mark.parametrize(
    "outcomes",
    [
        ("questions",),
        ("questions", "error"),
        ("questions", "committed"),
        ("questions", "committed", "push_held"),
    ],
)
def test_a_question_node_reads_on(tmp_path: Path, outcomes: tuple[str, ...]) -> None:
    walker = _plant(tmp_path, plan=False)
    assert isinstance(_walk(walker, "fix_plan_writer", *outcomes), (Call, Interrupt))
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_writer", None, ())


# --- Rule 4: the plan converged, its commit is owed ----------------------------------------------


def test_a_converged_plan_with_no_walk_starts_at_its_commit(tmp_path: Path) -> None:
    walker = _plant(tmp_path, r1="x")
    _fail_rounds(tmp_path, 0, ())
    _pair(tmp_path, 1, "fix_plan_writer")
    assert _decide(walker, tmp_path) == StartWalk("commit_fix_plan", None, ())


def test_a_converged_plan_with_an_unreadable_walk_carries_the_reason(tmp_path: Path) -> None:
    walker = _plant(tmp_path, r1="x")
    _lose_walk(tmp_path)
    decision = _decide(walker, tmp_path)
    assert isinstance(decision, StartWalk), decision
    assert (decision.entry, decision.resume, decision.pairs) == ("commit_fix_plan", None, ())
    assert decision.lost_walk


def test_a_converged_plan_with_a_saved_call_continues_it(tmp_path: Path) -> None:
    walker = _plant(tmp_path, r1="x")
    assert isinstance(_walk(walker, "commit_fix_plan"), Call)
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


# --- Rule 5: the writer's pairs ------------------------------------------------------------------


@pytest.mark.parametrize("node", ["fix_plan_writer", "fix_plan_round", "architecture_review"])
def test_an_answered_pair_starts_the_writer_at_the_next_round(tmp_path: Path, node: str) -> None:
    walker = _plant(tmp_path)
    _fail_rounds(tmp_path, 2, (1, 2))
    _walk(walker, "fix_plan_writer")
    pair = _pair(tmp_path, 1, node)
    assert _decide(walker, tmp_path) == StartWalk(
        "fix_plan_writer", RoundResume("fix_plan_round", 3), (pair,)
    )


def test_a_function_nodes_pair_and_an_applied_pair_never_reach_the_writer(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _pair(tmp_path, 1, "fix_plan_writer")
    _pair(tmp_path, 2, "push_draft")
    _apply(tmp_path, "- round 0: question_1.md")
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_round", None, ())


def test_an_uncommitted_answers_record_applies_nothing(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    pair = _pair(tmp_path, 1, "fix_plan_writer")
    _write(
        tmp_path,
        "state/plan_revisions/feat_x/fix_plan_1_answers.md",
        "# Answers\n\n- round 0: question_1.md\n",
    )
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_writer", None, (pair,))


def test_a_malformed_answers_record_names_its_path(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _apply(tmp_path, "- round one")
    with pytest.raises(RecordError) as raised:
        _decide(walker, tmp_path)
    assert str(raised.value) == (
        "state/plan_revisions/feat_x/fix_plan_1_answers.md: the line is not "
        "'- round <k>: question_<n>.md, …': '- round one'"
    )


# --- Rule 6: a saved dispatch --------------------------------------------------------------------


def test_a_saved_first_writer_continues_with_no_plan(tmp_path: Path) -> None:
    walker = _plant(tmp_path, plan=False)
    _walk(walker, "fix_plan_writer")
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


def test_a_saved_answered_writer_without_its_pairs_starts_at_the_round(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _fail_rounds(tmp_path, 4, (1, 2, 3, 4))
    walker.start("fix_plan_writer", resume=RoundResume("fix_plan_round", 5))
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_round", _closing(4, 4), ())


def test_a_saved_review_set_continues_over_a_committed_plan(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    assert isinstance(_walk(walker, "fix_plan_round"), DispatchSet)
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


def test_a_saved_review_set_over_an_uncommitted_plan_starts_at_the_writer(tmp_path: Path) -> None:
    walker = _plant(tmp_path, plan=False)
    _write(tmp_path, _INDEX, "half a plan\n")
    _walk(walker, "fix_plan_round")
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_writer", None, ())


def test_a_saved_revision_continues_when_its_findings_exist(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _fail_rounds(tmp_path, 0, ())
    _revision(walker)
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


def test_a_saved_revision_without_its_findings_starts_at_the_round(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _revision(walker)
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_round", None, ())


# --- Rule 7: a start from the files --------------------------------------------------------------


@pytest.mark.parametrize(
    ("notes", "resume"),
    [
        ((1, 2, 3), _closing(3, 3)),
        ((1, 2, 3, 4), RoundResume("fix_plan_round", 4, counters={"iteration": 4})),
    ],
)
def test_a_lost_walk_counts_every_failed_round(
    tmp_path: Path, notes: tuple[int, ...], resume: RoundResume
) -> None:
    walker = _plant(tmp_path)
    _fail_rounds(tmp_path, 3, notes)
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_round", resume, ())


def test_an_unreadable_walk_counts_the_rounds_and_carries_the_reason(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _fail_rounds(tmp_path, 1, (1,))
    _lose_walk(tmp_path)
    decision = _decide(walker, tmp_path)
    assert isinstance(decision, StartWalk), decision
    assert (decision.entry, decision.resume) == ("fix_plan_round", _closing(1, 1))
    assert decision.lost_walk


def test_a_killed_revisions_uncommitted_note_opens_no_round(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _fail_rounds(tmp_path, 1, (1,))
    _note(tmp_path, 2)
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_round", _closing(1, 1), ())


def test_an_applied_answer_starts_the_count_at_its_round(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _fail_rounds(tmp_path, 3, (1, 2, 3))
    _apply(tmp_path, "- round 3: question_1.md")
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_round", _closing(3, 0), ())


def test_five_failed_rounds_lead_to_the_cap(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _fail_rounds(tmp_path, 4, (1, 2, 3, 4))
    decision = _decide(walker, tmp_path)
    assert decision == StartWalk("fix_plan_round", _closing(4, 4), ())
    assert isinstance(decision, StartWalk)
    step = walker.start(decision.entry, resume=decision.resume)
    assert isinstance(step, Stop), step
    assert step.reason == "cap"


def test_round_2_reads_nothing_of_round_1(tmp_path: Path) -> None:
    _plant(tmp_path)
    _fail_rounds(tmp_path, 4, (1, 2, 3, 4))
    _apply(tmp_path, "- round 3: question_2.md")
    _pair(tmp_path, 1, "fix_plan_writer")
    _question(tmp_path, 3, "fix_plan_round")
    commit(tmp_path, [_write(tmp_path, _INDEX_2, "plan\n")], "round 2's plan")
    pair = _pair(tmp_path, 2, "fix_plan_writer", _INDEX_2)
    walker = _open(tmp_path, 2)
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_writer", None, (pair,))
    (tmp_path / pair.answer).unlink()
    (tmp_path / pair.question).unlink()
    assert _decide(walker, tmp_path) == StartWalk("fix_plan_round", None, ())


# --- The entry of a call that brings returns -----------------------------------------------------


def _resumed(walker: Walker, root: Path, *appended: int) -> ContinueWalk:
    return resumed_fix_plan_entry(walker, root, "state", "feat_x", appended=appended)


def test_a_handed_out_writer_goes_on_with_the_pairs_its_prompt_carried(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    first = _pair(tmp_path, 1, "fix_plan_writer")
    second = _pair(tmp_path, 2, "architecture_review")
    _pair(tmp_path, 3, "fix_plan_writer", _INDEX_2)
    _walk(walker, "fix_plan_writer")
    # Answered after the hand-out.
    _pair(tmp_path, 4, "fix_plan_writer")
    assert _resumed(walker, tmp_path, 1, 2) == ContinueWalk(None, (first, second))


def test_a_handed_out_writer_without_pairs_gets_no_later_answer(tmp_path: Path) -> None:
    walker = _plant(tmp_path, plan=False)
    _walk(walker, "fix_plan_writer")
    _pair(tmp_path, 1, "fix_plan_writer")
    assert _resumed(walker, tmp_path) == ContinueWalk(None, ())


def test_a_handed_out_revision_goes_on_whatever_is_on_disk(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _revision(walker)
    _pair(tmp_path, 1, "fix_plan_writer")
    assert _resumed(walker, tmp_path) == ContinueWalk(None, ())


def test_handed_out_gates_go_on_without_pairs(tmp_path: Path) -> None:
    _plant(tmp_path)
    config = {"defaultBranch": "main", "stateDir": "state", "phases": {"parity": True}}
    _write(tmp_path, "devscene.config.json", json.dumps(config))
    walker = _open(tmp_path)
    _pair(tmp_path, 1, "fix_plan_writer")
    both = _walk(walker, "fix_plan_round")
    assert isinstance(both, DispatchSet) and len(both.dispatches) == 2
    assert _resumed(walker, tmp_path, 1) == ContinueWalk(None, ())

    walker.next("PASS", "architecture_review", f"{_ARCH}/review_0.md")
    left = walker.current()
    assert isinstance(left, (Dispatch, DispatchSet)), left
    members = left.dispatches if isinstance(left, DispatchSet) else (left,)
    assert [member.node for member in members] == ["business_parity_review"]
    assert _resumed(walker, tmp_path, 1) == ContinueWalk(None, ())


@pytest.mark.parametrize("outcomes", [None, ("returned",), ("returned", "error"), ("blocker",)])
def test_a_walk_that_waits_for_no_agent_cannot_be_resumed(
    tmp_path: Path, outcomes: tuple[str, ...] | None
) -> None:
    walker = _plant(tmp_path)
    if outcomes is not None:
        _walk(walker, "fix_plan_writer", *outcomes)
    with pytest.raises(ValueError) as raised:
        _resumed(walker, tmp_path)
    assert str(raised.value) == "the saved walk of 'user_review_fix_planning' waits for no agent"


# --- The paths an interrupted drive leaves -------------------------------------------------------


def _paths(walker: Walker) -> tuple[str, ...]:
    return interrupted_paths(walker, "state", "feat_x")


@pytest.mark.parametrize("entry", ["fix_plan_writer", "fix_plan_round"])
def test_a_drive_stopped_at_an_agent_may_have_left_every_path(tmp_path: Path, entry: str) -> None:
    walker = _plant(tmp_path)
    _walk(walker, entry)
    assert _paths(walker) == _EVERY_PATH


def test_a_refused_commit_may_have_left_every_path(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    step = _walk(walker, "fix_plan_writer", "returned", "error")
    assert isinstance(step, Interrupt) and step.binding == "<ask>"
    assert _paths(walker) == _EVERY_PATH


@pytest.mark.parametrize("reason", ["error", "blocker"])
def test_a_failed_writer_may_have_left_every_path(tmp_path: Path, reason: str) -> None:
    walker = _plant(tmp_path)
    step = _walk(walker, "fix_plan_writer", reason)
    assert isinstance(step, Stop) and step.reason == reason
    assert _paths(walker) == _EVERY_PATH


def test_a_missing_walk_may_have_left_every_path(tmp_path: Path) -> None:
    assert _paths(_plant(tmp_path)) == _EVERY_PATH


def test_an_unreadable_walk_may_have_left_every_path(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _lose_walk(tmp_path)
    assert _paths(walker) == _EVERY_PATH


def test_a_finished_walk_left_nothing(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    assert isinstance(_walk(walker, "commit_fix_plan", "committed", "pushed"), End)
    assert _paths(walker) == ()


def test_a_walk_waiting_on_the_writers_questions_left_nothing(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    step = _walk(walker, "fix_plan_writer", "questions", "committed", "pushed")
    assert isinstance(step, Interrupt) and step.binding == "<questions_ask>"
    assert _paths(walker) == ()


def test_a_walk_at_the_limit_left_nothing(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    step = walker.start("fix_plan_round", resume=_closing(4, 4))
    assert isinstance(step, Stop) and step.reason == "cap"
    assert _paths(walker) == ()


def test_a_walk_whose_branch_is_gone_left_nothing(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    step = _walk(walker, "fix_plan_writer", "returned", "committed", "committed", "branch_gone")
    assert isinstance(step, Stop) and step.reason == "branch_gone"
    assert _paths(walker) == ()
