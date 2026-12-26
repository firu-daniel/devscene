"""The rule this file exists to enforce: `devscene-run-summary write-round <branch>` appends the
active user-review round's section once, below the earlier sections and holding none of their runs'
figures, survives an unreadable source other than the ledger, and lets no machine path into the
committed file; `put-back <branch>` leaves nothing modified or staged; and `write <branch>` still
writes the task run's section only.

Every case plants one branch with a task run and its section, round 1 and its section, then round 2,
whose records hold the same finding numbers and different figures. The summary is committed through
the shipped `cli/templates/scripts/commit-on-branch.sh` and its `lib/`, copied under the fixture's
`scriptsDir` so the fixture is the wrapper's main checkout. Every expected value is a literal
written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- Each fact form's wording: `tests/test_review_round_section.py`.
- How the readers read their sources: `tests/test_review_round_phases.py`,
  `tests/test_review_round_review.py` and `tests/test_review_round_scope.py`.
- Each state `put_back_summary` tells apart: `tests/test_put_back.py`.
- The wrapper's own stage sets and refusals: the `cli` suite's.
"""

import io
import json
import os
import shutil
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

from devscene_run_report.commands.run_summary import main
from repo_fixtures import git

_BRANCH: Final = "feat_x"
_STATE: Final = "harness-runs"
_SUMMARY: Final = f"{_STATE}/run_summaries/feat_x.md"
_LEDGER: Final = f"{_STATE}/flow_progress/feat_x_progress.md"
_PLAN: Final = f"{_STATE}/user_reviews/feat_x_fix_plan"
_GATES: Final = f"{_STATE}/test_fix_plans/feat_x"
_REVIEWS: Final = f"{_STATE}/user_review_fix_plan_point_reviews/feat_x_fix_plan"
_STATISTICS: Final = f"{_STATE}/branch_statistics/feat_x/statistics.md"
_OBSERVATIONS: Final = f"{_STATE}/improvement_observations/feat_x.md"
_DIGEST: Final = f"{_STATE}/clarification_digests/feat_x.md"
_ADDITIONS: Final = f"{_STATE}/dispatch_additions/feat_x.md"
_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_SUMMARY_SUBJECT: Final = "chore: Add run summary for feat_x"
_TEMPLATE_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_CONFIG: Final = {
    "version": 1,
    "defaultBranch": "main",
    "protectedBranches": ["main"],
    "stateDir": _STATE,
    "scriptsDir": "scripts",
    "githooksDir": "githooks",
    "layers": [{"name": "general", "path": ".", "conventions": "c.md"}],
}
_ROUND_IDS: Final = "R0 R1 R2 R3 RU R4 RG R5d R5s R5o R5c R5".split()
_ROUND_MARKS: Final[Mapping[str, str]] = {"RU": "-", "R4": "-", "R5d": "-", "R5": " "}
_USAGE_LINE: Final = (
    "run-summary: usage: devscene-run-summary write <branch> | write-round <branch> | "
    "write-docs <branch> | put-back <branch>\n"
)

_TASK_SECTION: Final = "# Run summary — feat_x\n\n## Task run\n\nThe task run's facts.\n"
_EARLIER: Final = f"{_TASK_SECTION}\n## User-review round 1\n\nRound 1's facts.\n"
_TASK_OBSERVATIONS: Final = "# Observations\n\n## One\n- **evidence:** a\n"
_ROUND_1_OBSERVATIONS: Final = f"{_TASK_OBSERVATIONS}\n## Two\n\n## Three\n\n## Four\n"
_ROUND_2_OBSERVATIONS: Final = f"{_ROUND_1_OBSERVATIONS}\n## Five\n\n## Six\n"
_TASK_DIGEST: Final = "# Digest\n\n## question_1\nq\n"
_ROUND_1_DIGEST: Final = f"{_TASK_DIGEST}\n## question_2\nq\n"
_ROUND_2_DIGEST: Final = (
    f"{_ROUND_1_DIGEST}\n## question_3\nq\n\n## question_4\nq\n\n## question_5\nq\n"
)
_TASK_ADDITIONS: Final = "## [A · Task 1] → layer-implementer\nx\n"
_ROUND_1_ADDITIONS: Final = f"{_TASK_ADDITIONS}\n## [A · Item 1] → b\nx\n\n## [A · Item 2] → b\nx\n"
_ROUND_2_ADDITIONS: Final = f"{_ROUND_1_ADDITIONS}\n## [G · Item 1] → c\nx\n"

_OBSERVATIONS_LINE: Final = (
    "- **Improvement observations:** 2 observation(s) logged → "
    "harness-runs/improvement_observations/feat_x.md\n"
)
_SECTION: Final = (
    "## User-review round 2\n"
    "\n"
    "**Outcome:** ready for review — 15 commit(s) on feat_x ahead of main, 3 not on the remote "
    "(measured before this file's own commit)\n"
    "\n"
    "### Phases\n"
    "\n"
    "- **Fixes:** 3 of 3 fix(es) done\n"
    "- **UI-test plan:** not enabled (authority: phases.qa is false on the phases: line the "
    "round's ledger recorded)\n"
    "- **QA:** not enabled (authority: phases.qa is false on the phases: line the round's ledger "
    "recorded)\n"
    "- **Run gates:** passed on round 3, covering type check and tests, with 3 test fix(es) landed "
    "across the rounds\n"
    "- **Docs:** not enabled (authority: phases.docs is false on the phases: line the round's "
    "ledger recorded)\n"
    "- **Branch statistics:** `72.0%` (post-user-review), written to "
    "harness-runs/branch_statistics/feat_x/statistics.md\n"
    f"{_OBSERVATIONS_LINE}"
    "- **Clarification digest:** 3 clarification(s) digested → "
    "harness-runs/clarification_digests/feat_x.md\n"
    "\n"
    "### To check in your review\n"
    "\n"
    "**Assumptions:**\n"
    "- Finding 1: kept the old name\n"
    "- Gate round 1, Finding 2: raised the limit\n"
    "\n"
    "**Dispositioned units:**\n"
    "- User review finding 2 — guard refused\n"
    "- Test fix 1 — no such host\n"
    "\n"
    "**Should Fix and Nice to Have observations from reviewers:**\n"
    "- harness-runs/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_1/review_1.md\n"
    "\n"
    "📌 Dispatch additions: 1 recorded → harness-runs/dispatch_additions/feat_x.md\n"
    "\n"
    "### Owed before branch merge\n"
    "\n"
    "- **Dispositioned units to settle:** User review finding 2, Test fix 1\n"
    "- **Unpushed commits:** 3 not on the remote\n"
)


@dataclass(frozen=True)
class _Result:
    status: int
    stdout: str
    stderr: str


def _call(root: Path, *argv: str) -> _Result:
    out, err = io.StringIO(), io.StringIO()
    status = main(list(argv), stdout=out, stderr=err, cwd=root)
    return _Result(status, out.getvalue(), err.getvalue())


def _write(root: Path, rel: str, text: str) -> None:
    """`\\udcff` in `text` is written as the byte `0xff`, which is not UTF-8."""
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", errors="surrogateescape")


def _commit(root: Path, message: str, files: Mapping[str, str]) -> None:
    for rel, text in files.items():
        _write(root, rel, text)
    if files:
        git(root, "add", "--", *files)
    git(root, "commit", "-q", "--allow-empty", "-m", message)


def _index(count: int) -> str:
    entries = "".join(f"{n}. [x] **Finding {n}** — t _(layer: cli)_\n" for n in range(1, count + 1))
    return f"# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\n{entries}"


def _statistics(rate: str) -> str:
    return f"# Branch statistics\n\n## Summary\n\n- `success_rate`: **`{rate}`** — headline.\n"


def _round_ledger(number: int) -> str:
    entries = "".join(
        f"- [{_ROUND_MARKS.get(id_, 'x')}] {id_}. Entry {id_}\n" for id_ in _ROUND_IDS
    )
    return (
        f"# Flow progress — feat_x   (engine: user_review, round {number})\n\n"
        "## Run mode\n"
        "- phases: parity=false, qa=false, docs=false   (from devscene.config.json)\n"
        "- remote-skipped: none   (from the launch prompt)\n\n"
        f"## Fixing\n{entries}"
    )


def _repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A main checkout carrying the shipped commit wrapper, on `feat_x`."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("DEVSCENE_MAIN_REPO", raising=False)
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "fixture@example.invalid")
    git(root, "config", "user.name", "Harness Fixture")
    _write(root, "devscene.config.json", json.dumps(_CONFIG) + "\n")
    _write(root, "githooks/README", "hooks\n")
    scripts = root / "scripts"
    scripts.mkdir()
    shutil.copy2(_TEMPLATE_SCRIPTS / "commit-on-branch.sh", scripts / "commit-on-branch.sh")
    shutil.copytree(_TEMPLATE_SCRIPTS / "lib", scripts / "lib")
    git(root, "add", "--", "devscene.config.json", "githooks", "scripts")
    git(root, "commit", "-q", "-m", "fixture: seed")
    git(root, "config", "core.hooksPath", "githooks")
    git(root, "checkout", "-q", "-b", _BRANCH)
    return root


def _planted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    summaries: bool = True,
    observations: str = _ROUND_2_OBSERVATIONS,
    assumption: str = "kept the old name",
) -> Path:
    """Fifteen commits on `feat_x`, the last three not pushed: the task run's three, round 1's three
    and round 2's nine. Without `summaries` the two summary commits hold no file."""
    root = _repo(tmp_path, monkeypatch)

    _commit(root, _LEDGER_SUBJECT, {_LEDGER: "# Flow progress — feat_x   (engine: task)\n"})
    _commit(
        root,
        "feat: Task 1 — a\n\nrecord disposition of Task 1 — the task run's cause",
        {
            f"{_STATE}/task_plans/feat_x/task_1_plan.md": "**Assumption:** the task run's\n",
            f"{_GATES}_task_round_1.md": _index(5),
            f"{_GATES}_task_round_1/finding_1.md": "**Assumption:** the task run's gate\n",
            _STATISTICS: _statistics("10.0%"),
            _OBSERVATIONS: _TASK_OBSERVATIONS,
            _DIGEST: _TASK_DIGEST,
            _ADDITIONS: _TASK_ADDITIONS,
        },
    )
    _commit(root, _SUMMARY_SUBJECT, {_SUMMARY: _TASK_SECTION} if summaries else {})

    _commit(root, _LEDGER_SUBJECT, {_LEDGER: _round_ledger(1)})
    _commit(
        root,
        "fix: User review finding 1 — b\n\nrecord disposition of Finding 1 — round 1's cause",
        {
            f"{_PLAN}.md": _index(4),
            f"{_PLAN}/finding_1.md": "**Assumption:** round 1's\n",
            f"{_GATES}_review_1_round_1.md": _index(4),
            f"{_GATES}_review_1_round_1/finding_1.md": "**Assumption:** round 1's gate\n",
            f"{_REVIEWS}/item_1/review_0.md": "## Should Fix\n\n### 1. round 1's\n",
            _STATISTICS: _statistics("20.0%"),
            _OBSERVATIONS: _ROUND_1_OBSERVATIONS,
            _DIGEST: _ROUND_1_DIGEST,
            _ADDITIONS: _ROUND_1_ADDITIONS,
        },
    )
    _commit(root, _SUMMARY_SUBJECT, {_SUMMARY: _EARLIER} if summaries else {})

    _commit(root, _LEDGER_SUBJECT, {_LEDGER: _round_ledger(2)})
    _commit(
        root,
        "fix: User review finding 1 — c",
        {
            f"{_PLAN}_2.md": _index(3),
            f"{_PLAN}_2/finding_1.md": f"- **Assumption:** {assumption}\n",
            f"{_PLAN}_2/finding_2.md": "### 2. no assumption\n",
            f"{_REVIEWS}/item_1/review_1.md": "## Should Fix\n\n### 1. round 2's\n",
        },
    )
    _commit(
        root,
        "fix: User review finding 2 — d\n\nrecord disposition of Finding 2 — guard refused",
        {},
    )
    _commit(
        root,
        "fix: Test fix 1 — e\n\nrecord disposition of Finding 1 — no such host",
        {
            f"{_GATES}_review_2_round_1.md": _index(2),
            f"{_GATES}_review_2_round_1/finding_2.md": "**Assumption:** raised the limit\n",
        },
    )
    _commit(
        root,
        "fix: Test fix 1 — f",
        {
            f"{_GATES}_review_2_round_2.md": _index(1),
            f"{_GATES}_review_2_round_2/finding_1.md": "### 1. no assumption\n",
        },
    )
    _commit(
        root,
        "chore: Update branch statistics for feat_x",
        {_STATISTICS: _statistics("72.0%")},
    )
    git(root, "update-ref", "refs/remotes/origin/feat_x", "HEAD")
    _commit(root, "chore: Log improvement observations for feat_x", {_OBSERVATIONS: observations})
    _commit(root, "chore: Record clarification digest for feat_x", {_DIGEST: _ROUND_2_DIGEST})
    _commit(root, "chore: Log dispatch additions for feat_x", {_ADDITIONS: _ROUND_2_ADDITIONS})
    return root


def _commit_summary(root: Path) -> int:
    wrapper = root / "scripts" / "commit-on-branch.sh"
    command = ["bash", str(wrapper), "--repo", str(root)]
    command += ["--artifact", "run-summary", "--flip", "R5"]
    return subprocess.run(command, capture_output=True, check=False).returncode


def _status(root: Path) -> str:
    return git(root, "status", "--porcelain", "--untracked-files=all")


# --- write-round ---------------------------------------------------------------------------------


def test_write_round_appends_once_and_the_wrapper_commits_it_with_the_ledger(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch)
    first = _call(root, "write-round", _BRANCH)
    assert first == _Result(0, f"written: {_SUMMARY}\n{_SECTION}", "")
    held = (root / _SUMMARY).read_bytes()
    assert held.decode("utf-8") == f"{_EARLIER}\n{_SECTION}"

    tip = git(root, "rev-parse", "HEAD").strip()
    assert _commit_summary(root) == 0
    assert git(root, "rev-parse", "HEAD~1").strip() == tip
    assert git(root, "log", "-1", "--format=%s").strip() == _SUMMARY_SUBJECT
    changed = git(root, "show", "--format=", "--name-only", "HEAD").split()
    assert changed == [_LEDGER, _SUMMARY]
    assert git(root, "show", f"HEAD:{_SUMMARY}") == f"{_EARLIER}\n{_SECTION}"
    assert "- [x] R5. Entry R5\n" in git(root, "show", f"HEAD:{_LEDGER}")

    second = _call(root, "write-round", _BRANCH)
    assert second == _Result(0, f"unchanged: {_SUMMARY}\n{_SECTION}", "")
    assert (root / _SUMMARY).read_bytes() == held
    assert _status(root) == ""


def test_a_branch_with_no_summary_file_gets_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch, summaries=False)
    result = _call(root, "write-round", _BRANCH)
    assert result == _Result(0, f"written: {_SUMMARY}\n{_SECTION}", "")
    text = (root / _SUMMARY).read_text(encoding="utf-8")
    assert text == f"# Run summary — feat_x\n\n{_SECTION}"


def test_a_broken_observations_file_costs_its_own_line_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch, observations="\udcff\n")
    result = _call(root, "write-round", _BRANCH)
    broken = (
        "- **Improvement observations:** could not be read — "
        "harness-runs/improvement_observations/feat_x.md at HEAD: not UTF-8 text\n"
    )
    expected = _SECTION.replace(_OBSERVATIONS_LINE, broken)
    assert result == _Result(0, f"written: {_SUMMARY}\n{expected}", "")


def test_no_machine_path_reaches_the_committed_summary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    planted = f"read {tmp_path}/repo/docs/a.md and {tmp_path}/home/notes.md"
    root = _planted(tmp_path, monkeypatch, assumption=planted)
    assert _call(root, "write-round", _BRANCH).status == 0
    assert _commit_summary(root) == 0
    text = git(root, "show", f"HEAD:{_SUMMARY}")
    assert "- Finding 1: read docs/a.md and " in text
    assert str(tmp_path) not in text
    assert str(tmp_path.resolve()) not in text


def test_a_missing_ledger_is_a_fault_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch)
    (root / _LEDGER).unlink()
    result = _call(root, "write-round", _BRANCH)
    assert result == _Result(
        2, "", f"run-summary: the flow-progress ledger '{root / _LEDGER}' does not exist\n"
    )
    assert (root / _SUMMARY).read_text(encoding="utf-8") == _EARLIER


def test_a_task_runs_ledger_is_a_fault_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch)
    _write(root, _LEDGER, "# Flow progress — feat_x   (engine: task)\n")
    result = _call(root, "write-round", _BRANCH)
    assert result == _Result(
        2,
        "",
        f"run-summary: {root / _LEDGER}: the task run's ledger, not a user-review round's\n",
    )
    assert (root / _SUMMARY).read_text(encoding="utf-8") == _EARLIER


def test_write_on_a_rounds_ledger_writes_the_task_runs_section_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch, summaries=False)
    result = _call(root, "write", _BRANCH)
    assert result.status == 0, result.stderr
    assert result.stdout.startswith(f"written: {_SUMMARY}\n## Task run\n")
    lines = (root / _SUMMARY).read_text(encoding="utf-8").split("\n")
    assert [line for line in lines if line.startswith("## ")] == ["## Task run"]


# --- put-back ------------------------------------------------------------------------------------


@pytest.mark.parametrize("staged", [False, True], ids=["modified", "staged"])
def test_put_back_restores_a_committed_summary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, staged: bool
) -> None:
    root = _planted(tmp_path, monkeypatch)
    assert _call(root, "write-round", _BRANCH).status == 0
    if staged:
        git(root, "add", "--", _SUMMARY)
    assert _call(root, "put-back", _BRANCH) == _Result(0, f"put back: {_SUMMARY}\n", "")
    assert _status(root) == ""
    assert (root / _SUMMARY).read_text(encoding="utf-8") == _EARLIER
    assert _call(root, "put-back", _BRANCH) == _Result(0, f"unchanged: {_SUMMARY}\n", "")


def test_put_back_keeps_a_new_summary_for_the_next_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch, summaries=False)
    assert _call(root, "write-round", _BRANCH).status == 0
    git(root, "add", "--", _SUMMARY)
    assert _call(root, "put-back", _BRANCH) == _Result(0, f"put back: {_SUMMARY}\n", "")
    assert _status(root) == f"?? {_SUMMARY}\n"

    _commit(root, _LEDGER_SUBJECT, {_LEDGER: _round_ledger(3)})
    later = _call(root, "write-round", _BRANCH)
    assert later.status == 0, later.stderr
    text = (root / _SUMMARY).read_text(encoding="utf-8")
    kept = f"# Run summary — feat_x\n\n{_SECTION}\n"
    assert text.startswith(f"{kept}## User-review round 3\n")
    assert later.stdout == f"written: {_SUMMARY}\n{text.removeprefix(kept)}"


def test_a_put_back_that_cannot_unstage_is_a_fault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _planted(tmp_path, monkeypatch)
    assert _call(root, "write-round", _BRANCH).status == 0
    git(root, "add", "--", _SUMMARY)
    (root / ".git" / "index.lock").touch()
    result = _call(root, "put-back", _BRANCH)
    assert (result.status, result.stdout) == (2, "")
    assert result.stderr.startswith(f"run-summary: git reset -q HEAD -- {_SUMMARY} in {root} ")
    assert result.stderr.count("\n") == 1


# --- refusals ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "argv",
    [
        ("write-round",),
        ("write-round", ""),
        ("write-round", _BRANCH, "2"),
        ("put-back",),
        ("put-back", _BRANCH, _SUMMARY),
    ],
)
def test_a_verb_without_exactly_one_branch_is_refused(
    tmp_path: Path, argv: tuple[str, ...]
) -> None:
    assert _call(tmp_path, *argv) == _Result(1, "", _USAGE_LINE)
