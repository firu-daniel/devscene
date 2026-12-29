"""The rule this file exists to enforce: `closing_entries` returns one entry per counted condition
that occurred on the branch and none for one that did not, reads only files `HEAD` holds, and
derives each condition on its own, so one that cannot be read is one log line.
`unfixed_finding_entries` returns one entry per commit that closed a finding of this run's failed
test rounds without a fix, headed by the finding and the commit, and none for an `already passing`
one or for a commit of another review's index; what cannot be read is one log line.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test. A short sha is read back from the planted repository
through `git rev-parse --short`. One case reads the shipped planning graph as read-only input.

Deliberately not covered:
- An `OSError` while reading a committed file: no portable way to plant one under `tmp_path`.
"""

import json
import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.closing_observations import (
    PLAN_REVIEW_FOLDERS,
    ClosingEntry,
    closing_entries,
    unfixed_finding_entries,
)
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git, plant_review

_GRAPH: Final = (
    Path(__file__).resolve().parents[2] / "cli/templates/scripts/flows/task_plan_writing.graph.json"
)
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_STORY: Final = "state/story_plans/feat_x_story_plan.md"
_PARITY: Final = "state/business_parity_branch_reviews/feat_x_parity_review.md"
_ARCH: Final = "state/architecture_branch_reviews/feat_x_arch_review.md"
_CODE: Final = "state/code_reviews/feat_x_code_review.md"
_SKEPTIC: Final = "state/skeptic_reviews/feat_x_skeptic_review.md"
_GATE_PLAN: Final = "state/test_fix_plans/feat_x_task_round_{j}.md"
_QA_1: Final = "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
_QA_2: Final = "state/qa_reviews/feat_x_qa_review_2/qa_review_0.md"
_REVIEW_QA: Final = "state/qa_reviews/feat_x_user_review_qa_review/qa_review_0.md"

_PARITY_ROUNDS: Final = "state/business_parity_reviews/feat_x"
_ARCH_ROUNDS: Final = "state/architecture_reviews/feat_x"
_PLAN_ROUNDS: Final = "state/task_plan_reviews/feat_x"
_UI_ROUNDS: Final = "state/ui_test_plan_reviews/feat_x"
_CODE_META: Final = "state/review_plan_reviews/feat_x"
_SKEPTIC_META: Final = "state/skeptic_review_plan_reviews/feat_x"
_FIX_PLAN_ROUNDS: Final = "state/test_fix_plan_reviews/feat_x_task_round_1"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "dev")
    _land(tmp_path, {"devscene.config.json": '{"defaultBranch": "dev", "stateDir": "state"}\n'})
    git(tmp_path, "checkout", "-q", "-b", "feat_x")
    return tmp_path


def _land(root: Path, files: dict[str, str], message: str = "chore: Plant") -> str:
    """Commits the files and returns the commit's short sha."""
    paths = []
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        paths.append(path)
    commit(root, paths, message)
    return git(root, "rev-parse", "--short", "HEAD").strip()


def _land_reviews(root: Path, folder: str, *bodies: str) -> None:
    paths = [plant_review(root / folder, n, body) for n, body in enumerate(bodies)]
    commit(root, paths, "chore: Plant reviews")


def _index(word: str = "Finding", *ids: str) -> str:
    entries = "".join(f"{n}. [x] **{word} {k}** — Fix it\n" for n, k in enumerate(ids, start=1))
    return f"# Index\n\n{_HEADING}\n\n{entries}"


def _derive(root: Path) -> tuple[ClosingEntry, ...]:
    """The entries of a tree whose every condition can be read."""
    lines: list[str] = []
    entries = closing_entries(root, "state", "feat_x", lines.append)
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


def test_a_branch_with_nothing_to_report_has_no_entry(repo: Path) -> None:
    assert _derive(repo) == ()


def test_a_plan_round_its_gates_share_counts_once(repo: Path) -> None:
    _land_reviews(repo, _ARCH_ROUNDS, FAIL_BODY, PASS_BODY)
    _land_reviews(repo, _PLAN_ROUNDS, PASS_BODY, FAIL_BODY)
    assert _derive(repo) == ()
    _land_reviews(repo, _PARITY_ROUNDS, FAIL_BODY, PASS_BODY, PASS_BODY)
    assert _derive(repo) == (_rounds("the plan: 3 rounds"),)


@pytest.mark.parametrize(
    ("folder", "unit"),
    [
        (_UI_ROUNDS, "the UI-test plan"),
        (_CODE_META, "the code review"),
        (_SKEPTIC_META, "the skeptic review"),
        (_FIX_PLAN_ROUNDS, "the test fix plan of gate round 1"),
    ],
)
def test_three_reviews_with_a_must_fix_are_three_rounds(repo: Path, folder: str, unit: str) -> None:
    _land(repo, {_GATE_PLAN.format(j=1): _index("Finding", "1")})
    _land_reviews(repo, folder, FAIL_BODY, FAIL_BODY, PASS_BODY)
    assert _derive(repo) == ()
    _land_reviews(repo, folder, FAIL_BODY, FAIL_BODY, FAIL_BODY)
    assert _derive(repo) == (_rounds(f"{unit}: 3 rounds"),)


def test_an_untracked_third_failing_review_is_no_round(repo: Path) -> None:
    _land_reviews(repo, _CODE_META, FAIL_BODY, FAIL_BODY)
    plant_review(repo / _CODE_META, 2, FAIL_BODY)
    assert _derive(repo) == ()


def test_each_committed_test_fix_plan_is_one_failed_gate_round(repo: Path) -> None:
    _land(repo, {_GATE_PLAN.format(j=j): _index("Finding", "1") for j in (1, 2)})
    third = _GATE_PLAN.format(j=3)
    (repo / third).write_text(_index("Finding", "1"), encoding="utf-8")
    assert _derive(repo) == ()
    commit(repo, [repo / third], "chore: Plant")
    assert _derive(repo) == (_rounds("the Run gates phase: 3 rounds"),)


def test_every_unit_past_the_threshold_is_in_one_entry(repo: Path) -> None:
    _land_reviews(repo, _UI_ROUNDS, *[FAIL_BODY] * 4)
    _land_reviews(repo, _CODE_META, *[FAIL_BODY] * 3)
    assert _derive(repo) == (
        ClosingEntry(
            "optimization",
            "A unit needed three or more review rounds",
            "the UI-test plan: 4 rounds; the code review: 3 rounds",
            "2 unit(s) with three or more rounds",
        ),
    )


@pytest.mark.parametrize(
    ("index", "words", "name"),
    [
        (_PARITY, "Parity review finding", "the parity review"),
        (_ARCH, "Architecture review finding", "the architecture review"),
        (_CODE, "Code review finding", "the code review"),
        (_SKEPTIC, "Skeptic review finding", "the skeptic review"),
    ],
)
def test_a_review_that_led_to_no_change_is_listed(
    repo: Path, index: str, words: str, name: str
) -> None:
    _land(repo, {index: _index()})
    assert _derive(repo) == (_no_change(name),)
    _land(repo, {index: _index("Finding", "1", "2")})
    assert _derive(repo) == ()
    _land(repo, {"state/notes_1.md": "x\n"}, f"fix: {words} 1 — Fix a")
    assert _derive(repo) == (_no_change(name),)
    # A sibling of the state directory that shares its first letters is outside it.
    _land(repo, {"state_machine.py": "x\n"}, f"fix: {words} 2 — Fix b")
    assert _derive(repo) == ()


def test_another_reviews_commit_is_not_a_change_of_this_one(repo: Path) -> None:
    _land(repo, {_CODE: _index("Finding", "1"), _SKEPTIC: _index("Finding", "1")})
    _land(repo, {"state/notes.md": "x\n"}, "fix: Code review finding 1 — Fix a")
    _land(repo, {"src/a.py": "x\n"}, "fix: Skeptic review finding 1 — Fix b")
    assert _derive(repo) == (_no_change("the code review"),)


@pytest.mark.parametrize(
    ("folder", "name"),
    [
        (_CODE_META, "the meta-review of the code review"),
        (_SKEPTIC_META, "the meta-review of the skeptic review"),
        (_PARITY_ROUNDS, "the plan's business parity review"),
        (_ARCH_ROUNDS, "the plan's architecture review"),
        (_PLAN_ROUNDS, "the plan review"),
        (_UI_ROUNDS, "the UI-test plan review"),
    ],
)
def test_a_reviewer_whose_committed_reviews_all_pass_is_listed(
    repo: Path, folder: str, name: str
) -> None:
    _land_reviews(repo, folder, PASS_BODY, PASS_BODY)
    plant_review(repo / folder, 2, FAIL_BODY)
    assert _derive(repo) == (_no_change(name),)
    commit(repo, [repo / folder / "review_2.md"], "chore: Plant")
    assert _derive(repo) == (
        (_rounds("the plan: 3 rounds"),)
        if folder in (_PARITY_ROUNDS, _ARCH_ROUNDS, _PLAN_ROUNDS)
        else ()
    )


def test_a_reviewer_with_no_committed_file_did_not_run(repo: Path) -> None:
    plant_review(repo / _PLAN_ROUNDS, 0, PASS_BODY)
    plant_review(repo / _CODE_META, 0, PASS_BODY)
    index = repo / _CODE
    index.parent.mkdir(parents=True)
    index.write_text(_index(), encoding="utf-8")
    assert _derive(repo) == ()


def test_the_commits_that_changed_only_their_index_are_listed(repo: Path) -> None:
    _land(repo, {_STORY: _index("Task", "1", "2"), _GATE_PLAN.format(j=1): _index("Finding", "3")})
    _land(repo, {"src/a.py": "x\n"}, "feat: Task 1 — Add x")
    assert _derive(repo) == ()
    task = _land(
        repo, {"state/a.md": "x\n"}, f"feat: Task 2 — Add y\n\nmark Task 2 done — {_STORY}"
    )
    fix = _land(
        repo, {"state/b.md": "x\n"}, "fix: Test fix 3 — Fix z\n\nmark Finding 3 done — i.md, f.md"
    )
    assert _derive(repo) == (
        ClosingEntry(
            "optimization",
            "A unit's commit changed only its index",
            f"Task 2 ({task}): state/story_plans/feat_x_story_plan.md; "
            f"Test fix 3 ({fix}): i.md, f.md",
            "2 commit(s) with no work file",
        ),
    )


def test_the_units_closed_without_a_fix_are_listed(repo: Path) -> None:
    _land(repo, {_STORY: _index("Task", "1"), _GATE_PLAN.format(j=1): _index("Finding", "3")})
    task = _land(
        repo,
        {"state/a.md": "x\n"},
        "feat: Task 1 — Add x\n\nrecord disposition of Task 1 — the guard refused the write",
    )
    fix = _land(
        repo,
        {"state/b.md": "x\n"},
        "fix: Test fix 3 — Fix z\n\nmark Finding 3 already passing — fixed by finding 1",
    )
    assert _derive(repo) == (
        ClosingEntry(
            "agent-contract",
            "A unit was closed without a fix",
            f"Task 1 ({task}): the guard refused the write; Test fix 3 ({fix}): fixed by finding 1",
            "2 unit(s) closed without a fix",
        ),
    )


def test_a_commit_of_a_unit_no_index_names_is_left_out(repo: Path) -> None:
    _land(repo, {_STORY: _index("Task", "1"), _CODE: _index("Finding", "1")})
    _land(repo, {"src/a.py": "x\n"}, "fix: Code review finding 1 — Fix a")
    for subject, record in (
        ("feat: Task 7 — Add x", "mark Task 7 done — i.md"),
        ("feat: Task 8 — Add y", "record disposition of Task 8 — refused"),
        ("fix: Skeptic review finding 1 — Fix b", "mark Finding 1 done — i.md"),
    ):
        _land(repo, {"state/a.md": subject}, f"{subject}\n\n{record}")
    assert _derive(repo) == ()


def test_an_unreadable_index_leaves_the_other_conditions(repo: Path) -> None:
    _land(repo, {_CODE: "# Index\n"})
    _land_reviews(repo, _CODE_META, FAIL_BODY, FAIL_BODY, FAIL_BODY)
    lines: list[str] = []
    assert closing_entries(repo, "state", "feat_x", lines.append) == (
        _rounds("the code review: 3 rounds"),
    )
    cause = (
        f"{repo}/state/code_reviews/feat_x_code_review.md: "
        "no '## Phase 2 Readiness — Ordered Fix List' section"
    )
    assert lines == [
        f"D: closing observation 'A phase or reviewer changed nothing' not derived: {cause}",
        f"D: closing observation 'A unit's commit changed only its index' not derived: {cause}",
        f"D: closing observation 'A unit was closed without a fix' not derived: {cause}",
    ]


def test_four_conditions_come_in_one_order_and_twice_the_same(repo: Path) -> None:
    _land(repo, {_STORY: _index("Task", "1", "2"), _ARCH: _index()})
    _land_reviews(repo, _UI_ROUNDS, FAIL_BODY, FAIL_BODY, FAIL_BODY)
    _land(repo, {"state/a.md": "x\n"}, "feat: Task 1 — Add x\n\nrecord disposition of Task 1 — no")
    _land(repo, {"state/b.md": "x\n"}, "feat: Task 2 — Add y\n\nmark Task 2 done — i.md")
    first = _derive(repo)
    assert [entry.problem for entry in first] == [
        "A unit needed three or more review rounds",
        "A phase or reviewer changed nothing",
        "A unit's commit changed only its index",
        "A unit was closed without a fix",
    ]
    assert _derive(repo) == first


def _unfixed(root: Path) -> tuple[ClosingEntry, ...]:
    lines: list[str] = []
    entries = unfixed_finding_entries(root, "state", "feat_x", lines.append)
    assert lines == []
    return entries


def _close(root: Path, index: str, record: str, text: str) -> str:
    """Commits the closing of Finding 1 with `index` changed to `text`."""
    return _land(root, {index: text}, f"fix: QA finding 1 — Fix it\n\n{record}")


def test_each_rounds_finding_closed_without_a_fix_is_its_own_entry(repo: Path) -> None:
    _land(repo, {_QA_1: "open\n"})
    first = _close(repo, _QA_1, "record disposition of Finding 1 — refused", _index("Finding", "1"))
    _land(repo, {_QA_2: "open\n"})
    second = _close(repo, _QA_2, "record disposition of Finding 1 — no way", _index("Finding", "1"))
    assert _unfixed(repo) == (
        ClosingEntry(
            "agent-contract",
            f"QA finding 1 was closed without a fix ({first})",
            f"{first}: QA finding 1; the cause recorded on the commit: refused",
            "one finding closed without a fix",
        ),
        ClosingEntry(
            "agent-contract",
            f"QA finding 1 was closed without a fix ({second})",
            f"{second}: QA finding 1; the cause recorded on the commit: no way",
            "one finding closed without a fix",
        ),
    )


@pytest.mark.parametrize(
    ("index", "record"),
    [
        (_REVIEW_QA, "record disposition of Finding 1 — refused"),
        (_QA_1, "mark Finding 1 already passing — fixed earlier"),
        (_QA_1, "mark Finding 1 done — i.md"),
    ],
)
def test_a_commit_that_left_no_finding_of_this_run_unfixed_has_no_entry(
    repo: Path, index: str, record: str
) -> None:
    _land(repo, {_QA_1: _index("Finding", "1")})
    _close(repo, index, record, _index("Finding", "1", "2"))
    assert _unfixed(repo) == ()


def test_an_unreadable_round_is_one_line_and_no_entry(repo: Path) -> None:
    _land(repo, {_QA_1: "# Index\n"})
    lines: list[str] = []
    assert unfixed_finding_entries(repo, "state", "feat_x", lines.append) == ()
    (line,) = lines
    assert line.startswith(
        "D: closing observation 'A QA finding was closed without a fix' not derived: "
    )
    assert "no '## Phase 2 Readiness — Ordered Fix List' section" in line


def test_the_plan_review_folders_are_the_planning_graphs(repo: Path) -> None:
    nodes = json.loads(_GRAPH.read_text(encoding="utf-8"))["nodes"]
    folders = {node["findingsFolder"] for node in nodes.values() if "findingsFolder" in node}
    assert len(PLAN_REVIEW_FOLDERS) == 4
    assert set(PLAN_REVIEW_FOLDERS.values()) == folders
