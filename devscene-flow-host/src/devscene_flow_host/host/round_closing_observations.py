"""Derives a user-review round's closing observations, and the round's label, from the files `HEAD`
holds and the round's commits.

The rule: `round_closing_entries` returns one `ClosingEntry` per condition that occurred in round
`number`, in the order below, and none for one that did not, each problem's text and category
`host/closing_observations.py`'s. Only this round's units count.
- The round's commits are the branch's from the oldest one changing the round's review file
  (`records/unit_commits.py` → `commits_from`). A round file is a file `HEAD` holds whose path one
  of them changes and no earlier branch commit does. A round-numbered folder — the fix plan's two
  gate folders, a gate round's test fix plan reviews and its item folders — counts every file
  `HEAD` holds; the fixes' item folders, which every round shares, count round files only.
- `ROUNDS_PROBLEM`: a unit with `ROUNDS_THRESHOLD` or more rounds — the fix plan's distinct review
  numbers across its gate folders; a fix's, a test fix plan's or a test fix's review files carrying
  a Must Fix; the round's Run gates' tracked test fix plans, one per failed gate round; the
  round's interactive tests' failed rounds (`records/ui_test_rounds.py` →
  `failed_review_test_rounds`), never the session's note of them.
- `NO_CHANGE_PROBLEM`: a fix-plan gate with review files and no `FAIL`; a fix-plan index `HEAD`
  holds that lists no entry, or whose every entry has a `User review finding` commit in the round
  and those commits hold only paths under the state directory; a layer review with review files and
  no Must Fix. A review that left no committed file did not run and is never listed.
- `INDEX_ONLY_PROBLEM` and `NO_FIX_PROBLEM`: the round's unit commits of an entry of the fix-plan
  index or of one of the round's tracked test fix plans, whose body records a staged set, and those
  whose body records a cause.
- Each condition is derived on its own. A `RecordError` or an `OSError` in one, the round's review
  file changed by no commit included, is one `NOT_DERIVED_LINE` log line and no entry.
- `round_closing_label` is `ROUND_LABEL_PREFIX` and the number, then ` — ` and the fix-plan index's
  entry titles in index order joined by `; `, flattened to one line; the label alone when `HEAD`
  holds no index, it lists no entry, or it cannot be read.
- `round_closing_block` is both, as `Observations.users_edit` takes them. It never raises: any error
  while deriving them, one condition's included, makes it `None`.

The paths read are owned by `host/fix_item_row.py` (the fix-plan index and the fixes' item
folders), `host/fix_loop.py` → `review_gate_fix_row` (a gate round's item folders, keyed by an
entry's place in its index) and the fix-planning graph's `findingsFolder` lines (the two gate
folders).

Deliberately not covered:
- Reviewer overlap, a defect class repeated across units, and whether a later round's findings were
  new or raised again: the task prompt leaves them out.
- A review file an earlier round added and this round changed: it stays the earlier round's.
- A review file of a later round committed during this one: it counts as this round's.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.closing_observations import (
    INDEX_ONLY_PROBLEM,
    NO_CHANGE_PROBLEM,
    NO_FIX_PROBLEM,
    NOT_DERIVED_LINE,
    ROUNDS_PROBLEM,
    ROUNDS_THRESHOLD,
    ClosingEntry,
    closing_entry,
)
from devscene_flow_host.host.entry_loop import loop_path
from devscene_flow_host.host.fix_item_row import fix_item_row
from devscene_flow_host.host.fix_plan_graph import REVIEW_ROUND_PLACEHOLDER
from devscene_flow_host.host.observations import ROUND_LABEL_PREFIX
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_files
from devscene_flow_host.records.readiness import ReadinessEntry, read_committed_readiness
from devscene_flow_host.records.review_rounds import round_review_path
from devscene_flow_host.records.round_files import (
    fail_verdict_count,
    must_fix_count,
    review_numbers,
)
from devscene_flow_host.records.test_fix_plans import (
    FixPlanIndex,
    list_fix_plan_indices,
    review_gate_key,
    test_fix_findings_root,
    test_fix_review_folder,
)
from devscene_flow_host.records.text import one_line
from devscene_flow_host.records.ui_test_rounds import failed_review_test_rounds
from devscene_flow_host.records.unit_commits import (
    TEST_FIX_LABEL,
    USER_REVIEW_FINDING_LABEL,
    BranchCommit,
    UnitCommit,
    commits_from,
    read_branch_commits,
    round_unit_commits,
)

# The fix-planning graph's two gates, each with its `findingsFolder` template.
_FIX_PLAN_GATE_FOLDERS: Final[Mapping[str, str]] = MappingProxyType(
    {
        "the fix plan's business parity review": (
            "{state_dir}/business_parity_user_review_reviews/{branch}/user_review_"
            + REVIEW_ROUND_PLACEHOLDER
            + "/"
        ),
        "the fix plan's architecture review": (
            "{state_dir}/architecture_user_review_reviews/{branch}/user_review_"
            + REVIEW_ROUND_PLACEHOLDER
            + "/"
        ),
    }
)
_TITLE_SEPARATOR: Final = " — "


def round_closing_label(repo_root: Path, state_dir: str, branch: str, number: int) -> str:
    label = f"{ROUND_LABEL_PREFIX}{number}"
    index = loop_path(fix_item_row(number).index, state_dir=state_dir, branch=branch)
    try:
        entries = read_committed_readiness(repo_root, index)
    except (RecordError, OSError):
        return label
    if not entries:
        return label
    return one_line(label + _TITLE_SEPARATOR + "; ".join(entry.title for entry in entries))


def round_closing_entries(
    repo_root: Path, state_dir: str, branch: str, number: int, log: Callable[[str], None]
) -> tuple[ClosingEntry, ...]:
    scope = _Round(repo_root, state_dir, branch, number)
    conditions: tuple[tuple[str, Callable[[_Round], ClosingEntry | None]], ...] = (
        (ROUNDS_PROBLEM, _review_rounds),
        (NO_CHANGE_PROBLEM, _no_change),
        (INDEX_ONLY_PROBLEM, _index_only),
        (NO_FIX_PROBLEM, _no_fix),
    )
    entries: list[ClosingEntry] = []
    for problem, derive in conditions:
        try:
            entry = derive(scope)
        except (RecordError, OSError) as error:
            log(NOT_DERIVED_LINE.format(problem=problem, cause=one_line(str(error))))
            continue
        if entry is not None:
            entries.append(entry)
    return tuple(entries)


def round_closing_block(
    repo_root: Path, state_dir: str, branch: str, number: int
) -> tuple[str, tuple[tuple[str, str, str, str], ...]] | None:
    """The round's label and its entries as `Observations.users_edit` takes them; `None` when one
    condition could not be derived."""
    not_derived: list[str] = []
    try:
        label = round_closing_label(repo_root, state_dir, branch, number)
        derived = round_closing_entries(repo_root, state_dir, branch, number, not_derived.append)
    except Exception:
        return None
    if not_derived:
        return None
    return label, tuple(
        (entry.category, entry.problem, entry.evidence, entry.cost) for entry in derived
    )


@dataclass(frozen=True)
class _Round:
    repo_root: Path
    state_dir: str
    branch: str
    number: int

    def path(self, template: str, *, k: str = "") -> str:
        bound = template.replace(REVIEW_ROUND_PLACEHOLDER, str(self.number))
        return loop_path(bound, state_dir=self.state_dir, branch=self.branch, k=k)

    def files(self, rel: str) -> list[Path]:
        return [self.repo_root / name for name in committed_files(self.repo_root, rel)]

    def round_files(self, rel: str) -> list[Path]:
        own, earlier = self._split()
        before = {path for commit in earlier for path in commit.paths}
        added = {path for commit in own for path in commit.paths} - before
        names = committed_files(self.repo_root, rel)
        return [self.repo_root / name for name in names if name in added]

    def unit_commits(self) -> tuple[UnitCommit, ...]:
        return round_unit_commits(self._split()[0])

    def fix_plan_index(self) -> str:
        return self.path(fix_item_row(self.number).index)

    def fix_plan(self) -> tuple[ReadinessEntry, ...] | None:
        """The fix-plan index's entries, `None` when `HEAD` does not hold it."""
        index = self.fix_plan_index()
        if not committed_files(self.repo_root, index):
            return None
        return read_committed_readiness(self.repo_root, index)

    def fix_item_folder(self, k: str) -> str:
        template = fix_item_row(self.number).findings_folder
        assert template is not None
        return self.path(template, k=k)

    def gate_key(self) -> str:
        return review_gate_key(self.number)

    def test_fix_plans(self) -> list[FixPlanIndex]:
        listed = list_fix_plan_indices(self.repo_root, self.state_dir, self.branch, self.gate_key())
        return [index for index in listed if committed_files(self.repo_root, index.rel)]

    def test_fix_entries(self, index: FixPlanIndex) -> tuple[ReadinessEntry, ...]:
        return read_committed_readiness(self.repo_root, index.rel)

    def gate_review_folder(self, j: int) -> str:
        return test_fix_review_folder(self.state_dir, self.branch, self.gate_key(), j)

    def gate_item_folder(self, j: int, entry: ReadinessEntry) -> str:
        root = test_fix_findings_root(self.state_dir, self.branch, self.gate_key(), j)
        return f"{root}item_{entry.position}/"

    def _split(self) -> tuple[Sequence[BranchCommit], Sequence[BranchCommit]]:
        """The round's commits, and the branch's commits before them."""
        commits = read_branch_commits(self.repo_root, read_config(self.repo_root).default_branch)
        review = round_review_path(self.state_dir, self.branch, self.number)
        own = commits_from(commits, review)
        return own, commits.commits[: len(commits.commits) - len(own)]


def _review_rounds(scope: _Round) -> ClosingEntry | None:
    gate_files = [
        path
        for folder in _FIX_PLAN_GATE_FOLDERS.values()
        for path in scope.files(scope.path(folder))
    ]
    rounds = [("the fix plan", len(review_numbers(gate_files)))]
    for entry in scope.fix_plan() or ():
        files = scope.round_files(scope.fix_item_folder(entry.id))
        rounds.append((f"Finding {entry.id} of the fix plan", must_fix_count(files)))
    plans = scope.test_fix_plans()
    for index in plans:
        j = index.number
        reviews = scope.files(scope.gate_review_folder(j))
        rounds.append((f"the test fix plan of gate round {j}", must_fix_count(reviews)))
        for entry in scope.test_fix_entries(index):
            files = scope.files(scope.gate_item_folder(j, entry))
            rounds.append((f"Finding {entry.id} of gate round {j}", must_fix_count(files)))
    rounds.append(("the round's Run gates", len(plans)))
    failed_tests = failed_review_test_rounds(
        scope.repo_root, scope.state_dir, scope.branch, scope.number
    )
    rounds.append(("the round's interactive tests", failed_tests))
    reached = [f"{name}: {count} rounds" for name, count in rounds if count >= ROUNDS_THRESHOLD]
    return closing_entry(
        "optimization", ROUNDS_PROBLEM, reached, "unit(s) with three or more rounds"
    )


def _no_change(scope: _Round) -> ClosingEntry | None:
    names: list[str] = []
    for name, folder in _FIX_PLAN_GATE_FOLDERS.items():
        files = scope.files(scope.path(folder))
        if review_numbers(files) and fail_verdict_count(files) == 0:
            names.append(name)
    fixes = scope.fix_plan()
    if fixes is not None:
        if _fixes_changed_nothing(scope, fixes):
            names.append("the fixes")
        layer = [path for e in fixes for path in scope.round_files(scope.fix_item_folder(e.id))]
        if _passed(layer):
            names.append("the fixes' layer review")
    for index in scope.test_fix_plans():
        j = index.number
        if _passed(scope.files(scope.gate_review_folder(j))):
            names.append(f"the test fix plan review of gate round {j}")
        entries = scope.test_fix_entries(index)
        layer = [path for e in entries for path in scope.files(scope.gate_item_folder(j, e))]
        if _passed(layer):
            names.append(f"the test fixes' layer review of gate round {j}")
    return closing_entry(
        "optimization", NO_CHANGE_PROBLEM, names, "phase(s) or reviewer(s) that changed nothing"
    )


def _fixes_changed_nothing(scope: _Round, fixes: Sequence[ReadinessEntry]) -> bool:
    if not fixes:
        return True
    labels = {f"{USER_REVIEW_FINDING_LABEL} {entry.id}" for entry in fixes}
    own = [commit for commit in scope.unit_commits() if commit.label in labels]
    inside = f"{scope.state_dir}/"
    return {commit.label for commit in own} == labels and all(
        path.startswith(inside) for commit in own for path in commit.paths
    )


def _passed(files: Sequence[Path]) -> bool:
    """Whether the files hold a review and none of them carries a Must Fix."""
    return bool(review_numbers(files)) and must_fix_count(files) == 0


def _index_only(scope: _Round) -> ClosingEntry | None:
    recorded = [
        f"{commit.label} ({commit.sha}): {commit.index_only}"
        for commit in _own_commits(scope)
        if commit.index_only is not None
    ]
    return closing_entry(
        "optimization", INDEX_ONLY_PROBLEM, recorded, "commit(s) with no work file"
    )


def _no_fix(scope: _Round) -> ClosingEntry | None:
    recorded = [
        f"{commit.label} ({commit.sha}): {commit.disposition}"
        for commit in _own_commits(scope)
        if commit.disposition is not None
    ]
    return closing_entry("agent-contract", NO_FIX_PROBLEM, recorded, "unit(s) closed without a fix")


def _own_commits(scope: _Round) -> list[UnitCommit]:
    """The round's unit commits of the units its own indices list."""
    labels = {f"{USER_REVIEW_FINDING_LABEL} {entry.id}" for entry in scope.fix_plan() or ()}
    for index in scope.test_fix_plans():
        labels |= {f"{TEST_FIX_LABEL} {entry.id}" for entry in scope.test_fix_entries(index)}
    return [commit for commit in scope.unit_commits() if commit.label in labels]
