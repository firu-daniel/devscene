"""Reads what became of an interactive-test round's findings from the commits that closed them.

The rule: closing a finding makes one commit labelled `QA finding <K>` that changes the merged index
listing it, whatever became of the finding, so a tick in that index never says it was fixed. The
commit's body record does, as `devscene_flow_host.records.unit_commits` → `qa_fix_commits` reads it:
- `disposition` set and `already_passing` false: closed without a fix;
- `index_only` set: the commit held no work file, so the run changed nothing, which is what a
  finding the user changed by hand leaves;
- neither `disposition` nor `index_only`: the run fixed it.
The records' writer is `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_body_record`; no bash
reader of a finding's fate exists. A number repeats in every test round, so a finding is its label
together with the merged index its commit changes. It returns values and decides no wording.

Deliberately not covered:
- Which merged indices are a run's: the caller names them.
- Whether an index lists the finding a commit is labelled with.
"""

from collections.abc import Collection, Sequence

from devscene_flow_host.records.unit_commits import BranchCommit, UnitCommit, qa_fix_commits


def finding_commits(
    commits: Sequence[BranchCommit], indices: Collection[str]
) -> tuple[UnitCommit, ...]:
    """The finding commits that change one of `indices`, repo-relative paths, in commit order."""
    return tuple(
        commit
        for commit in qa_fix_commits(commits)
        if any(path in indices for path in commit.paths)
    )


def fixed_findings(commits: Sequence[BranchCommit], indices: Collection[str]) -> int:
    fixed = {
        (path, commit.label)
        for commit in finding_commits(commits, indices)
        if commit.disposition is None and commit.index_only is None
        for path in commit.paths
        if path in indices
    }
    return len(fixed)
