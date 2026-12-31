"""The rule this file exists to enforce: `decide_planning_entry` decides where a planning walk
enters as `planning-driver-lib.sh` → `pd_entry` does — planning done when `P1`–`P3` are resolved,
except a park at a function node resuming at itself, continued with `answered` and no pairs
when answered, with or without `discard_walk`, and still parked when not; a saved function call
continued with no pairs, the walk state left untouched; a usable saved dispatch continued,
carrying the writer pairs only to a writer; a usable parked `<ask>` continued with `answered`
only when there are writer pairs, so the writer keeps its saved variant; a parked function call
continued with `answered` and no pairs only when a pair raised by that node is answered, and a
function-node pair never counted as a writer pair; with `discard_walk` no saved step continued;
`answered_function_park` holding only for an answered park at a function node; otherwise a start
at the first of its six entries that holds — with the pairs `pd_pairs` keeps, the usability
`pd_walk_usable` and `pd_block_usable` test, and the ledger loops derived from the graph. A
`graph-hash` pair, a `held-push` pair and a setup pair never reach a writer; an unreadable saved
walk is a start carrying `lost_walk`; a start with writer pairs takes no counters, one without
rebuilds the loop budget; and `planning_resolved` agrees with `PlanningDone` on every ledger
`_decide` decides. `resumed_entry` continues a saved dispatch or set whatever is on disk, a writer
with its pairs, and refuses a walk that waits for no agent.

Every configuration, ledger, index and clarification pair is planted under `tmp_path`; the graph
is the real `cli/templates/scripts/flows/task_plan_writing.graph.json`, read only, and every saved
walk is produced by driving the real `Walker`. Every expected value is a literal written from the
task plan's contract and `pd_entry`, never taken from the code under test.
"""

import json
import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import (
    Call,
    Dispatch,
    FlowGraph,
    Interrupt,
    MilestonePassage,
    RoundResume,
    Stop,
    Walker,
    load_graph_file,
)

from devscene_flow_host.host.planning_entry import (
    CONVERGENCE_COMMITS_ENTRY,
    CONVERGENCE_ENTRY,
    PLAN_ROUND_ENTRY,
    PLAN_WRITER_ENTRY,
    STORY_INDEX_PATH,
    UI_REVIEW_ENTRY,
    UI_WRITER_ENTRY,
    ContinueWalk,
    PlanningDone,
    StartWalk,
    StillParked,
    _ledger_loop,
    answered_function_park,
    decide_planning_entry,
    planning_resolved,
    resumed_entry,
)
from devscene_flow_host.host.planning_functions import UI_TEST_INDEX_PATH
from devscene_flow_host.host.store import walk_state_path
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import AnsweredPair
from round_fixtures import FAIL_BODY, commit, init_repo, plant_review

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_plan_writing.graph.json"
)
_BRANCH: Final = "feat_x"
_STATE_DIR: Final = "state"
_STORY_INDEX: Final = "state/story_plans/feat_x_story_plan.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_UI_TEST_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_PLAN_REVIEW_0: Final = "state/task_plan_reviews/feat_x/review_0.md"
_ARCH_REVIEW_0: Final = "state/architecture_reviews/feat_x/review_0.md"
_HELD_PUSH: Final = "held-push (script-driven planning)"
_LEDGER_TEMPLATE: Final = (
    "# Flow progress\n"
    "\n"
    "## Run mode\n"
    "- skipped: none\n"
    "\n"
    "## Planning\n"
    "- [{p1}] P1. Task plan converged\n"
    "- [{p2}] P2. UI-test plan converged\n"
    "- [{p3}] P3. Planning committed\n"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _graph() -> FlowGraph:
    return load_graph_file(_GRAPH)


def _plant(
    root: Path,
    *,
    p1: str = " ",
    p2: str = " ",
    p3: str = " ",
    story: bool = False,
    ui_index: bool = False,
) -> Walker:
    """Parity off and QA on, so a plan round's set is `architecture_review` and `plan_review`
    and `ui_writer` is dispatched rather than skipped."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "devscene.config.json").write_text(
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": _STATE_DIR,
                "phases": {"parity": False, "qa": True},
            }
        ),
        encoding="utf-8",
    )
    _write(root / _LEDGER, _LEDGER_TEMPLATE.format(p1=p1, p2=p2, p3=p3))
    for wanted, relative in ((story, _STORY_INDEX), (ui_index, _UI_TEST_INDEX)):
        if wanted:
            _write(root / relative, "index\n")
    return open_walker(root, _BRANCH, _graph())


def _write(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _pair(root: Path, n: int, raised_by: str) -> AnsweredPair:
    _write(root / _CLARIFICATIONS / f"question_{n}.md", f"Raised by: {raised_by}\n## Question\nq\n")
    _write(root / _CLARIFICATIONS / f"answer_{n}.md", "a\n")
    return AnsweredPair(
        index=n,
        question=f"{_CLARIFICATIONS}/question_{n}.md",
        answer=f"{_CLARIFICATIONS}/answer_{n}.md",
        raised_by=raised_by,
    )


def _decide(walker: Walker, root: Path) -> object:
    """Every ledger decided here also holds `planning_resolved` to the decision."""
    decision = decide_planning_entry(walker, root, _STATE_DIR, _BRANCH)
    assert planning_resolved(walker, root, _STATE_DIR, _BRANCH) == isinstance(
        decision, PlanningDone
    )
    return decision


def _plant_failed_rounds(root: Path, last: int, notes: tuple[int, ...]) -> None:
    """Rounds 0 to `last` with both dispatched gates FAIL, committed with the story index, and
    the revision notes numbered `notes`."""
    init_repo(root)
    planted = [root / _STORY_INDEX]
    for n in range(last + 1):
        for folder in ("state/architecture_reviews/feat_x", "state/task_plan_reviews/feat_x"):
            planted.append(plant_review(root / folder, n, FAIL_BODY))
    commit(root, planted, "rounds")
    for n in notes:
        _write(root / f"state/plan_revisions/feat_x/task_plan_revision_{n}.md", "note\n")


def _revision_of_plan_writer(walker: Walker, findings: str) -> Dispatch:
    """Round 0 closes FAIL on `findings`, so `plan_writer` is dispatched with `revision`."""
    walker.start(PLAN_WRITER_ENTRY)
    walker.next("returned")
    walker.next("PASS", "architecture_review", _ARCH_REVIEW_0)
    call = walker.next("FAIL", "plan_review", findings)
    assert isinstance(call, Call), call
    assert call.node == "commit_round_fail"
    push = walker.next("committed", "commit_round_fail")
    assert isinstance(push, Call), push
    assert push.node == "push_round_fail"
    step = walker.next("pushed", "push_round_fail")
    assert isinstance(step, Dispatch), step
    assert (step.node, step.prompt_variant) == ("plan_writer", "revision")
    return step


# --- The decision order ------------------------------------------------------------------------


def test_p1_p2_and_p3_resolved_is_planning_done(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="-", p3="x")
    walker.start(PLAN_WRITER_ENTRY)
    _pair(tmp_path, 1, "task-plan-writer")
    assert _decide(walker, tmp_path) == PlanningDone()


def test_a_usable_pending_writer_dispatch_is_continued_with_the_pairs(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    walker.start(PLAN_WRITER_ENTRY)
    pair = _pair(tmp_path, 1, "task-plan-writer")
    assert _decide(walker, tmp_path) == ContinueWalk(None, (pair,))


def test_a_usable_pending_gate_set_is_continued_without_the_pairs(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    walker.start(PLAN_ROUND_ENTRY)
    _pair(tmp_path, 1, "task-plan-writer")
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


def test_an_answered_park_after_a_revision_resumes_the_writer_with_revision(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, story=True)
    _revision_of_plan_writer(walker, _PLAN_REVIEW_0)
    parked = walker.next("questions")
    assert isinstance(parked, Interrupt), parked
    pair = _pair(tmp_path, 1, "task-plan-writer")

    assert _decide(walker, tmp_path) == ContinueWalk("answered", (pair,))
    resumed = walker.next("answered")
    assert isinstance(resumed, Dispatch), resumed
    assert (resumed.node, resumed.prompt_variant) == ("plan_writer", "revision")


def test_a_saved_call_is_continued_and_the_walk_state_is_left_untouched(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    walker.start(PLAN_ROUND_ENTRY)
    walker.next("PASS", "architecture_review", _ARCH_REVIEW_0)
    call = walker.next("FAIL", "plan_review", _PLAN_REVIEW_0)
    assert isinstance(call, Call), call
    assert call.node == "commit_round_fail"
    _pair(tmp_path, 1, "task-plan-writer")
    state = walk_state_path(tmp_path, _STATE_DIR, _BRANCH, "task_plan_writing")
    before = state.read_bytes()
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())
    assert state.read_bytes() == before


def test_a_saved_call_with_p1_p2_and_p3_resolved_is_planning_done(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="-", p3="x", story=True)
    walker.start(PLAN_ROUND_ENTRY)
    walker.next("PASS", "architecture_review", _ARCH_REVIEW_0)
    assert isinstance(walker.next("FAIL", "plan_review", _PLAN_REVIEW_0), Call)
    assert _decide(walker, tmp_path) == PlanningDone()


def _push_held_after_p3(root: Path) -> Walker:
    """`commit_task_plan` landed the `P3` tick, then `push_task_plan` parked on `push_held`."""
    walker = _plant(root, p1="x", p2="x", p3="x")
    walker.start("commit_task_plan")
    push = walker.next("committed", "commit_task_plan")
    assert isinstance(push, Call), push
    assert push.node == "push_task_plan"
    parked = walker.next("push_held", "push_task_plan")
    assert isinstance(parked, Interrupt), parked
    assert parked.resume == "push_task_plan"
    return walker


def test_an_answered_push_park_after_p3_resumes_at_the_push_node(tmp_path: Path) -> None:
    walker = _push_held_after_p3(tmp_path)
    _pair(tmp_path, 1, "push_task_plan (script-driven planning)")

    assert _decide(walker, tmp_path) == ContinueWalk("answered", ())
    resumed = walker.next("answered")
    assert isinstance(resumed, Call), resumed
    assert resumed.node == "push_task_plan"


def test_an_unanswered_push_park_after_p3_stays_parked(tmp_path: Path) -> None:
    walker = _push_held_after_p3(tmp_path)
    assert _decide(walker, tmp_path) == StillParked("push_task_plan")


def _landed_wrong_after_p3(root: Path) -> Walker:
    """`commit_task_plan` landed the `P3` tick, then parked on `landed_wrong`."""
    walker = _plant(root, p1="x", p2="x", p3="x")
    walker.start("commit_task_plan")
    parked = walker.next("landed_wrong", "commit_task_plan")
    assert isinstance(parked, Interrupt), parked
    return walker


def test_a_landed_wrong_park_carrying_p3_resumes_at_commit_task_plan(tmp_path: Path) -> None:
    walker = _landed_wrong_after_p3(tmp_path)
    _pair(tmp_path, 1, "commit_task_plan (script-driven planning)")

    assert _decide(walker, tmp_path) == ContinueWalk("answered", ())
    resumed = walker.next("answered")
    assert isinstance(resumed, Call), resumed
    assert resumed.node == "commit_task_plan"


def test_an_unanswered_landed_wrong_park_after_p3_stays_parked(tmp_path: Path) -> None:
    walker = _landed_wrong_after_p3(tmp_path)
    assert _decide(walker, tmp_path) == StillParked("commit_task_plan")


def test_discard_walk_keeps_a_push_park_after_p3(tmp_path: Path) -> None:
    walker = _push_held_after_p3(tmp_path)
    _pair(tmp_path, 1, "push_task_plan (script-driven planning)")
    assert decide_planning_entry(
        walker, tmp_path, _STATE_DIR, _BRANCH, discard_walk=True
    ) == ContinueWalk("answered", ())


def test_discard_walk_leaves_an_unanswered_push_park_after_p3_parked(tmp_path: Path) -> None:
    walker = _push_held_after_p3(tmp_path)
    assert decide_planning_entry(
        walker, tmp_path, _STATE_DIR, _BRANCH, discard_walk=True
    ) == StillParked("push_task_plan")


def test_a_parked_walk_with_no_pairs_falls_through_to_a_start(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    walker.start(PLAN_WRITER_ENTRY)
    assert isinstance(walker.next("questions"), Interrupt)
    assert _decide(walker, tmp_path) == StartWalk(PLAN_WRITER_ENTRY, None, ())


def test_a_stopped_walk_falls_through_to_a_start(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    walker.start(PLAN_WRITER_ENTRY)
    assert isinstance(walker.next("error"), Stop)
    pair = _pair(tmp_path, 1, "task-plan-writer")
    assert _decide(walker, tmp_path) == StartWalk(PLAN_WRITER_ENTRY, None, (pair,))


def test_a_function_node_pair_with_no_saved_walk_lets_the_ledger_decide(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="x")
    _pair(tmp_path, 1, "commit_task_plan (script-driven planning)")
    assert _decide(walker, tmp_path) == StartWalk("commit_task_plan", None, ())


def test_an_answered_interrupt_at_a_function_node_re_runs_that_call(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="x")
    call = walker.start(CONVERGENCE_COMMITS_ENTRY)
    assert isinstance(call, Call), call
    assert call.node == "commit_task_plan"
    parked = walker.next("error", "commit_task_plan")
    assert isinstance(parked, Interrupt), parked
    _pair(tmp_path, 1, "commit_task_plan (script-driven planning)")

    assert _decide(walker, tmp_path) == ContinueWalk("answered", ())
    resumed = walker.next("answered")
    assert isinstance(resumed, Call), resumed
    assert resumed.node == "commit_task_plan"


def test_an_unanswered_interrupt_at_a_function_node_lets_the_ledger_decide(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, story=True)
    walker.start(PLAN_ROUND_ENTRY)
    walker.next("PASS", "architecture_review", _ARCH_REVIEW_0)
    call = walker.next("PASS", "plan_review", _PLAN_REVIEW_0)
    assert isinstance(call, Call), call
    assert call.node == "commit_round_pass"
    assert isinstance(walker.next("error", "commit_round_pass"), Interrupt)
    _pair(tmp_path, 1, "commit_task_plan (script-driven planning)")
    assert _decide(walker, tmp_path) == StartWalk(PLAN_ROUND_ENTRY, None, ())


def test_an_answered_escalation_at_a_push_node_lets_the_ledger_decide(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", story=True)
    walker.start(PLAN_ROUND_ENTRY)
    walker.next("PASS", "architecture_review", _ARCH_REVIEW_0)
    commit_call = walker.next("PASS", "plan_review", _PLAN_REVIEW_0)
    assert isinstance(commit_call, Call), commit_call
    push = walker.next("committed", "commit_round_pass")
    assert isinstance(push, Call), push
    assert push.node == "push_round_pass"
    stopped = walker.next("branch_gone", "push_round_pass")
    assert isinstance(stopped, Stop), stopped
    _pair(tmp_path, 1, "push_round_pass (script-driven planning)")
    assert _decide(walker, tmp_path) == StartWalk(UI_WRITER_ENTRY, None, ())


def test_writer_pairs_start_at_plan_writer(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", story=True)
    pair = _pair(tmp_path, 1, "task-plan-reviewer")
    assert _decide(walker, tmp_path) == StartWalk(PLAN_WRITER_ENTRY, None, (pair,))


def test_a_ui_pair_starts_at_ui_writer(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    first = _pair(tmp_path, 1, "task-plan-writer")
    second = _pair(tmp_path, 2, "ui-tests-plan-reviewer (round 1)")
    assert _decide(walker, tmp_path) == StartWalk(UI_WRITER_ENTRY, None, (first, second))


def test_p1_done_and_p2_skipped_starts_at_commit_task_plan(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="-")
    assert _decide(walker, tmp_path) == StartWalk("commit_task_plan", None, ())
    assert CONVERGENCE_COMMITS_ENTRY == "commit_task_plan"


def test_p1_done_and_p2_done_starts_at_commit_task_plan(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="x")
    assert _decide(walker, tmp_path) == StartWalk("commit_task_plan", None, ())


# --- The drive start's discard and keep --------------------------------------------------------


def test_discard_walk_over_a_saved_dispatch_starts_from_the_ledger(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    walker.start(PLAN_WRITER_ENTRY)
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())
    assert decide_planning_entry(
        walker, tmp_path, _STATE_DIR, _BRANCH, discard_walk=True
    ) == StartWalk("plan_round", None, ())


def test_discard_walk_over_a_saved_call_starts_from_the_ledger(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="x")
    assert isinstance(walker.start("commit_task_plan"), Call)
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())
    assert decide_planning_entry(
        walker, tmp_path, _STATE_DIR, _BRANCH, discard_walk=True
    ) == StartWalk("commit_task_plan", None, ())


def test_an_answered_push_node_park_is_an_answered_function_park(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="x")
    walker.start("commit_task_plan")
    push = walker.next("committed", "commit_task_plan")
    assert isinstance(push, Call), push
    assert push.node == "push_task_plan"
    parked = walker.next("push_held", "push_task_plan")
    assert isinstance(parked, Interrupt), parked
    assert parked.resume == "push_task_plan"
    assert not answered_function_park(walker, tmp_path, _STATE_DIR, _BRANCH)

    _pair(tmp_path, 1, "push_task_plan (script-driven planning)")

    assert answered_function_park(walker, tmp_path, _STATE_DIR, _BRANCH)


def test_a_saved_dispatch_is_not_an_answered_function_park(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    walker.start(PLAN_WRITER_ENTRY)
    _pair(tmp_path, 1, "push_task_plan (script-driven planning)")
    assert not answered_function_park(walker, tmp_path, _STATE_DIR, _BRANCH)


def test_p1_done_with_the_ui_test_index_starts_at_ui_review(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", ui_index=True)
    assert _decide(walker, tmp_path) == StartWalk(UI_REVIEW_ENTRY, None, ())


def test_p1_done_alone_starts_at_ui_writer(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x")
    assert _decide(walker, tmp_path) == StartWalk(UI_WRITER_ENTRY, None, ())


def test_the_story_index_alone_starts_at_plan_round(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    assert _decide(walker, tmp_path) == StartWalk(PLAN_ROUND_ENTRY, None, ())


def test_nothing_on_disk_starts_fresh_at_plan_writer(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    assert _decide(walker, tmp_path) == StartWalk(PLAN_WRITER_ENTRY, None, ())


def test_a_start_carries_round_resumes_resume_for_its_entry(tmp_path: Path) -> None:
    """A writer entry over a round-0 review file resumes `plan_round` at round 1."""
    init_repo(tmp_path)
    walker = _plant(tmp_path, story=True)
    review = plant_review(tmp_path / "state" / "task_plan_reviews" / "feat_x", 0, FAIL_BODY)
    commit(tmp_path, [tmp_path / _STORY_INDEX, review], "round 0")
    pair = _pair(tmp_path, 1, "task-plan-writer")
    assert _decide(walker, tmp_path) == StartWalk(
        PLAN_WRITER_ENTRY, RoundResume("plan_round", 1), (pair,)
    )


def test_phase_g_and_screen_pairs_are_left_out(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    _pair(tmp_path, 1, "Phase G (implementation review)")
    _pair(tmp_path, 2, "prompt-injection-reviewer (prompt-injection screen) of question_1.md")
    assert _decide(walker, tmp_path) == StartWalk(PLAN_ROUND_ENTRY, None, ())


def test_a_left_out_ui_origin_does_not_send_the_entry_to_ui_writer(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _pair(tmp_path, 1, "Phase G ui-tests-plan-writer")
    kept = _pair(tmp_path, 2, "task-plan-writer")
    assert _decide(walker, tmp_path) == StartWalk(PLAN_WRITER_ENTRY, None, (kept,))


def test_a_graph_hash_pair_is_left_out(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    _pair(tmp_path, 1, "graph-hash (script-driven planning)")
    assert _decide(walker, tmp_path) == StartWalk(PLAN_ROUND_ENTRY, None, ())


def test_a_held_push_pair_leaves_a_finished_plan_at_commit_task_plan(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="x")
    _pair(tmp_path, 1, _HELD_PUSH)
    assert _decide(walker, tmp_path) == StartWalk("commit_task_plan", None, ())


def test_a_held_push_pair_leaves_an_open_plan_at_plan_round(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    _pair(tmp_path, 1, _HELD_PUSH)
    assert _decide(walker, tmp_path) == StartWalk("plan_round", None, ())


def test_a_saved_writer_dispatch_is_continued_without_a_held_push_pair(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    walker.start(PLAN_WRITER_ENTRY)
    _pair(tmp_path, 1, _HELD_PUSH)
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


def test_beside_a_held_push_pair_only_the_writers_own_pair_is_kept(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _pair(tmp_path, 1, _HELD_PUSH)
    kept = _pair(tmp_path, 2, "plan-writer")
    assert _decide(walker, tmp_path) == StartWalk("plan_writer", None, (kept,))


def test_a_setup_pair_is_not_a_writer_pair(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    _pair(tmp_path, 1, "task_setup check_task_prompt (script-driven planning)")
    assert _decide(walker, tmp_path) == StartWalk(PLAN_WRITER_ENTRY, None, ())


def test_both_screen_park_origins_and_a_screen_node_pair_are_not_writer_pairs(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path)
    _pair(tmp_path, 1, "prompt-injection-reviewer (prompt-injection screen)")
    _pair(
        tmp_path, 2, "prompt-injection-reviewer (prompt-injection screen) (script-driven planning)"
    )
    _pair(tmp_path, 3, "task_setup screen_plan (script-driven planning)")
    kept = _pair(tmp_path, 4, "task-plan-writer")
    assert _decide(walker, tmp_path) == StartWalk(PLAN_WRITER_ENTRY, None, (kept,))


# --- The resolved check ------------------------------------------------------------------------


def test_planning_resolved_with_no_saved_walk(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="-", p3="x")
    assert planning_resolved(walker, tmp_path, _STATE_DIR, _BRANCH) is True


def test_planning_is_not_resolved_at_an_unanswered_function_self_park(tmp_path: Path) -> None:
    walker = _push_held_after_p3(tmp_path)
    assert planning_resolved(walker, tmp_path, _STATE_DIR, _BRANCH) is False


def test_planning_is_not_resolved_at_an_answered_function_self_park(tmp_path: Path) -> None:
    walker = _push_held_after_p3(tmp_path)
    _pair(tmp_path, 1, "push_task_plan (script-driven planning)")
    assert planning_resolved(walker, tmp_path, _STATE_DIR, _BRANCH) is False


def test_planning_is_not_resolved_with_p2_open(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2=" ", p3="x")
    assert planning_resolved(walker, tmp_path, _STATE_DIR, _BRANCH) is False
    assert isinstance(_decide(walker, tmp_path), StartWalk)


# --- The entry of a call that brings its agents' returns ---------------------------------------


def test_a_resumed_writer_carries_its_pairs(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    walker.start(PLAN_WRITER_ENTRY)
    pair = _pair(tmp_path, 1, "task-plan-writer")
    _pair(tmp_path, 2, _HELD_PUSH)
    assert resumed_entry(walker, tmp_path, _STATE_DIR, _BRANCH) == ContinueWalk(None, (pair,))


def test_a_resumed_writer_without_pairs_carries_none(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    walker.start(PLAN_WRITER_ENTRY)
    assert resumed_entry(walker, tmp_path, _STATE_DIR, _BRANCH) == ContinueWalk(None, ())


def test_a_resumed_set_carries_no_pairs_whatever_is_on_disk(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    walker.start(PLAN_ROUND_ENTRY)
    _pair(tmp_path, 1, "task-plan-writer")
    (tmp_path / _STORY_INDEX).unlink()
    assert resumed_entry(walker, tmp_path, _STATE_DIR, _BRANCH) == ContinueWalk(None, ())


def test_a_walk_that_waits_for_no_agent_is_not_resumed(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", p2="x")
    walker.start(CONVERGENCE_COMMITS_ENTRY)
    with pytest.raises(ValueError) as caught:
        resumed_entry(walker, tmp_path, _STATE_DIR, _BRANCH)
    assert str(caught.value) == "the saved walk of 'task_plan_writing' waits for no agent"


# --- The unreadable walk and the rebuilt budget------------------------------------------------


def test_an_unreadable_saved_walk_is_a_lost_walk(tmp_path: Path) -> None:
    walker = _plant(tmp_path)
    state = walk_state_path(tmp_path, _STATE_DIR, _BRANCH, "task_plan_writing")
    _write(state, '{"version": 2}')
    decision = _decide(walker, tmp_path)
    assert isinstance(decision, StartWalk), decision
    assert (decision.entry, decision.resume, decision.pairs) == (PLAN_WRITER_ENTRY, None, ())
    assert decision.lost_walk is not None
    assert decision.lost_walk.startswith(f"{state}: ")
    assert not answered_function_park(walker, tmp_path, _STATE_DIR, _BRANCH)


def test_an_answered_cap_park_starts_the_writer_at_counter_0(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    _plant_failed_rounds(tmp_path, 4, (1, 2, 3, 4))
    _write(
        tmp_path / _CLARIFICATIONS / "question_1.md",
        "# Planning escalated at plan_round (cap)\n\n"
        "Raised by: plan_round (script-driven planning)\n## Question\nq\n",
    )
    _write(tmp_path / _CLARIFICATIONS / "answer_1.md", "a\n")
    pair = AnsweredPair(
        index=1,
        question=f"{_CLARIFICATIONS}/question_1.md",
        answer=f"{_CLARIFICATIONS}/answer_1.md",
        raised_by="plan_round (script-driven planning)",
    )
    decision = _decide(walker, tmp_path)
    assert decision == StartWalk(PLAN_WRITER_ENTRY, RoundResume("plan_round", 5), (pair,))
    assert isinstance(decision, StartWalk)
    assert decision.resume is not None
    assert dict(decision.resume.counters) == {}


def test_a_lost_walk_after_an_extend_counts_from_the_extend(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    _plant_failed_rounds(tmp_path, 6, (1, 2, 3, 4, 6, 7))
    assert _decide(walker, tmp_path) == StartWalk(
        PLAN_ROUND_ENTRY, RoundResume("plan_round", 7, counters={"iteration": 2}), ()
    )


# --- Usability ---------------------------------------------------------------------------------


def test_p1_done_makes_a_p1_loop_step_unusable(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x")
    walker.start(PLAN_WRITER_ENTRY)
    assert _decide(walker, tmp_path) == StartWalk(UI_WRITER_ENTRY, None, ())


def test_p2_resolved_makes_a_p2_loop_step_unusable(tmp_path: Path) -> None:
    walker = _plant(tmp_path, p1="x", story=True)
    walker.start(UI_WRITER_ENTRY)
    # P2 is resolved only after the start: planted `[-]` beforehand, `ledger_p2_skipped` skips
    # `ui_writer` and no P2-loop step is saved.
    _write(tmp_path / _LEDGER, _LEDGER_TEMPLATE.format(p1="x", p2="-", p3=" "))
    assert _decide(walker, tmp_path) == StartWalk(CONVERGENCE_COMMITS_ENTRY, None, ())


def test_p1_open_makes_a_p2_loop_step_without_the_p1_passage_unusable(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    walker.start(UI_WRITER_ENTRY)
    assert _decide(walker, tmp_path) == StartWalk(PLAN_ROUND_ENTRY, None, ())


def test_a_saved_call_carrying_the_p1_passage_is_continued(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    walker.start(PLAN_ROUND_ENTRY)
    walker.next("PASS", "architecture_review", _ARCH_REVIEW_0)
    step = walker.next("PASS", "plan_review", _PLAN_REVIEW_0)
    assert isinstance(step, Call), step
    assert step.node == "commit_round_pass"
    assert MilestonePassage("P1") in step.passed
    _pair(tmp_path, 1, "ui-tests-plan-writer")

    resumed = open_walker(tmp_path, _BRANCH, _graph())
    saved = resumed.current()
    assert saved == step
    assert isinstance(saved, Call), saved
    assert MilestonePassage("P1") in saved.passed
    assert _decide(resumed, tmp_path) == ContinueWalk(None, ())


def test_a_missing_story_index_makes_a_gate_set_unusable(tmp_path: Path) -> None:
    walker = _plant(tmp_path, story=True)
    walker.start(PLAN_ROUND_ENTRY)
    (tmp_path / _STORY_INDEX).unlink()
    assert _decide(walker, tmp_path) == StartWalk(PLAN_WRITER_ENTRY, None, ())


def test_a_missing_findings_file_makes_a_revision_unusable(tmp_path: Path) -> None:
    """No review file of the closed round is on disk, so the start has no resume."""
    walker = _plant(tmp_path, story=True)
    _revision_of_plan_writer(walker, _PLAN_REVIEW_0)
    assert _decide(walker, tmp_path) == StartWalk(PLAN_ROUND_ENTRY, None, ())


def test_present_findings_files_keep_a_revision_usable(tmp_path: Path) -> None:
    """The closed round carries both gates' files, so both must be on disk."""
    walker = _plant(tmp_path, story=True)
    _revision_of_plan_writer(walker, _PLAN_REVIEW_0)
    _write(tmp_path / _PLAN_REVIEW_0, FAIL_BODY)
    _write(tmp_path / _ARCH_REVIEW_0, "verdict: PASS\n")
    assert _decide(walker, tmp_path) == ContinueWalk(None, ())


# --- The derived loops and the constants -------------------------------------------------------


def test_the_ledger_loops_are_derived_from_the_real_graph() -> None:
    graph = _graph()
    assert _ledger_loop(graph, "P1") == {
        "plan_round",
        "business_parity_review",
        "architecture_review",
        "plan_review",
        "plan_writer",
    }
    assert _ledger_loop(graph, "P2") == {"ui_writer", "ui_review"}


def test_every_entry_and_path_constant_is_in_the_real_graph() -> None:
    graph = _graph()
    for entry in (
        PLAN_WRITER_ENTRY,
        PLAN_ROUND_ENTRY,
        UI_WRITER_ENTRY,
        UI_REVIEW_ENTRY,
        CONVERGENCE_ENTRY,
        CONVERGENCE_COMMITS_ENTRY,
    ):
        assert entry in graph.entries, entry
    assert STORY_INDEX_PATH in graph.paths
    assert UI_TEST_INDEX_PATH in graph.paths
