"""Derives the closing step's observations from a branch's committed files and unit commits.

The rule: `closing_entries` returns one `ClosingEntry` per condition that occurred, in the order
below, and none for one that did not. Each problem is fixed text, never a count or a unit, because
`Observations.add_once` skips an entry by its heading.
- `ROUNDS_PROBLEM`: a unit with `ROUNDS_THRESHOLD` or more rounds. The plan's rounds are the
  distinct numbers over its three gates' folders together; the UI-test plan's, a review's and a
  test fix plan's are the review files that carry a Must Fix; the Run gates phase's are its test
  fix plan indices, one per failed round.
- `NO_CHANGE_PROBLEM`: a review whose index lists no readiness entry, or whose findings' commits
  hold no path outside the state directory; a meta-review with no Must Fix; a plan review with no
  `FAIL`. One that left no committed file did not run and is never listed.
- `INDEX_ONLY_PROBLEM` and `NO_FIX_PROBLEM`: the commits whose body records a staged set, and those
  whose body records a cause. Only a unit listed in one of this run's indices counts.

Only a file `HEAD` holds counts: an untracked one, test fix plan indices included, is never read.
Each condition is derived on its own. A `RecordError` or an `OSError` in one is one `log` line and
no entry, and the others still run.

`unfixed_finding_entries` returns one entry per commit that closed a finding of the task run's
interactive tests without a fix, `already passing` ones left out. Its heading,
`UNFIXED_FINDING_HEADING`, names the finding and the commit, exactly as a session's own note does,
so `add_once` keeps the note. Only a commit that changes the merged index of one of this run's
failed rounds counts: another review's commit can carry the same label. What cannot be read is one
`log` line and no entry.

Deliberately not covered:
- Writing the entries: `host/observations.py` → `add_once`, called by the closing step.
- Work redone after a resume and stale conventions documents, recorded when they happen.
- A committed file's uncommitted edit: the working file is the one read.
- A review that lists findings none of which has a commit: nothing shows what it changed.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.entry_loop import loop_path
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY
from devscene_flow_host.host.loop_rows import (
    ARCHITECTURE_REVIEW_FLOW,
    BRANCH_REVIEW_FLOW,
    IMPLEMENTATION_FLOW,
    LOOP_ROWS,
    PARITY_REVIEW_FLOW,
    SKEPTIC_REVIEW_FLOW,
)
from devscene_flow_host.records.branch_artifacts import (
    ARCHITECTURE_PLAN_REVIEWS,
    PARITY_PLAN_REVIEWS,
    TASK_PLAN_REVIEWS,
    UI_TEST_PLAN_REVIEWS,
)
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_files
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.round_files import (
    fail_verdict_count,
    must_fix_count,
    review_numbers,
)
from devscene_flow_host.records.test_fix_plans import (
    FixPlanIndex,
    list_fix_plan_indices,
    test_fix_review_folder,
)
from devscene_flow_host.records.text import one_line
from devscene_flow_host.records.ui_test_rounds import merged_index_path, read_test_round
from devscene_flow_host.records.unit_commits import (
    ARCHITECTURE_FINDING_LABEL,
    CODE_FINDING_LABEL,
    PARITY_FINDING_LABEL,
    SKEPTIC_FINDING_LABEL,
    TASK_LABEL,
    TEST_FIX_LABEL,
    UnitCommit,
    qa_fix_commits,
    read_branch_commits,
    read_unit_commits,
)

ROUNDS_PROBLEM: Final = "A unit needed three or more review rounds"
NO_CHANGE_PROBLEM: Final = "A phase or reviewer changed nothing"
INDEX_ONLY_PROBLEM: Final = "A unit's commit changed only its index"
NO_FIX_PROBLEM: Final = "A unit was closed without a fix"
ROUNDS_THRESHOLD: Final = 3
NOT_DERIVED_LINE: Final = "D: closing observation '{problem}' not derived: {cause}"
UNFIXED_FINDING_HEADING: Final = "{label} was closed without a fix ({sha})"
UNFIXED_FINDING_EVIDENCE: Final = "{sha}: {label}; the cause recorded on the commit: {cause}"
UNFIXED_FINDING_COST: Final = "one finding closed without a fix"
# What `NOT_DERIVED_LINE` names in place of a heading, which only a commit gives.
UNFIXED_FINDINGS_PROBLEM: Final = "A QA finding was closed without a fix"

# The gates of the plan's round, which share its round numbers.
_PLAN_ROUND_FOLDERS: Final[Mapping[str, str]] = MappingProxyType(
    {
        "the plan's business parity review": PARITY_PLAN_REVIEWS,
        "the plan's architecture review": ARCHITECTURE_PLAN_REVIEWS,
        "the plan review": TASK_PLAN_REVIEWS,
    }
)
# Each plan reviewer's name in an evidence line, with its folder's `loop_path` template.
PLAN_REVIEW_FOLDERS: Final[Mapping[str, str]] = MappingProxyType(
    {**_PLAN_ROUND_FOLDERS, "the UI-test plan review": UI_TEST_PLAN_REVIEWS}
)
# The words each row's unit commits open their label with.
_LABEL_WORDS: Final[Mapping[str, str]] = MappingProxyType(
    {
        IMPLEMENTATION_FLOW: TASK_LABEL,
        PARITY_REVIEW_FLOW: PARITY_FINDING_LABEL,
        ARCHITECTURE_REVIEW_FLOW: ARCHITECTURE_FINDING_LABEL,
        BRANCH_REVIEW_FLOW: CODE_FINDING_LABEL,
        SKEPTIC_REVIEW_FLOW: SKEPTIC_FINDING_LABEL,
    }
)


@dataclass(frozen=True)
class ClosingEntry:
    category: str
    problem: str
    evidence: str
    cost: str


def closing_entries(
    repo_root: Path, state_dir: str, branch: str, log: Callable[[str], None]
) -> tuple[ClosingEntry, ...]:
    run = _Run(repo_root, state_dir, branch)
    conditions: tuple[tuple[str, Callable[[_Run], ClosingEntry | None]], ...] = (
        (ROUNDS_PROBLEM, _review_rounds),
        (NO_CHANGE_PROBLEM, _no_change),
        (INDEX_ONLY_PROBLEM, _index_only),
        (NO_FIX_PROBLEM, _no_fix),
    )
    entries: list[ClosingEntry] = []
    for problem, derive in conditions:
        try:
            entry = derive(run)
        except (RecordError, OSError) as error:
            log(NOT_DERIVED_LINE.format(problem=problem, cause=one_line(str(error))))
            continue
        if entry is not None:
            entries.append(entry)
    return tuple(entries)


def unfixed_finding_entries(
    repo_root: Path, state_dir: str, branch: str, log: Callable[[str], None]
) -> tuple[ClosingEntry, ...]:
    try:
        failed = read_test_round(repo_root, state_dir, branch).failed
        if not failed:
            return ()
        indices = {merged_index_path(state_dir, branch, number) for number in range(1, failed + 1)}
        commits = read_branch_commits(repo_root, read_config(repo_root).default_branch).commits
    except (RecordError, OSError) as error:
        cause = one_line(str(error))
        log(NOT_DERIVED_LINE.format(problem=UNFIXED_FINDINGS_PROBLEM, cause=cause))
        return ()
    return tuple(
        ClosingEntry(
            "agent-contract",
            UNFIXED_FINDING_HEADING.format(label=commit.label, sha=commit.sha),
            UNFIXED_FINDING_EVIDENCE.format(
                sha=commit.sha, label=commit.label, cause=commit.disposition
            ),
            UNFIXED_FINDING_COST,
        )
        for commit in qa_fix_commits(commits)
        if commit.disposition is not None
        and not commit.already_passing
        and not indices.isdisjoint(commit.paths)
    )


@dataclass(frozen=True)
class _Run:
    repo_root: Path
    state_dir: str
    branch: str

    def path(self, template: str) -> str:
        return loop_path(template, state_dir=self.state_dir, branch=self.branch)

    def files(self, rel: str) -> list[Path]:
        return [self.repo_root / name for name in committed_files(self.repo_root, rel)]

    def labels(self, index: str, words: str) -> frozenset[str] | None:
        """The commit labels of the units `index` lists, `None` when `HEAD` does not hold it."""
        if not self.files(index):
            return None
        entries = read_readiness(self.repo_root / index)
        return frozenset(f"{words} {entry.id}" for entry in entries)

    def fix_plans(self) -> list[FixPlanIndex]:
        listed = list_fix_plan_indices(self.repo_root, self.state_dir, self.branch, TASK_GATE_KEY)
        return [index for index in listed if self.files(index.rel)]

    def commits(self) -> tuple[UnitCommit, ...]:
        return read_unit_commits(self.repo_root, read_config(self.repo_root).default_branch)


def _review_rounds(run: _Run) -> ClosingEntry | None:
    plan_files = [
        path for folder in _PLAN_ROUND_FOLDERS.values() for path in run.files(run.path(folder))
    ]
    rounds = [
        ("the plan", len(review_numbers(plan_files))),
        ("the UI-test plan", must_fix_count(run.files(run.path(UI_TEST_PLAN_REVIEWS)))),
    ]
    for row in LOOP_ROWS.values():
        if row.generator is not None and row.generator.meta is not None:
            files = run.files(run.path(row.generator.meta.folder))
            rounds.append((row.generator.label, must_fix_count(files)))
    fix_plans = run.fix_plans()
    for index in fix_plans:
        folder = test_fix_review_folder(run.state_dir, run.branch, TASK_GATE_KEY, index.number)
        name = f"the test fix plan of gate round {index.number}"
        rounds.append((name, must_fix_count(run.files(folder))))
    rounds.append(("the Run gates phase", len(fix_plans)))
    reached = [f"{name}: {count} rounds" for name, count in rounds if count >= ROUNDS_THRESHOLD]
    return closing_entry(
        "optimization", ROUNDS_PROBLEM, reached, "unit(s) with three or more rounds"
    )


def _no_change(run: _Run) -> ClosingEntry | None:
    names: list[str] = []
    for name, folder in PLAN_REVIEW_FOLDERS.items():
        files = run.files(run.path(folder))
        if review_numbers(files) and fail_verdict_count(files) == 0:
            names.append(name)
    commits = run.commits()
    for flow, row in LOOP_ROWS.items():
        if row.generator is None:
            continue
        labels = run.labels(run.path(row.index), _LABEL_WORDS[flow])
        if labels is not None and _changed_nothing(run, labels, commits):
            names.append(row.generator.label)
        if row.generator.meta is not None:
            files = run.files(run.path(row.generator.meta.folder))
            if review_numbers(files) and must_fix_count(files) == 0:
                names.append(f"the meta-review of {row.generator.label}")
    return closing_entry(
        "optimization", NO_CHANGE_PROBLEM, names, "phase(s) or reviewer(s) that changed nothing"
    )


def _changed_nothing(run: _Run, labels: frozenset[str], commits: Sequence[UnitCommit]) -> bool:
    if not labels:
        return True
    own = [commit for commit in commits if commit.label in labels]
    inside = f"{run.state_dir}/"
    return bool(own) and all(path.startswith(inside) for commit in own for path in commit.paths)


def _index_only(run: _Run) -> ClosingEntry | None:
    recorded = [
        f"{commit.label} ({commit.sha}): {commit.index_only}"
        for commit in _own_commits(run)
        if commit.index_only is not None
    ]
    return closing_entry(
        "optimization", INDEX_ONLY_PROBLEM, recorded, "commit(s) with no work file"
    )


def _no_fix(run: _Run) -> ClosingEntry | None:
    recorded = [
        f"{commit.label} ({commit.sha}): {commit.disposition}"
        for commit in _own_commits(run)
        if commit.disposition is not None
    ]
    return closing_entry("agent-contract", NO_FIX_PROBLEM, recorded, "unit(s) closed without a fix")


def _own_commits(run: _Run) -> list[UnitCommit]:
    """The commits of the units this run's own indices list."""
    indices = [(run.path(row.index), _LABEL_WORDS[flow]) for flow, row in LOOP_ROWS.items()]
    indices += [(index.rel, TEST_FIX_LABEL) for index in run.fix_plans()]
    labels = {label for index, words in indices for label in run.labels(index, words) or ()}
    return [commit for commit in run.commits() if commit.label in labels]


def closing_entry(
    category: str, problem: str, items: Sequence[str], counted: str
) -> ClosingEntry | None:
    if not items:
        return None
    return ClosingEntry(category, problem, "; ".join(items), f"{len(items)} {counted}")
