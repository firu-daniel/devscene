"""The rule this file exists to enforce: on every engine `devscene-run-driver` never answers
`next: done` while the run's push is held. A workflow commit that the drive-end commits leave
unpushed parks with one question and no end-of-run check run; one that becomes held during the
end-of-run step parks after it, keeping the step's `consumed`; a step that parked itself is
followed by no second check. With no workflow commit the drive makes no push call. In a GitHub job
the refused push is a fault with no question.

Each case drives `main` over a finished run planted under `tmp_path`, every commit on its `origin`
ref, with the checkout's own flow graphs and `plugin/` read only. An uncommitted run reports record
makes every engine's drive end call the commit wrapper, a fake; that call, or the configured check
script, is where a case makes its workflow commit, after the engine's own held-push checks have
passed. The push script is the `drive_scripts.py` fake, printing a recorded line. Every expected
value is a literal written from the task plan's rules, never taken from the code under test.

Deliberately not covered:
- The question's text, and each push result's own answer: `tests/test_held_push.py`.
- The checks at a drive's start and after each row: `tests/test_engine_held_push.py`.
- The real commit wrapper and push script: the `cli` suite's.
"""

import io
import json
import os
import shlex
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

import pytest

from devscene_flow_host.commands.run_driver import main
from devscene_flow_host.host.phases import PHASE_TABLES, SETUP_TABLES
from drive_scripts import (
    drive_record,
    plant_clean_review_indexes,
    plant_drive_scripts,
    plant_finished_story_index,
    plant_run_branch,
    return_block,
    run_digest,
    set_push_stdout,
)
from round_fixtures import commit, git

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _CHECKOUT / "cli" / "templates" / "scripts" / "flows"
_CI: Final = ".github/workflows/ci.yml"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_REPORTS: Final = "state/run_summaries/feat_x_reports.json"
_QUESTIONS: Final = "state/clarifications/feat_x"
_HELD_PUSH: Final = "held-push (script-driven planning)"
_END_OF_RUN: Final = "end-of-run-checks (script-driven planning)"
_HOLDING: Final = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
    f"push-branch.sh: held workflow path: {_CI}\n"
)
_REFUSING: Final = (
    "push-branch.sh: refusing to push: the commits to send change a file under .github/workflows/\n"
)
_PARKED: Final = "[run-drive] PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_CHECK_LINE: Final = "[checks-drive] c: running the check bin/check.sh"
_HAND_OFF: Final = "[run-drive] hand-off: next done"
_REPORTS_CALL: Final = "commit-on-branch.sh --artifact run-reports --push"
_LEDGER_ENGINE_CALLS: Final = (
    "commit-on-branch.sh --artifact ledger",
    "commit-on-branch.sh --artifact ledger-flip --entry {screen}",
    "commit-on-branch.sh --artifact observations --push",
    _REPORTS_CALL,
)
_CALLS: Final[dict[str, list[str]]] = {
    "task": [call.format(screen="P0") for call in _LEDGER_ENGINE_CALLS],
    "user_review": [call.format(screen="R0") for call in _LEDGER_ENGINE_CALLS],
    "docs": [_REPORTS_CALL],
}
_TITLES: Final = {"task": "engine: task", "user_review": "engine: user_review, round 1"}
_HEADINGS: Final = {"task": "## Planning", "user_review": "## Fix planning"}
_ENTRIES: Final = {
    "task": (
        "P0 P1 P2 P3 A A1.5g A1.5f A2g A2f Bg Bm C C2g C2m C2f E G Dd Ds Do Dc D".split(),
        ("P2", "A1.5g", "A1.5f", "E", "Dd"),
    ),
    "user_review": ("R0 R1 R2 R3 RU R4 RG R5d R5s R5o R5c R5".split(), ("RU", "R4")),
}

_every_engine = pytest.mark.parametrize("engine", ["task", "user_review", "docs"])


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


@dataclass(frozen=True)
class _Run:
    engine: str
    root: Path
    scripts: Path

    @property
    def check_ran(self) -> bool:
        return (self.scripts / "check-ran").exists()

    def drive(self) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        flags = {
            "--engine": self.engine,
            "--branch": "feat_x",
            "--worktree": str(self.root),
            "--main-repo": str(self.root),
            "--plugin-dir": str(_CHECKOUT / "plugin"),
            "--flows": str(_FLOWS),
            "--log": str(self.scripts / "run.log"),
            "--formatter": "cat",
        }
        argv = [word for pair in flags.items() for word in pair]
        status = main([*argv, "--", "false"], stdout=out, stderr=err)
        return status, out.getvalue(), err.getvalue()

    def log(self) -> list[str]:
        return (self.scripts / "run.log").read_text(encoding="utf-8").splitlines()

    def questions(self) -> list[str]:
        return sorted(path.name for path in (self.root / _QUESTIONS).glob("question_*.md"))

    def question(self, n: int) -> str:
        return (self.root / _QUESTIONS / f"question_{n}.md").read_text(encoding="utf-8")

    def pushes(self) -> list[str]:
        return [call for call in drive_record(self.scripts) if call.startswith("push-branch.sh")]

    def workflow_commits(self) -> int:
        return len(git(self.root, "log", "--format=%H", "--", _CI).splitlines())


def _plant(
    tmp_path: Path,
    engine: str,
    *,
    workflow_commit: Literal["drive-end", "check"] | None = None,
    check_exit: int = 0,
) -> _Run:
    root, scripts = tmp_path / "repo", tmp_path / "scripts"
    root.mkdir()
    config = {
        "defaultBranch": "main",
        "stateDir": "state",
        "scriptsDir": "bin",
        "phases": {"parity": False, "qa": False},
        "endOfRunChecks": [{"name": "c", "check": "bin/check.sh", "fix": "bin/fix.sh"}],
    }
    (root / "devscene.config.json").write_text(json.dumps(config), encoding="utf-8")
    plant_drive_scripts(root / "bin", scripts, branch="feat_x")
    set_push_stdout(scripts, _HOLDING)
    plant_run_branch(root, "feat_x")
    for rel, text in _records(engine).items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    if engine == "task":
        plant_finished_story_index(root, "feat_x")
        plant_clean_review_indexes(root, "feat_x")

    in_wrapper = f'if [ "$4" = run-reports ]; then\n{_commit_workflow(root)}fi\n'
    _script(
        root / "bin" / "commit-on-branch.sh",
        (in_wrapper if workflow_commit == "drive-end" else "") + return_block(_LEDGER, scripts),
    )
    _script(
        root / "bin" / "check.sh",
        f"touch {shlex.quote(str(scripts / 'check-ran'))}\n"
        + (_commit_workflow(root) if workflow_commit == "check" else "")
        + f"exit {check_exit}\n",
    )
    _script(root / "bin" / "fix.sh", "exit 0\n")
    commit(root, [root], "fixture: the finished run")
    git(root, "update-ref", "refs/remotes/origin/feat_x", "HEAD")

    reports = root / _REPORTS
    reports.parent.mkdir(parents=True)
    reports.write_text('{"reports": {}}\n', encoding="utf-8")
    return _Run(engine, root, scripts)


def _records(engine: str) -> dict[str, str]:
    if engine == "docs":
        return {"state/docs_catalog/feat_x_docs.md": "- [x] A document\n"}
    entries, skipped = _ENTRIES[engine]
    digest = run_digest(
        _FLOWS, [phase.flow for phase in SETUP_TABLES[engine] + PHASE_TABLES[engine]]
    )
    lines = [f"- [{'-' if entry in skipped else 'x'}] {entry}. Entry {entry}" for entry in entries]
    records = {
        _LEDGER: (
            f"# Flow progress — feat_x   ({_TITLES[engine]})\n\n"
            "## Run mode\n"
            "- phases: parity=false, qa=false, docs=false\n"
            "- remote-skipped: none\n"
            f"- graph-hash: {digest}\n\n"
            f"{_HEADINGS[engine]}\n" + "\n".join(lines) + "\n"
        )
    }
    if engine == "user_review":
        records["state/user_reviews/feat_x_review.md"] = "1. An observation\n"
        records["state/user_reviews/feat_x_fix_plan.md"] = (
            "# Fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n"
        )
    return records


def _commit_workflow(root: Path) -> str:
    """Bash that commits one workflow file, once however often it runs."""
    repo = shlex.quote(str(root))
    identity = "-c user.name=r -c user.email=r@r -c commit.gpgsign=false"
    return (
        f"if [ ! -e {repo}/{_CI} ]; then\n"
        f"  mkdir -p {repo}/.github/workflows\n"
        f"  echo 'on: push' >{repo}/{_CI}\n"
        f"  git -C {repo} add -- {_CI}\n"
        f"  git -C {repo} {identity} commit -q -m 'fixture: a workflow change' -- {_CI}\n"
        "fi\n"
    )


def _script(path: Path, body: str) -> None:
    path.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    path.chmod(0o755)


def _answered_end_of_run_question(run: _Run) -> None:
    folder = run.root / _QUESTIONS
    folder.mkdir(parents=True)
    text = f"# A question\n\nRaised by: {_END_OF_RUN}\n\n## Q1 — Fixed?\n"
    (folder / "question_1.md").write_text(text, encoding="utf-8")
    (folder / "answer_1.md").write_text("done\n", encoding="utf-8")


@_every_engine
def test_a_push_held_at_the_hand_off_parks_and_runs_no_check(tmp_path: Path, engine: str) -> None:
    run = _plant(tmp_path, engine, workflow_commit="drive-end")

    assert run.drive() == (3, "stopped: park\n", "")

    assert run.workflow_commits() == 1
    assert run.questions() == ["question_1.md"]
    assert f"\nRaised by: {_HELD_PUSH}\n" in run.question(1)
    assert f"\n{_CI}\n" in run.question(1)
    assert run.log()[-2:] == [_HAND_OFF, _PARKED]
    assert not run.check_ran
    assert run.pushes() == [f"push-branch.sh --hold-workflows {run.root}"]


@_every_engine
def test_a_push_held_during_the_step_parks_after_it_and_keeps_its_consumed(
    tmp_path: Path, engine: str
) -> None:
    run = _plant(tmp_path, engine, workflow_commit="check")
    _answered_end_of_run_question(run)

    assert run.drive() == (3, "stopped: park\nconsumed: 1\n", "")

    assert run.workflow_commits() == 1
    assert run.questions() == ["question_1.md", "question_2.md"]
    assert f"\nRaised by: {_HELD_PUSH}\n" in run.question(2)
    assert run.log()[-3:] == [_HAND_OFF, _CHECK_LINE, _PARKED]
    assert run.pushes() == [f"push-branch.sh --hold-workflows {run.root}"]


@_every_engine
def test_a_step_that_parked_is_followed_by_no_second_check(tmp_path: Path, engine: str) -> None:
    run = _plant(tmp_path, engine, workflow_commit="check", check_exit=1)

    assert run.drive() == (3, "stopped: park\n", "")

    assert run.workflow_commits() == 1
    assert run.questions() == ["question_1.md"]
    assert f"\nRaised by: {_END_OF_RUN}\n" in run.question(1)
    assert run.pushes() == []


@_every_engine
def test_with_no_workflow_commit_the_drive_hands_off_and_calls_no_push(
    tmp_path: Path, engine: str
) -> None:
    run = _plant(tmp_path, engine)

    assert run.drive() == (0, "consumed:\nnext: done\n", "")

    assert run.check_ran
    assert run.questions() == []
    assert run.log()[-2:] == [_HAND_OFF, _CHECK_LINE]
    assert drive_record(run.scripts) == _CALLS[engine]


@pytest.mark.parametrize("workflow_commit", ["drive-end", "check"])
@_every_engine
def test_a_push_refused_in_a_github_job_is_a_fault_with_no_question(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    engine: str,
    workflow_commit: Literal["drive-end", "check"],
) -> None:
    monkeypatch.setenv("HARNESS_JOB_MODE", "1")
    run = _plant(tmp_path, engine, workflow_commit=workflow_commit)
    set_push_stdout(run.scripts, _REFUSING)

    assert run.drive() == (2, "", f"run-driver: publish: refused: {_REFUSING}")

    assert run.questions() == []
    assert run.check_ran == (workflow_commit == "check")
    assert run.pushes() == [f"push-branch.sh {run.root}"]
