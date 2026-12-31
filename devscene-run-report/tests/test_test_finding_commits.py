"""The rule this file exists to enforce: `finding_commits` keeps the `QA finding` commits that
change one of the merged indices it is given, in commit order, and `fixed_findings` counts each
finding of each index once, only where a commit fixed it — never one closed without a fix, found
already passing, or closed by a commit that held no work file.

Every commit is a literal `BranchCommit` with the body record
`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_body_record` writes; every expected value is a
literal written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- Reading the commits from `git`, which is `devscene_flow_host.records.unit_commits`'s own suite's.
"""

from typing import Final

from devscene_flow_host.records.unit_commits import BranchCommit

from devscene_run_report.records.test_finding_commits import finding_commits, fixed_findings

_FIRST: Final = "state/qa_reviews/feat_x_qa_review/qa_review_0.md"
_SECOND: Final = "state/qa_reviews/feat_x_qa_review_2/qa_review_0.md"
_INDICES: Final = (_FIRST, _SECOND)


def _finding(sha: str, number: int, index: str, record: str = "") -> BranchCommit:
    return BranchCommit(
        sha=sha,
        subject=f"fix: QA finding {number} — a title",
        body=record,
        paths=("src/a.py", index),
    )


def test_only_a_finding_the_run_fixed_is_counted() -> None:
    commits = (
        _finding("a1", 1, _FIRST),
        _finding("a2", 2, _FIRST, "record disposition of Finding 2 — guard refused"),
        _finding("a3", 3, _FIRST, "mark Finding 3 done — index"),
        _finding("a4", 4, _FIRST, "mark Finding 4 already passing — fixed by 1"),
    )
    assert fixed_findings(commits, _INDICES) == 1
    kept = finding_commits(commits, _INDICES)
    assert [(c.label, c.disposition, c.index_only, c.already_passing) for c in kept] == [
        ("QA finding 1", None, None, False),
        ("QA finding 2", "guard refused", None, False),
        ("QA finding 3", None, "index", False),
        ("QA finding 4", "fixed by 1", None, True),
    ]


def test_one_number_in_two_rounds_is_two_findings() -> None:
    commits = (_finding("a1", 1, _FIRST), _finding("a2", 1, _SECOND))
    assert fixed_findings(commits, _INDICES) == 2
    assert fixed_findings(commits, (_SECOND,)) == 1


def test_a_finding_committed_twice_is_counted_once() -> None:
    commits = (_finding("a1", 1, _FIRST), _finding("a2", 1, _FIRST))
    assert fixed_findings(commits, _INDICES) == 1
    assert [c.sha for c in finding_commits(commits, _INDICES)] == ["a1", "a2"]


def test_a_finding_commit_that_changes_no_given_index_is_left_out() -> None:
    commits = (_finding("a1", 1, "state/qa_reviews/feat_x_qa_review_3/qa_review_0.md"),)
    assert finding_commits(commits, _INDICES) == ()
    assert fixed_findings(commits, _INDICES) == 0


def test_another_units_commit_that_changes_an_index_is_left_out() -> None:
    commits = (
        BranchCommit(sha="a1", subject="fix: Test fix 1 — a", body="", paths=(_FIRST,)),
        BranchCommit(sha="a2", subject="chore: add index", body="", paths=(_FIRST,)),
    )
    assert finding_commits(commits, _INDICES) == ()
    assert fixed_findings(commits, _INDICES) == 0
