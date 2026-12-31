"""The rule this file exists to enforce: each of a user-review round's closing conditions counts
only this round's units, scoped by the round's commits and the review files they first added, and
fires when it occurred in the round and stays silent when it did not; the task run's units and an
earlier round's never produce one, even where they share a unit number or a review folder with this
round's. The fixes of the round's interactive tests count by the failed test round's list they
belong to, since their numbers repeat in every list.
`round_closing_label` names the round and its fix-plan titles, or the round alone.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out: the task run's commits come first, then round 1's review file, its units and
its review files, then round 2's review file. Every expected value is a literal written from the
task plan's rules, never taken from the output of the code under test; a short sha is read back from
the planted repository through `git rev-parse --short`. One case reads the shipped fix-planning
graph as read-only input. Each condition that reads the round's commits reads them when the
round's fix-plan index lists an entry.

Deliberately not covered:
- Reviewer overlap, a defect class repeated across units, and whether a later round's findings were
  new or raised again: the task prompt leaves them out.
- A review file an earlier round added and this round changed: it stays the earlier round's.
- A review file of a later round committed during this one: it counts as this round's.
- An `OSError` while reading a committed file: no portable way to plant one under `tmp_path`.
"""

import os
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest
from graphscene import DispatchNode, load_graph_file

from devscene_flow_host.host.closing_observations import ClosingEntry
from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.round_closing_observations import (
    _FIX_PLAN_GATE_FOLDERS,
    round_closing_entries,
    round_closing_label,
)
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git, plant_review

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/user_review_fix_planning.graph.json"
)
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_REVIEW: Final = {
    1: "state/user_reviews/feat_x_review.md",
    2: "state/user_reviews/feat_x_review_2.md",
}
_FIX_PLAN: Final = {
    1: "state/user_reviews/feat_x_fix_plan.md",
    2: "state/user_reviews/feat_x_fix_plan_2.md",
}
_ITEM: Final = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_{k}"
_PARITY_GATE: Final = "state/business_parity_user_review_reviews/feat_x/user_review_{n}"
_ARCH_GATE: Final = "state/architecture_user_review_reviews/feat_x/user_review_{n}"
_GATE_PLAN: Final = "state/test_fix_plans/feat_x_review_{n}_round_{j}.md"
_GATE_REVIEWS: Final = "state/test_fix_plan_reviews/feat_x_review_{n}_round_{j}"
_GATE_ITEM: Final = "state/test_fix_point_reviews/feat_x_review_{n}_round_{j}/item_{p}"
_TASK_GATE_PLAN: Final = "state/test_fix_plans/feat_x_task_round_{j}.md"
_TASK_GATE_REVIEWS: Final = "state/test_fix_plan_reviews/feat_x_task_round_1"
_TEST_ROUND: Final = "state/qa_reviews/feat_x_qa_review{suffix}/qa_review_0.md"
_TEST_ITEM: Final = "state/qa_review_point_reviews/feat_x_qa_review{suffix}/item_{p}"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture
def branch(tmp_path: Path) -> Path:
    """A branch holding the task run's one commit and no round."""
    git(tmp_path, "init", "-q", "-b", "dev")
    _land(tmp_path, {"devscene.config.json": '{"defaultBranch": "dev", "stateDir": "state"}\n'})
    git(tmp_path, "checkout", "-q", "-b", "feat_x")
    _land(tmp_path, {"src/task.py": "x\n"}, "feat: Task 1 — Add x")
    return tmp_path


@pytest.fixture
def repo(branch: Path) -> Path:
    """The branch with rounds 1 and 2 opened, nothing committed in either."""
    _open(branch, 1)
    _open(branch, 2)
    return branch


def _land(root: Path, files: Mapping[str, str], message: str = "chore: Plant") -> str:
    """Commits the files and returns the commit's short sha."""
    paths = []
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        paths.append(path)
    commit(root, paths, message)
    return git(root, "rev-parse", "--short", "HEAD").strip()


def _open(root: Path, number: int) -> None:
    _land(root, {_REVIEW[number]: "# Review\n"}, "chore: Plant review")


def _land_reviews(root: Path, folder: str, bodies: Mapping[int, str]) -> None:
    paths = [plant_review(root / folder, n, body) for n, body in bodies.items()]
    commit(root, paths, "chore: Plant reviews")


def _index(*ids: str) -> str:
    entries = "".join(f"{n}. [x] **Finding {k}** — Fix {k}\n" for n, k in enumerate(ids, start=1))
    return f"# Index\n\n{_HEADING}\n\n{entries}"


def _derive(root: Path, number: int = 2) -> tuple[ClosingEntry, ...]:
    """The entries of a round whose every condition can be read."""
    lines: list[str] = []
    entries = round_closing_entries(root, "state", "feat_x", number, lines.append)
    assert lines == []
    return entries


def _rounds(evidence: str) -> ClosingEntry:
    return ClosingEntry(
        "optimization",
        "A unit needed three or more review rounds",
        evidence,
        "1 unit(s) with three or more rounds",
    )


def _no_change(evidence: str) -> ClosingEntry:
    return ClosingEntry(
        "optimization",
        "A phase or reviewer changed nothing",
        evidence,
        "1 phase(s) or reviewer(s) that changed nothing",
    )


def test_a_round_with_nothing_to_report_has_no_entry(repo: Path) -> None:
    assert _derive(repo) == ()


def test_the_fix_plans_rounds_are_its_gates_distinct_numbers(repo: Path) -> None:
    _land_reviews(repo, _PARITY_GATE.format(n=2), {0: FAIL_BODY, 1: PASS_BODY})
    _land_reviews(repo, _ARCH_GATE.format(n=2), {1: FAIL_BODY})
    assert _derive(repo) == ()
    _land_reviews(repo, _ARCH_GATE.format(n=2), {2: PASS_BODY})
    assert _derive(repo) == (_rounds("the fix plan: 3 rounds"),)


@pytest.mark.parametrize(
    ("index", "folder", "unit"),
    [
        (_FIX_PLAN[2], _ITEM.format(k="7"), "Finding 7 of the fix plan"),
        (
            _GATE_PLAN.format(n=2, j=1),
            _GATE_REVIEWS.format(n=2, j=1),
            "the test fix plan of gate round 1",
        ),
        (
            _GATE_PLAN.format(n=2, j=1),
            _GATE_ITEM.format(n=2, j=1, p=1),
            "Finding 7 of gate round 1",
        ),
    ],
)
def test_three_reviews_with_a_must_fix_are_three_rounds(
    repo: Path, index: str, folder: str, unit: str
) -> None:
    _land(repo, {index: _index("7")})
    _land_reviews(repo, folder, {0: FAIL_BODY, 1: FAIL_BODY, 2: PASS_BODY})
    assert _derive(repo) == ()
    _land_reviews(repo, folder, {2: FAIL_BODY})
    assert _derive(repo) == (_rounds(f"{unit}: 3 rounds"),)


def test_each_tracked_test_fix_plan_is_one_failed_gate_round(repo: Path) -> None:
    _land(repo, {_GATE_PLAN.format(n=2, j=j): _index("1") for j in (1, 2)})
    third = repo / _GATE_PLAN.format(n=2, j=3)
    third.write_text(_index("1"), encoding="utf-8")
    assert _derive(repo) == ()
    commit(repo, [third], "chore: Plant")
    assert _derive(repo) == (_rounds("the round's Run gates: 3 rounds"),)


def test_the_rounds_own_failed_test_rounds_are_counted_from_three_on(repo: Path) -> None:
    _land(repo, {_TEST_ROUND.format(suffix=suffix): _index("1") for suffix in ("", "_2", "_3")})
    _land(repo, {_LEDGER: "# Flow progress — feat_x   (engine: user_review, round 2)\n"})
    assert _derive(repo) == ()
    _land(repo, {_TEST_ROUND.format(suffix=suffix): _index("1") for suffix in ("_4", "_5")})
    assert _derive(repo) == ()
    _land(repo, {_TEST_ROUND.format(suffix="_6"): _index("1")})
    assert _derive(repo) == (_rounds("the round's interactive tests: 3 rounds"),)


def _commit_test_fix(root: Path, suffix: str, k: int, record: str) -> str:
    """Commits a `QA finding` that changes the list `suffix` names; the commit's short sha."""
    rel = _TEST_ROUND.format(suffix=suffix)
    text = (root / rel).read_text(encoding="utf-8")
    return _land(root, {rel: f"{text}\n"}, f"fix: QA finding {k} — Fix\n\n{record}")


@pytest.fixture
def tested(repo: Path) -> Path:
    """Round 2 with a fix plan listing Finding 7 and with the lists of its test rounds 2 and 3,
    Finding 1 second in both. The task run's list of test round 1 has a Finding 1 that meets every
    condition but a passing review."""
    _land(repo, {_FIX_PLAN[2]: _index("7"), _TEST_ROUND.format(suffix=""): _index("4", "1")})
    old = _TEST_ITEM.format(suffix="", p=2)
    _land_reviews(repo, old, {0: FAIL_BODY, 1: FAIL_BODY, 2: FAIL_BODY})
    _commit_test_fix(repo, "", 1, "mark Finding 1 done — old.md")
    _commit_test_fix(repo, "", 1, "record disposition of Finding 1 — old")
    _land(repo, {_LEDGER: "# Flow progress — feat_x   (engine: user_review, round 2)\n"})
    _land(repo, {_TEST_ROUND.format(suffix=suffix): _index("4", "1") for suffix in ("_2", "_3")})
    return repo


def test_a_test_fix_with_three_reviews_is_named_by_its_test_round(tested: Path) -> None:
    _land_reviews(tested, _TEST_ITEM.format(suffix="_2", p=2), {0: FAIL_BODY, 1: FAIL_BODY})
    _land_reviews(tested, _TEST_ITEM.format(suffix="_3", p=2), {0: FAIL_BODY, 1: PASS_BODY})
    assert _derive(tested) == ()
    _land_reviews(tested, _TEST_ITEM.format(suffix="_3", p=2), {2: FAIL_BODY, 3: FAIL_BODY})
    _land_reviews(tested, _ITEM.format(k="7"), {0: FAIL_BODY, 1: FAIL_BODY, 2: FAIL_BODY})
    assert _derive(tested) == (
        ClosingEntry(
            "optimization",
            "A unit needed three or more review rounds",
            "Finding 7 of the fix plan: 3 rounds; "
            "Finding 1 of round 3 of the interactive tests: 3 rounds",
            "2 unit(s) with three or more rounds",
        ),
    )


def test_the_test_fixes_layer_review_is_one_item_over_all_lists(tested: Path) -> None:
    for suffix in ("_2", "_3"):
        _land_reviews(tested, _TEST_ITEM.format(suffix=suffix, p=2), {0: PASS_BODY})
    _land_reviews(tested, _ITEM.format(k="7"), {0: PASS_BODY})
    assert _derive(tested) == (
        ClosingEntry(
            "optimization",
            "A phase or reviewer changed nothing",
            "the fixes' layer review; the layer review of the interactive tests' fixes",
            "2 phase(s) or reviewer(s) that changed nothing",
        ),
    )
    _land_reviews(tested, _TEST_ITEM.format(suffix="_2", p=2), {1: FAIL_BODY})
    assert _derive(tested) == (_no_change("the fixes' layer review"),)


def test_the_test_fixes_commits_count_by_the_list_they_change(tested: Path) -> None:
    fix = _land(
        tested,
        {"src/a.py": "x\n"},
        "fix: User review finding 7 — Fix a\n\nmark Finding 7 done — i.md",
    )
    _land(
        tested,
        {"src/b.py": "x\n"},
        "fix: QA finding 1 — Fix b\n\nrecord disposition of Finding 1 — another review's",
    )
    done = _commit_test_fix(tested, "_2", 1, "mark Finding 1 done — j.md")
    refused = _commit_test_fix(tested, "_3", 1, "record disposition of Finding 1 — refused")
    passing = _commit_test_fix(tested, "_3", 4, "mark Finding 4 already passing — fixed by 1")
    disposed = _land(
        tested,
        {"src/a.py": "y\n"},
        "fix: User review finding 7 — Fix a\n\nrecord disposition of Finding 7 — no",
    )
    assert _derive(tested) == (
        ClosingEntry(
            "optimization",
            "A unit's commit changed only its index",
            f"User review finding 7 ({fix}): i.md; QA finding 1 ({done}): j.md",
            "2 commit(s) with no work file",
        ),
        ClosingEntry(
            "agent-contract",
            "A unit was closed without a fix",
            f"QA finding 1 ({refused}): refused; QA finding 4 ({passing}): fixed by 1; "
            f"User review finding 7 ({disposed}): no",
            "3 unit(s) closed without a fix",
        ),
    )


@pytest.mark.parametrize(
    ("folder", "name"),
    [
        (_PARITY_GATE.format(n=2), "the fix plan's business parity review"),
        (_ARCH_GATE.format(n=2), "the fix plan's architecture review"),
    ],
)
def test_a_fix_plan_gate_with_no_fail_is_listed(repo: Path, folder: str, name: str) -> None:
    _land_reviews(repo, folder, {0: PASS_BODY, 1: PASS_BODY})
    assert _derive(repo) == (_no_change(name),)
    _land_reviews(repo, folder, {1: FAIL_BODY})
    assert _derive(repo) == ()


def test_fixes_whose_commits_hold_only_state_paths_are_listed(repo: Path) -> None:
    _land(repo, {_FIX_PLAN[2]: _index()})
    assert _derive(repo) == (_no_change("the fixes"),)
    _land(repo, {_FIX_PLAN[2]: _index("1", "2")})
    assert _derive(repo) == ()
    _land(repo, {"state/notes_1.md": "x\n"}, "fix: User review finding 1 — Fix a")
    assert _derive(repo) == ()
    _land(repo, {"state/notes_2.md": "x\n"}, "fix: User review finding 2 — Fix b")
    assert _derive(repo) == (_no_change("the fixes"),)
    _land(repo, {"src/b.py": "x\n"}, "fix: User review finding 2 — Fix c")
    assert _derive(repo) == ()


def test_a_fixes_layer_review_with_no_must_fix_is_listed(repo: Path) -> None:
    _land(repo, {_FIX_PLAN[2]: _index("1", "2")})
    _land_reviews(repo, _ITEM.format(k="1"), {0: PASS_BODY})
    _land_reviews(repo, _ITEM.format(k="2"), {0: PASS_BODY})
    assert _derive(repo) == (_no_change("the fixes' layer review"),)
    _land_reviews(repo, _ITEM.format(k="2"), {1: FAIL_BODY})
    assert _derive(repo) == ()


@pytest.mark.parametrize(
    ("folder", "name"),
    [
        (_GATE_REVIEWS.format(n=2, j=1), "the test fix plan review of gate round 1"),
        (_GATE_ITEM.format(n=2, j=1, p=1), "the test fixes' layer review of gate round 1"),
    ],
)
def test_a_gate_rounds_review_with_no_must_fix_is_listed(
    repo: Path, folder: str, name: str
) -> None:
    _land(repo, {_GATE_PLAN.format(n=2, j=1): _index("5")})
    _land_reviews(repo, folder, {0: PASS_BODY, 1: PASS_BODY})
    assert _derive(repo) == (_no_change(name),)
    _land_reviews(repo, folder, {1: FAIL_BODY})
    assert _derive(repo) == ()


def test_a_review_with_no_committed_file_did_not_run(repo: Path) -> None:
    _land(repo, {_FIX_PLAN[2]: _index("1"), _GATE_PLAN.format(n=2, j=1): _index("1")})
    for folder in (
        _PARITY_GATE.format(n=2),
        _ITEM.format(k="1"),
        _GATE_REVIEWS.format(n=2, j=1),
        _GATE_ITEM.format(n=2, j=1, p=1),
    ):
        plant_review(repo / folder, 0, PASS_BODY)
    assert _derive(repo) == ()


def test_the_commits_that_changed_only_their_index_are_listed(repo: Path) -> None:
    _land(repo, {_FIX_PLAN[2]: _index("1", "2"), _GATE_PLAN.format(n=2, j=1): _index("3")})
    _land(repo, {"src/a.py": "x\n"}, "fix: User review finding 1 — Fix a")
    assert _derive(repo) == ()
    fix = _land(
        repo,
        {"src/b.py": "x\n"},
        "fix: User review finding 2 — Fix b\n\nmark Finding 2 done — i.md",
    )
    test_fix = _land(
        repo, {"src/c.py": "x\n"}, "fix: Test fix 3 — Fix c\n\nmark Finding 3 done — j.md, f.md"
    )
    assert _derive(repo) == (
        ClosingEntry(
            "optimization",
            "A unit's commit changed only its index",
            f"User review finding 2 ({fix}): i.md; Test fix 3 ({test_fix}): j.md, f.md",
            "2 commit(s) with no work file",
        ),
    )


def test_the_units_closed_without_a_fix_are_listed(repo: Path) -> None:
    _land(repo, {_FIX_PLAN[2]: _index("1"), _GATE_PLAN.format(n=2, j=1): _index("3")})
    fix = _land(
        repo,
        {"src/a.py": "x\n"},
        "fix: User review finding 1 — Fix a\n\nrecord disposition of Finding 1 — the guard refused",
    )
    test_fix = _land(
        repo,
        {"src/b.py": "x\n"},
        "fix: Test fix 3 — Fix b\n\nmark Finding 3 already passing — fixed by finding 1",
    )
    assert _derive(repo) == (
        ClosingEntry(
            "agent-contract",
            "A unit was closed without a fix",
            f"User review finding 1 ({fix}): the guard refused; "
            f"Test fix 3 ({test_fix}): fixed by finding 1",
            "2 unit(s) closed without a fix",
        ),
    )


def test_a_commit_of_a_unit_no_index_of_the_round_lists_is_left_out(repo: Path) -> None:
    _land(repo, {_FIX_PLAN[2]: _index("1")})
    for subject, record in (
        ("fix: User review finding 4 — Fix a", "mark Finding 4 done — i.md"),
        ("fix: Test fix 1 — Fix b", "record disposition of Finding 1 — refused"),
    ):
        _land(repo, {"src/a.py": subject}, f"{subject}\n\n{record}")
    assert _derive(repo) == ()


def test_the_task_runs_and_round_1s_units_yield_no_entry_in_round_2(branch: Path) -> None:
    repo = branch
    _land(repo, {_TASK_GATE_PLAN.format(j=j): _index("1") for j in (1, 2, 3)})
    _land_reviews(repo, _TASK_GATE_REVIEWS, {0: FAIL_BODY, 1: FAIL_BODY, 2: FAIL_BODY})
    _land(repo, {"src/t1.py": "x\n"}, "fix: Test fix 1 — Fix t\n\nmark Finding 1 done — t.md")
    _land(
        repo,
        {"src/t2.py": "x\n"},
        "fix: Test fix 1 — Fix u\n\nrecord disposition of Finding 1 — no",
    )
    _open(repo, 1)
    _land(repo, {_FIX_PLAN[1]: _index("1", "2")})
    _land(repo, {_GATE_PLAN.format(n=1, j=j): _index("1") for j in (1, 2, 3)})
    _land_reviews(repo, _ITEM.format(k="1"), {0: FAIL_BODY, 1: FAIL_BODY, 2: FAIL_BODY})
    _land_reviews(repo, _PARITY_GATE.format(n=1), {0: PASS_BODY, 1: PASS_BODY, 2: PASS_BODY})
    done = _land(
        repo,
        {"state/notes_1.md": "x\n"},
        "fix: User review finding 1 — Fix a\n\nmark Finding 1 done — i.md",
    )
    disposed = _land(
        repo,
        {"state/notes_2.md": "x\n"},
        "fix: User review finding 2 — Fix b\n\nrecord disposition of Finding 2 — refused",
    )
    passing = _land(
        repo,
        {"state/notes_3.md": "x\n"},
        "fix: Test fix 1 — Fix c\n\nmark Finding 1 already passing — fixed earlier",
    )
    _open(repo, 2)
    _land(repo, {_FIX_PLAN[2]: _index("1", "2"), _GATE_PLAN.format(n=2, j=1): _index("1")})
    assert _derive(repo, 2) == ()
    assert _derive(repo, 1) == (
        ClosingEntry(
            "optimization",
            "A unit needed three or more review rounds",
            "the fix plan: 3 rounds; Finding 1 of the fix plan: 3 rounds; "
            "the round's Run gates: 3 rounds",
            "3 unit(s) with three or more rounds",
        ),
        ClosingEntry(
            "optimization",
            "A phase or reviewer changed nothing",
            "the fix plan's business parity review; the fixes",
            "2 phase(s) or reviewer(s) that changed nothing",
        ),
        ClosingEntry(
            "optimization",
            "A unit's commit changed only its index",
            f"User review finding 1 ({done}): i.md",
            "1 commit(s) with no work file",
        ),
        ClosingEntry(
            "agent-contract",
            "A unit was closed without a fix",
            f"User review finding 2 ({disposed}): refused; Test fix 1 ({passing}): fixed earlier",
            "2 unit(s) closed without a fix",
        ),
    )


def test_round_1s_passing_layer_review_in_the_shared_item_folder_is_not_round_2s(
    branch: Path,
) -> None:
    _open(branch, 1)
    _land(branch, {_FIX_PLAN[1]: _index("1")})
    _land_reviews(branch, _ITEM.format(k="1"), {0: PASS_BODY, 1: PASS_BODY})
    _open(branch, 2)
    _land(branch, {_FIX_PLAN[2]: _index("1")})
    assert _derive(branch, 2) == ()
    assert _derive(branch, 1) == (_no_change("the fixes' layer review"),)


@pytest.mark.parametrize(
    ("index", "label"),
    [
        (
            f"# Index\n\n{_HEADING}\n\n1. [ ] **Finding 1** — Fix the button _(layer: cli)_\n"
            "2. [x] **Finding 2** — Fix the label\n",
            "# User-review fix round 2 — Fix the button; Fix the label",
        ),
        (f"# Index\n\n{_HEADING}\n", "# User-review fix round 2"),
        ("# Index\n", "# User-review fix round 2"),
        (None, "# User-review fix round 2"),
    ],
)
def test_the_round_label_carries_the_fix_plans_titles(
    repo: Path, index: str | None, label: str
) -> None:
    if index is not None:
        _land(repo, {_FIX_PLAN[2]: index})
    assert round_closing_label(repo, "state", "feat_x", 2) == label


def test_a_round_no_commit_opened_logs_each_condition_that_reads_its_commits(
    branch: Path,
) -> None:
    _open(branch, 1)
    _land(branch, {_FIX_PLAN[2]: _index("1")})
    _land_reviews(branch, _PARITY_GATE.format(n=2), {0: PASS_BODY, 1: PASS_BODY, 2: PASS_BODY})
    _land(
        branch,
        {"src/a.py": "x\n"},
        "fix: User review finding 1 — Fix a\n\nmark Finding 1 done — i.md",
    )
    lines: list[str] = []
    assert round_closing_entries(branch, "state", "feat_x", 2, lines.append) == ()
    cause = "no commit in dev..HEAD changes 'state/user_reviews/feat_x_review_2.md'"
    assert lines == [
        f"D: closing observation 'A unit needed three or more review rounds' not derived: {cause}",
        f"D: closing observation 'A phase or reviewer changed nothing' not derived: {cause}",
        f"D: closing observation 'A unit's commit changed only its index' not derived: {cause}",
        f"D: closing observation 'A unit was closed without a fix' not derived: {cause}",
    ]


def test_the_fix_plan_gate_folders_are_the_fix_planning_graphs() -> None:
    bound = bind_review_round(load_graph_file(_GRAPH), 2)
    folders = {
        node.findings_folder
        for node in bound.nodes.values()
        if isinstance(node, DispatchNode) and node.findings_folder is not None
    }
    expected = {
        "{state_dir}/business_parity_user_review_reviews/{branch}/user_review_2/",
        "{state_dir}/architecture_user_review_reviews/{branch}/user_review_2/",
    }
    assert folders == expected
    assert {
        template.replace("{review_round}", "2") for template in _FIX_PLAN_GATE_FOLDERS.values()
    } == expected
