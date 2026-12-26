"""The rule this file exists to enforce: `devscene-run-reports report` records an agent's entries
and prints `recorded: <agent> <n>`; it refuses a usage error, an unknown agent, a path outside
`<stateDir>/scratch/`, a malformed return and an outcome that carries no report, each with exit
`1`, one `run-summary: ` stderr line and no stdout; and no committed record carries the fixture's
root or `HOME`.

The record case commits through the shipped `cli/templates/scripts/commit-on-branch.sh` and its
`lib/`, copied under the fixture's `scriptsDir` so the fixture is the wrapper's main checkout. The
reviewer case drives `devscene-run-driver` in `observed_run.py`'s run, then calls this command in
its run copy. Every expected value is a literal written from the task plan's rules, never taken
from the output of the code under test.

Deliberately not covered:
- How `record_report` merges and writes the record: `tests/test_run_reports.py`.
- The `write` verb: `devscene-run-report`'s suite.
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

from devscene_flow_host.commands.run_reports import main
from drive_scripts import CLEAN_REVIEW_INDEX
from observed_run import Answer, ObservedRun
from round_fixtures import git

_BRANCH: Final = "feat_x"
_STATE: Final = "harness-runs"
_RECORD: Final = "harness-runs/run_summaries/feat_x_reports.json"
_TEMPLATE_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts"
_HANDS_OFF_DONE: Final = Answer(0, "consumed:\nnext: done\n", "")
_STALE_RULE: Final = "stale-rule: .claude/context/cli.md names a retired script"
_UNDESCRIBED: Final = "undescribed-layer: graphscene/ has no conventions document"
_CODE_INDEX: Final = "harness-runs/code_reviews/feat_x_code_review.md"
_USAGE: Final = "run-summary: usage: devscene-run-reports report <branch> <agent> <return-file>\n"
_CONFIG: Final = {
    "version": 1,
    "defaultBranch": "main",
    "protectedBranches": ["main"],
    "stateDir": _STATE,
    "scriptsDir": "scripts",
    "githooksDir": "githooks",
    "layers": [{"name": "general", "path": ".", "conventions": "c.md"}],
}
_RUN: Final[Mapping[str, str]] = {
    "harness-runs/task_plans/feat_x/task_1_plan.md": "# Task 1\n",
}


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
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, files: Mapping[str, str], message: str) -> None:
    for rel, text in files.items():
        _write(root, rel, text)
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "-m", message)


def _repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, run: Mapping[str, str]) -> Path:
    """A main checkout carrying the shipped commit wrapper, on `feat_x` with `run` in one commit."""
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
    _commit(root, run, "chore: Plant the completed run")
    return root


def _commit_artifact(root: Path, kind: str) -> int:
    wrapper = root / "scripts" / "commit-on-branch.sh"
    command = ["bash", str(wrapper), "--repo", str(root), "--artifact", kind]
    return subprocess.run(command, capture_output=True, check=False).returncode


def _assert_refused(result: _Result) -> None:
    assert result.status == 1
    assert result.stdout == ""
    assert result.stderr.startswith("run-summary: ")
    assert result.stderr.count("\n") == 1 and result.stderr.endswith("\n")


def _reports(root: Path) -> object:
    return json.loads((root / _RECORD).read_text(encoding="utf-8"))


# --- reviewer entries ----------------------------------------------------------------------------


def _branch_review(staleness: list[str]) -> dict[str, object]:
    document: dict[str, object] = {
        "outcome": "returned",
        "index_path": _CODE_INDEX,
        "findings_dir": "harness-runs/code_reviews/feat_x_code_review/",
        "finding_count": 0,
    }
    if staleness:
        document["corpus_staleness"] = staleness
    return {"return": document, "writes": {_CODE_INDEX: CLEAN_REVIEW_INDEX}}


def test_report_adds_a_reviewers_entries_beside_a_drives(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {"branch-reviewer": [_branch_review([_STALE_RULE])]},
        planned=True,
        closed=True,
        commits_run_reports=True,
    )
    run.land_clean_reviews()
    run.reopen("Bg", "Bm", "C")
    assert run.drive() == _HANDS_OFF_DONE, run.log()
    monkeypatch.setenv("DEVSCENE_MAIN_REPO", str(run.main))
    assert _reports(run.worktree) == {
        "reports": {"branch-reviewer": {"returns": 1, "corpus_staleness": [_STALE_RULE]}}
    }

    _write(
        run.worktree,
        "harness-runs/scratch/skeptic.json",
        json.dumps({"outcome": "FAIL", "corpus_staleness": [_UNDESCRIBED]}),
    )
    reported = _call(
        run.worktree, "report", _BRANCH, "skeptic-reviewer", "harness-runs/scratch/skeptic.json"
    )
    assert reported == _Result(0, "recorded: skeptic-reviewer 1\n", "")
    assert _reports(run.worktree) == {
        "reports": {
            "branch-reviewer": {"returns": 1, "corpus_staleness": [_STALE_RULE]},
            "skeptic-reviewer": {"returns": 1, "corpus_staleness": [_UNDESCRIBED]},
        }
    }


# --- refusals ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("argv", "return_object"),
    [
        pytest.param(
            ("skeptic-reviewer", "harness-runs/notes/skeptic.json"),
            {"outcome": "FAIL"},
            id="outside-scratch",
        ),
        pytest.param(
            ("skeptic-reviewer", "harness-runs/scratch/../notes/skeptic.json"),
            {"outcome": "FAIL"},
            id="resolves-outside-scratch",
        ),
        pytest.param(
            ("docs-writer", "harness-runs/scratch/skeptic.json"),
            {"outcome": "FAIL"},
            id="unknown-agent",
        ),
        pytest.param(
            ("skeptic-reviewer", "harness-runs/scratch/skeptic.json"),
            {"outcome": "FAIL", "corpus_staleness": [7]},
            id="number-entry",
        ),
        pytest.param(
            ("skeptic-reviewer", "harness-runs/scratch/skeptic.json"),
            {"outcome": "BLOCKED"},
            id="outcome-carries-no-report",
        ),
    ],
)
def test_report_refuses(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    argv: tuple[str, str],
    return_object: Mapping[str, object],
) -> None:
    root = _repo(tmp_path, monkeypatch, _RUN)
    for rel in ("harness-runs/notes/skeptic.json", "harness-runs/scratch/skeptic.json"):
        _write(root, rel, json.dumps(return_object))
    _assert_refused(_call(root, "report", _BRANCH, *argv))
    assert not (root / _RECORD).exists()


def test_a_short_report_is_refused_with_the_usage_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _repo(tmp_path, monkeypatch, _RUN)
    assert _call(root, "report", _BRANCH, "skeptic-reviewer") == _Result(1, "", _USAGE)


def test_the_write_verb_is_refused_with_the_usage_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _repo(tmp_path, monkeypatch, _RUN)
    assert _call(root, "write", _BRANCH) == _Result(1, "", _USAGE)
    assert not (root / _RECORD).exists()


# --- machine paths -------------------------------------------------------------------------------


def test_no_machine_path_reaches_the_committed_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _repo(tmp_path, monkeypatch, _RUN)
    home = os.environ["HOME"]
    staleness = [f"stale-rule: {root}/docs/a.md is gone", f"stale-rule: {home}/notes.md is read"]
    _write(
        root,
        "harness-runs/scratch/skeptic.json",
        json.dumps({"outcome": "FAIL", "corpus_staleness": staleness}),
    )
    reported = _call(
        root, "report", _BRANCH, "skeptic-reviewer", "harness-runs/scratch/skeptic.json"
    )
    assert reported == _Result(0, "recorded: skeptic-reviewer 2\n", "")
    assert _commit_artifact(root, "run-reports") == 0

    needles = {str(root), str(root.resolve()), home, str(Path(home).resolve())}
    text = git(root, "show", f"HEAD:{_RECORD}")
    assert [needle for needle in needles if needle in text] == [], text
    assert (
        "stale-rule: docs/a.md is gone"
        in json.loads(text)["reports"]["skeptic-reviewer"]["corpus_staleness"]
    )
