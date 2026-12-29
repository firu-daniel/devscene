"""The rule this file exists to enforce: a loop row's drive never continues a live walk — with an
open entry it starts at `pick` whatever the saved walk holds, an unreadable saved walk included,
and with none open it is `LoopDone` unless the row owns a ledger entry that is open or has no
line, which starts at `pick` — except that an open question raised by a node of the graph
is `LoopStillParked` naming that node, and an answered park at a function node resuming at itself
is `ContinueLoop` with `answered`; both parks are checked before the index is read as finished.
An index on disk that cannot be read starts at `pick` on a row with no generator and no ledger
entry, and is a `RecordError` on a row that owns one, as an absent index is on both.
`loop_resolved` holds exactly for `LoopDone`. A row with a review generator starts at `generate`
while its generating entry is open, never again once it is `[x]`: a clean index then starts at
`pick` until the fix entry is ticked too, and an absent one is a `RecordError`. It is `LoopDone`
with both entries `[-]`, and is a `RecordError` with the generating entry alone `[-]`, neither
reading the index; a park is read against its own
graph, so a question qualified with another flow's name parks nothing. A meta-reviewed row with a
question origin starts at `answer` while its generating entry is open and an answered review-park
pair not on the committed index's consumed line names its index, at `generate` otherwise, at
`meta_flip` once the generating entry is `[x]` and the meta entry is not, and is a `RecordError`
naming the meta entry with the generating entry alone `[-]`. A call that brings an agent's return
continues the saved dispatch with no outcome, and is refused at any other step.

The configuration, the readiness index, the ledger and the clarifications are planted under
`tmp_path`; the graph is `entry_loop_graph(review=False, already_passing_closes=False)`, or for the
generator row the shipped `task_architecture_review.graph.json`, read-only, or for the meta-reviewed
row `entry_loop_document(…, generator=…, meta_review=…)` under the flow `task_branch_review`, in a
`git init` repository so a committed index can exist; every saved walk is produced by driving the
real `Walker`. Every expected value is a literal written from the task
plan's rules, never taken from the code under test.
"""

import json
import os
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Dispatch, Interrupt, Walker, load_graph, load_graph_file

from devscene_flow_host.host.entry_loop import LoopRow, MetaReview, ReviewGenerator
from devscene_flow_host.host.loop_entry import (
    ContinueLoop,
    LoopDone,
    LoopEntry,
    LoopStillParked,
    StartLoop,
    decide_loop_entry,
    loop_resolved,
    resumed_loop_entry,
)
from devscene_flow_host.host.loop_rows import PARITY_ROW
from devscene_flow_host.host.store import walk_state_path
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from drive_scripts import CLEAN_REVIEW_INDEX
from entry_loop_graph import entry_loop_document, entry_loop_graph
from round_fixtures import commit, git

_BRANCH: Final = "feat_x"
_STATE_DIR: Final = "state"
_INDEX: Final = "state/story_plans/feat_x_story_plan.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_ROW: Final = LoopRow(
    row="A",
    index="{state_dir}/story_plans/{branch}_story_plan.md",
    detail_file="{state_dir}/task_plans/{branch}/task_{k}_plan.md",
    word="Task",
    heading_in_index=False,
    commit_unit="task",
    findings_folder=None,
    review_first_line="Review the in-progress task.",
    unit_label="Task {k}",
)
_OWNING_ROW: Final = replace(_ROW, ledger_entry="A")
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"


def _write(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _plant(root: Path, *, done: bool) -> Walker:
    _write(
        root / "devscene.config.json",
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": _STATE_DIR,
                "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
            }
        ),
    )
    second = "x" if done else " "
    _write(
        root / _INDEX,
        "# Story\n"
        "\n"
        "## Phase 2 Readiness — Ordered Fix List\n"
        "1. [x] **Task 1** — first _(layer: general)_\n"
        f"2. [{second}] **Task 2** — second _(layer: general)_\n",
    )
    return open_walker(root, _BRANCH, entry_loop_graph(review=False, already_passing_closes=False))


def _question(root: Path, n: int, node: str, *, answered: bool) -> None:
    _write(
        root / _CLARIFICATIONS / f"question_{n}.md",
        f"# Parked\n\nRaised by: {node} (script-driven planning)\n\n## Q1 — Go on?\n",
    )
    if answered:
        _write(root / _CLARIFICATIONS / f"answer_{n}.md", "yes\n")


def _plant_ledger(root: Path, mark: str) -> None:
    _write(root / _LEDGER, f"# Progress\n\n- [x] P3. Plan review\n- [{mark}] A. Implementation\n")


def _decide(walker: Walker, root: Path, row: LoopRow = _ROW) -> LoopEntry:
    decision = decide_loop_entry(walker, root, _STATE_DIR, _BRANCH, row)
    assert loop_resolved(walker, root, _STATE_DIR, _BRANCH, row) == isinstance(decision, LoopDone)
    return decision


def _at_implement(walker: Walker) -> None:
    assert isinstance(walker.start("pick"), Call)
    step = walker.next("next", "pick")
    assert isinstance(step, Dispatch), step
    assert step.node == "implement"


def _parked_at_commit(walker: Walker) -> None:
    _at_implement(walker)
    advance = walker.next("implemented")
    assert isinstance(advance, Call), advance
    assert advance.node == "advance"
    commit = walker.next("last_layer", "advance")
    assert isinstance(commit, Call), commit
    assert commit.node == "commit"
    parked = walker.next("error", "commit")
    assert isinstance(parked, Interrupt), parked
    assert (parked.node, parked.resume) == ("commit", "commit")


def test_no_saved_walk_with_an_open_entry_starts_at_pick(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    assert _decide(walker, tmp_path) == StartLoop("pick")


def test_every_entry_ticked_is_loop_done(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    assert _decide(walker, tmp_path) == LoopDone()


def test_a_walk_saved_mid_unit_still_starts_at_pick(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    _at_implement(walker)
    assert _decide(walker, tmp_path) == StartLoop("pick")


def test_an_unreadable_saved_walk_counts_as_none(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    _write(walk_state_path(tmp_path, _STATE_DIR, _BRANCH, "entry_loop"), "not json\n")
    assert _decide(walker, tmp_path) == StartLoop("pick")


def test_an_open_question_from_implement_stays_parked_with_every_entry_ticked(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=True)
    _at_implement(walker)
    _question(tmp_path, 1, "implement", answered=False)
    assert _decide(walker, tmp_path) == LoopStillParked("implement")


def test_an_open_question_from_outside_the_graph_does_not_park(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _question(tmp_path, 1, "plan_writer", answered=False)
    assert _decide(walker, tmp_path) == LoopDone()


def test_an_answered_commit_park_is_continued_with_every_entry_ticked(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _parked_at_commit(walker)
    _question(tmp_path, 1, "commit", answered=True)
    assert _decide(walker, tmp_path) == ContinueLoop("answered")


def test_an_unanswered_commit_park_stays_parked(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    _parked_at_commit(walker)
    _question(tmp_path, 1, "commit", answered=False)
    assert _decide(walker, tmp_path) == LoopStillParked("commit")


def test_every_entry_ticked_with_the_rows_ledger_entry_open_starts_at_pick(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=True)
    _plant_ledger(tmp_path, " ")
    assert _decide(walker, tmp_path, _OWNING_ROW) == StartLoop("pick")
    assert loop_resolved(walker, tmp_path, _STATE_DIR, _BRANCH, _OWNING_ROW) is False


def test_every_entry_ticked_with_the_rows_ledger_entry_ticked_is_loop_done(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=True)
    _plant_ledger(tmp_path, "x")
    assert _decide(walker, tmp_path, _OWNING_ROW) == LoopDone()
    assert loop_resolved(walker, tmp_path, _STATE_DIR, _BRANCH, _OWNING_ROW) is True


def test_a_row_owning_no_ledger_entry_ignores_the_ledger(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _plant_ledger(tmp_path, " ")
    assert _decide(walker, tmp_path) == LoopDone()


def test_a_ledger_with_no_line_for_the_entry_counts_it_open(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _write(tmp_path / _LEDGER, "# Progress\n\n- [x] P3. Plan review\n")
    assert _decide(walker, tmp_path, _OWNING_ROW) == StartLoop("pick")


def test_an_unreadable_index_starts_at_pick_on_a_row_owning_no_ledger_entry(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=False)
    _write(tmp_path / _INDEX, "# Story\n")
    assert _decide(walker, tmp_path) == StartLoop("pick")


def test_an_unreadable_index_is_a_record_error_on_a_row_owning_a_ledger_entry(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=False)
    _plant_ledger(tmp_path, " ")
    _write(tmp_path / _INDEX, "# Story\n")
    with pytest.raises(RecordError) as raised:
        decide_loop_entry(walker, tmp_path, _STATE_DIR, _BRANCH, _OWNING_ROW)
    assert str(raised.value) == (
        f"{tmp_path / _INDEX}: no '## Phase 2 Readiness — Ordered Fix List' section"
    )


def test_an_absent_index_is_a_record_error_on_a_row_owning_no_ledger_entry(
    tmp_path: Path,
) -> None:
    walker = _plant(tmp_path, done=False)
    (tmp_path / _INDEX).unlink()
    with pytest.raises(RecordError) as raised:
        decide_loop_entry(walker, tmp_path, _STATE_DIR, _BRANCH, _ROW)
    assert str(raised.value) == f"the readiness index '{tmp_path / _INDEX}' does not exist"


def test_an_open_question_from_a_node_wins_over_the_open_ledger_entry(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _plant_ledger(tmp_path, " ")
    _at_implement(walker)
    _question(tmp_path, 1, "implement", answered=False)
    assert _decide(walker, tmp_path, _OWNING_ROW) == LoopStillParked("implement")


# --- A call that brings an agent's return -------------------------------------------------------


def test_a_resumed_call_continues_the_saved_dispatch_with_no_outcome(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    _at_implement(walker)
    assert resumed_loop_entry(walker) == ContinueLoop(None)


def test_a_resumed_call_at_any_other_step_or_with_no_walk_is_refused(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=False)
    message = "^the saved walk of 'entry_loop' waits for no agent$"
    with pytest.raises(ValueError, match=message):
        resumed_loop_entry(walker)
    walker.start("pick")
    with pytest.raises(ValueError, match=message):
        resumed_loop_entry(walker)
    _parked_at_commit(walker)
    with pytest.raises(ValueError, match=message):
        resumed_loop_entry(walker)


# --- A row with a review generator --------------------------------------------------------------

_FLOWS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts" / "flows"
_ARCH_INDEX: Final = "state/architecture_branch_reviews/feat_x_arch_review.md"
_ARCH_ROW: Final = LoopRow(
    row="A2",
    index="{state_dir}/architecture_branch_reviews/{branch}_arch_review.md",
    detail_file="{state_dir}/architecture_branch_reviews/{branch}_arch_review/finding_{k}.md",
    word="Finding",
    heading_in_index=False,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="",
    unit_label="Finding {k}",
    ledger_entry="A2f",
    generator=ReviewGenerator(
        agent="architecture-reviewer",
        step="arch-review",
        label="the architecture review",
        review_entry="A2g",
        tokens=(),
    ),
)


def _plant_arch(root: Path, generate: str, close: str) -> Walker:
    _plant(root, done=True)
    _write(
        root / _LEDGER,
        f"# Progress\n\n- [x] A. Implementation\n- [{generate}] A2g. Architecture review\n"
        f"- [{close}] A2f. Architecture fixes\n",
    )
    return open_walker(
        root, _BRANCH, load_graph_file(_FLOWS / "task_architecture_review.graph.json")
    )


def test_an_open_generating_entry_starts_at_generate(tmp_path: Path) -> None:
    walker = _plant_arch(tmp_path, " ", " ")
    assert _decide(walker, tmp_path, _ARCH_ROW) == StartLoop("generate")


def test_a_ticked_generating_entry_with_a_clean_index_starts_at_pick(tmp_path: Path) -> None:
    walker = _plant_arch(tmp_path, "x", " ")
    _write(tmp_path / _ARCH_INDEX, CLEAN_REVIEW_INDEX)
    assert _decide(walker, tmp_path, _ARCH_ROW) == StartLoop("pick")


def test_both_entries_ticked_with_a_clean_index_is_loop_done(tmp_path: Path) -> None:
    walker = _plant_arch(tmp_path, "x", "x")
    _write(tmp_path / _ARCH_INDEX, CLEAN_REVIEW_INDEX)
    assert _decide(walker, tmp_path, _ARCH_ROW) == LoopDone()


def test_both_entries_ticked_with_no_index_is_a_record_error(tmp_path: Path) -> None:
    walker = _plant_arch(tmp_path, "x", "x")
    with pytest.raises(RecordError) as raised:
        decide_loop_entry(walker, tmp_path, _STATE_DIR, _BRANCH, _ARCH_ROW)
    assert str(raised.value) == f"the readiness index '{tmp_path / _ARCH_INDEX}' does not exist"


def test_both_entries_skipped_is_loop_done(tmp_path: Path) -> None:
    walker = _plant_arch(tmp_path, "-", "-")
    assert _decide(walker, tmp_path, _ARCH_ROW) == LoopDone()


def test_a_skipped_generating_entry_with_the_rows_entry_open_is_a_record_error(
    tmp_path: Path,
) -> None:
    walker = _plant_arch(tmp_path, "-", " ")
    with pytest.raises(RecordError) as raised:
        decide_loop_entry(walker, tmp_path, _STATE_DIR, _BRANCH, _ARCH_ROW)
    assert str(raised.value) == (
        "the ledger 'state/flow_progress/feat_x_progress.md' has A2g [-] but A2f not"
    )


def test_a_question_qualified_with_its_flow_parks_at_that_node(tmp_path: Path) -> None:
    walker = _plant_arch(tmp_path, "x", " ")
    _question(tmp_path, 1, "task_architecture_review implement", answered=False)
    assert _decide(walker, tmp_path, _ARCH_ROW) == LoopStillParked("implement")


def test_a_question_qualified_with_another_flow_parks_nothing(tmp_path: Path) -> None:
    _plant(tmp_path, done=False)
    walker = open_walker(
        tmp_path, _BRANCH, load_graph_file(_FLOWS / "task_implementation.graph.json")
    )
    _question(tmp_path, 1, "task_architecture_review implement", answered=False)
    assert _decide(walker, tmp_path) == StartLoop("pick")


def test_the_parity_rows_skipped_generating_entry_keeps_its_message(tmp_path: Path) -> None:
    walker = _plant(tmp_path, done=True)
    _write(
        tmp_path / _LEDGER,
        "# Progress\n\n- [-] A1.5g. Parity review\n- [ ] A1.5f. Parity fixes\n",
    )
    with pytest.raises(RecordError) as raised:
        decide_loop_entry(walker, tmp_path, _STATE_DIR, _BRANCH, PARITY_ROW)
    assert str(raised.value) == (
        "the ledger 'state/flow_progress/feat_x_progress.md' has A1.5g [-] but A1.5f not"
    )


# --- A meta-reviewed row with a question origin -------------------------------------------------

_CODE_INDEX: Final = "state/code_reviews/feat_x_code_review.md"
_META_ROW: Final = LoopRow(
    row="B",
    index="{state_dir}/code_reviews/{branch}_code_review.md",
    detail_file="{state_dir}/code_reviews/{branch}_code_review/finding_{k}.md",
    word="Finding",
    heading_in_index=False,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="",
    unit_label="Finding {k}",
    ledger_entry="C",
    generator=ReviewGenerator(
        agent="branch-reviewer",
        step="review-plan",
        label="the code review",
        review_entry="Bg",
        tokens=(),
        meta=MetaReview(
            agent="review-plan-reviewer",
            step="meta-review",
            entry="Bm",
            folder="{state_dir}/review_plan_reviews/{branch}/",
            tokens=(),
        ),
        questions_origin="Phase B review questions",
    ),
)
_OPEN_INDEX: Final = (
    "# Review\n\n## Phase 2 Readiness — Ordered Fix List\n1. [ ] **Finding 1** — one\n"
)


@pytest.fixture
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _plant_meta(root: Path, generate: str, meta: str, close: str) -> Walker:
    _plant(root, done=True)
    git(root, "init", "-q", "-b", _BRANCH)
    commit(root, [root / "devscene.config.json"], "one")
    _write(
        root / _LEDGER,
        f"# Progress\n\n- [x] A. Implementation\n- [{generate}] Bg. Code review\n"
        f"- [{meta}] Bm. Meta-review\n- [{close}] C. Code review fixes\n",
    )
    document = entry_loop_document(
        review=False,
        already_passing_closes=False,
        closes_row=True,
        generator=("branch-reviewer", "[B · review-plan · iter {iteration}] → b", "g"),
        meta_review=("review-plan-reviewer", "[B · meta-review · iter {iteration}] → m", "m"),
    )
    document["flow"] = "task_branch_review"
    return open_walker(root, _BRANCH, load_graph(document))


def _review_question(root: Path, n: int, *, answered: bool) -> None:
    _write(
        root / _CLARIFICATIONS / f"question_{n}.md",
        "# Parked\n\nRaised by: task_branch_review questions_push (script-driven planning)\n"
        f"Review park: {_CODE_INDEX}\n\n## Q1 — Keep finding 1?\n",
    )
    if answered:
        _write(root / _CLARIFICATIONS / f"answer_{n}.md", "yes\n")


def _commit_index(root: Path, body: str) -> None:
    _write(root / _CODE_INDEX, body)
    commit(root, [root / _CODE_INDEX], "index")


@pytest.mark.usefixtures("_isolated_git")
def test_an_open_generating_entry_with_no_pair_starts_at_generate(tmp_path: Path) -> None:
    walker = _plant_meta(tmp_path, " ", " ", " ")
    assert _decide(walker, tmp_path, _META_ROW) == StartLoop("generate")


@pytest.mark.usefixtures("_isolated_git")
def test_a_pending_answered_review_pair_starts_at_answer(tmp_path: Path) -> None:
    walker = _plant_meta(tmp_path, " ", " ", " ")
    _commit_index(tmp_path, _OPEN_INDEX)
    _review_question(tmp_path, 1, answered=True)
    assert _decide(walker, tmp_path, _META_ROW) == StartLoop("answer")


@pytest.mark.usefixtures("_isolated_git")
def test_a_pair_on_the_committed_consumed_line_starts_at_generate(tmp_path: Path) -> None:
    walker = _plant_meta(tmp_path, " ", " ", " ")
    _commit_index(
        tmp_path,
        _OPEN_INDEX + "\nPark answer consumed: state/clarifications/feat_x/answer_1.md\n",
    )
    _review_question(tmp_path, 1, answered=True)
    assert _decide(walker, tmp_path, _META_ROW) == StartLoop("generate")


@pytest.mark.usefixtures("_isolated_git")
def test_an_unanswered_review_question_stays_parked_at_questions_push(tmp_path: Path) -> None:
    walker = _plant_meta(tmp_path, " ", " ", " ")
    _commit_index(tmp_path, _OPEN_INDEX)
    _review_question(tmp_path, 1, answered=False)
    assert _decide(walker, tmp_path, _META_ROW) == LoopStillParked("questions_push")


def _at_commit_questions(walker: Walker) -> None:
    assert isinstance(walker.start("generate"), Dispatch)
    step = walker.next("questions", "generate")
    assert isinstance(step, Call), step
    assert step.node == "commit_questions"


@pytest.mark.usefixtures("_isolated_git")
def test_an_answered_commit_questions_park_starts_at_generate(tmp_path: Path) -> None:
    walker = _plant_meta(tmp_path, " ", " ", " ")
    _commit_index(tmp_path, _OPEN_INDEX)
    _at_commit_questions(walker)
    parked = walker.next("error", "commit_questions")
    assert isinstance(parked, Interrupt), parked
    assert (parked.node, parked.resume) == ("commit_questions", "commit_questions")
    _question(tmp_path, 1, "commit_questions", answered=True)
    assert _decide(walker, tmp_path, _META_ROW) == StartLoop("generate")


@pytest.mark.usefixtures("_isolated_git")
def test_an_answered_questions_push_park_starts_at_generate(tmp_path: Path) -> None:
    walker = _plant_meta(tmp_path, " ", " ", " ")
    _commit_index(tmp_path, _OPEN_INDEX)
    _at_commit_questions(walker)
    push = walker.next("committed", "commit_questions")
    assert isinstance(push, Call), push
    assert push.node == "questions_push"
    parked = walker.next("push_held", "questions_push")
    assert isinstance(parked, Interrupt), parked
    assert (parked.node, parked.resume) == ("questions_push", "questions_push")
    _question(tmp_path, 1, "questions_push", answered=True)
    assert _decide(walker, tmp_path, _META_ROW) == StartLoop("generate")


@pytest.mark.usefixtures("_isolated_git")
def test_a_ticked_generating_entry_with_the_meta_entry_open_starts_at_meta_flip(
    tmp_path: Path,
) -> None:
    walker = _plant_meta(tmp_path, "x", " ", " ")
    _commit_index(tmp_path, _OPEN_INDEX)
    assert _decide(walker, tmp_path, _META_ROW) == StartLoop("meta_flip")


@pytest.mark.usefixtures("_isolated_git")
def test_both_review_entries_ticked_with_an_open_finding_starts_at_pick(tmp_path: Path) -> None:
    walker = _plant_meta(tmp_path, "x", "x", " ")
    _commit_index(tmp_path, _OPEN_INDEX)
    assert _decide(walker, tmp_path, _META_ROW) == StartLoop("pick")


@pytest.mark.usefixtures("_isolated_git")
def test_every_meta_row_entry_resolved_with_the_index_ticked_is_loop_done(
    tmp_path: Path,
) -> None:
    walker = _plant_meta(tmp_path, "x", "x", "x")
    _commit_index(
        tmp_path,
        "# Review\n\n## Phase 2 Readiness — Ordered Fix List\n1. [x] **Finding 1** — one\n",
    )
    assert _decide(walker, tmp_path, _META_ROW) == LoopDone()


@pytest.mark.usefixtures("_isolated_git")
def test_a_skipped_generating_entry_with_the_meta_entry_open_is_a_record_error(
    tmp_path: Path,
) -> None:
    walker = _plant_meta(tmp_path, "-", " ", "-")
    with pytest.raises(RecordError) as raised:
        decide_loop_entry(walker, tmp_path, _STATE_DIR, _BRANCH, _META_ROW)
    assert str(raised.value) == (
        "the ledger 'state/flow_progress/feat_x_progress.md' has Bg [-] but Bm not"
    )
