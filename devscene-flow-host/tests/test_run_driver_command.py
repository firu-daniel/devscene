"""The rule this file exists to enforce: `devscene-run-driver` answers the watcher by the story
index's command-line contract — `0` with exactly `consumed:` and its indices then `next: done`,
`3` with exactly `stopped: <kind>`, then a second `consumed:` line with its indices only when the
drive consumed answered pairs and, on `park` only, a `held:` line after it with the indices the
drive holds for a unit that has not committed, `2` with one `run-driver: <cause>` stderr line and
empty stdout, a `graph_stop` answer and an open ledger entry no row runs included — refuses
each malformed command line, an unknown
`--engine` among them, with a cause naming the flag, reads the optional `--remote-skipped` as `()`
when absent or `none` and as its known ids otherwise, an unknown id a usage fault, commits the
first drive's
`graph-hash` before the setup row, which commits `ledger` and then `ledger-flip --entry P0` on
every drive, a `graph_stop` answer reaching no setup row, commits the branch's observations file
once, last, on a hand-off, a kill switch and a fault alike, and is declared as the console script
`[project.scripts]` names. A finished `user_review` round runs its configured end-of-run
check after the hand-off line, narrated under `[checks-drive] `, and still answers `next: done`;
with no check configured it logs no such line. Its observations file carries no
`# Task run (Phase D)` label, which a task run's ends with. A `docs` drive loads its setup and
documents graphs, a missing documents graph being a fault. With `phases.docs` off, one over a
ticked checklist runs the configured check after the hand-off line and answers `next: done`, logging
no `[checks-drive] ` line with none configured, and one over an open checklist answers
`stopped: unfinished` and runs no check; each writes no observations file and no ledger and commits
nothing. A missing checklist is a fault naming the file, on stderr and in the run log.

Each case drives `main` with `io.StringIO` streams over a configuration, ledger, commit wrapper
printing the return block, and the `drive_scripts.py` push and restore fakes, planted under
`tmp_path`, with `--flows` naming the checkout's own `cli/templates/scripts/flows`
and `--plugin-dir` its `plugin/`, both read-only. Every expected text is a literal written from
the task plan's contract, never taken from the output of the code under test; the recorded digest
is `drive_scripts.py` → `run_digest`'s over the setup, planning, implementation, parity-review,
architecture-review, branch-review, skeptic-review, Run gates, docs-survey, branch-statistics,
improvement-observations, clarification-digest and run-complete graphs. Each planted
repository is a git repository on the run branch carrying the task prompt
(`drive_scripts.py` → `plant_run_branch`), so a drive passes its branch check and its setup row,
and a finished story index under a ledger whose `A` is `[x]` (`plant_finished_story_index`), `A1.5g`
and `A1.5f` `[-]`, `A2g`, `A2f`, `Bg`, `Bm`, `C`, the three skeptic-review entries and `G`
`[x]`, `E` and `Dd` `[-]` and `Ds`, `Do`, `Dc` and `D` `[x]`, each of the three ticked reviews with
a clean index on disk (`plant_clean_review_indexes`), so every row after planning is resolved and a
drive past planning hands off `done`.

Deliberately not covered:
- Walks that dispatch: `tests/test_run_driver_walk.py` and `tests/test_run_driver_control.py`.
- That the watcher launches the declared console script: the cli layer's watcher suite pairs
  `harness-run-lib.sh` → `HR_FLOW_HOST_DRIVER` with `[project.scripts]`.
"""

import io
import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.commands.run_driver import answer, main, parse
from devscene_flow_host.host.engine_run import EngineOutcome
from devscene_flow_host.host.run_exits import StopKind
from drive_scripts import (
    drive_record,
    plant_clean_review_indexes,
    plant_drive_scripts,
    plant_finished_story_index,
    plant_run_branch,
    return_block,
    run_digest,
)
from round_fixtures import commit

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _CHECKOUT / "cli" / "templates" / "scripts" / "flows"
_PLUGIN_DIR: Final = _CHECKOUT / "plugin"
_MANIFEST: Final = _CHECKOUT / "devscene-flow-host" / "pyproject.toml"
_RUN_FLOWS: Final = (
    "task_setup",
    "task_plan_writing",
    "task_implementation",
    "task_parity_review",
    "task_architecture_review",
    "task_branch_review",
    "task_skeptic_review",
    "task_interactive_tests",
    "task_interactive_test_fixes",
    "task_run_gates",
    "task_docs_survey",
    "task_branch_statistics",
    "task_improvement_observations",
    "task_clarification_digest",
    "task_run_complete",
)
_SETUP_PASSED: Final = "[setup-drive] setup: passed"
_BRANCH: Final = "feat_x"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
_OBSERVATIONS_CALL: Final = "commit-on-branch.sh --artifact observations --push"
_OLD: Final = "sha256:" + "0" * 64
_LEDGER_TEMPLATE: Final = (
    "# Flow progress\n"
    "\n"
    "## Run mode\n"
    "- skipped: none\n"
    "{hash_line}"
    "\n"
    "## Planning\n"
    "- [{p1}] P1. Task plan converged\n"
    "- [{p2}] P2. UI-test plan converged\n"
    "- [{p3}] P3. Planning committed\n"
    "\n"
    "## Implementation\n"
    "- [x] A. Units implemented\n"
    "- [-] A1.5g. Branch parity review resolved\n"
    "- [-] A1.5f. Parity findings fixed\n"
    "- [x] A2g. Branch architecture review resolved\n"
    "- [x] A2f. Architecture findings fixed\n"
    "- [x] Bg. Branch review generated & committed\n"
    "- [x] Bm. Review-plan meta-review PASS (B.2)\n"
    "- [x] C. Code-review findings fixed\n"
    "- [x] C2g. Skeptic review resolved\n"
    "- [x] C2m. Skeptic meta-review PASS\n"
    "- [x] C2f. Skeptic findings fixed\n"
    "- [-] E. QA passed\n"
    "- [x] G. Run gates passed\n"
    "- [-] Dd. Docs phase resolved\n"
    "- [x] Ds. Branch statistics resolved\n"
    "- [x] Do. Improvement observations resolved\n"
    "- [x] Dc. Clarification digest resolved\n"
    "- [x] D. Run complete\n"
)
_CHANGE_QUESTION: Final = (
    "# The run's graphs changed since this run recorded them\n"
    "\n"
    "Raised by: graph-hash (script-driven planning)\n"
    "\n"
    "## Q1 — Continue on the new graphs, or stop the run?\n"
)


def _plant_repo(
    root: Path,
    *,
    p1: str = " ",
    p2: str = " ",
    p3: str = " ",
    recorded: str | None = "graphs",
) -> None:
    """`recorded` is the planted `- graph-hash:` value — by default the graphs' own digest, so the
    gate is `unchanged` — or `None` for no line."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "devscene.config.json").write_text(
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": False, "qa": False},
            }
        ),
        encoding="utf-8",
    )
    digest = run_digest(_FLOWS, _RUN_FLOWS) if recorded == "graphs" else recorded
    hash_line = "" if digest is None else f"- graph-hash: {digest}\n"
    ledger = root / _LEDGER
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(
        _LEDGER_TEMPLATE.format(hash_line=hash_line, p1=p1, p2=p2, p3=p3), encoding="utf-8"
    )
    wrapper = root / "bin" / "commit-on-branch.sh"
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    wrapper.write_text(
        "#!/usr/bin/env bash\n" + return_block(_LEDGER, _records(root)) + "exit 0\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    plant_drive_scripts(wrapper.parent, _records(root), branch=_BRANCH)
    plant_run_branch(root, _BRANCH)
    plant_finished_story_index(root, _BRANCH)
    plant_clean_review_indexes(root, _BRANCH)


def _records(root: Path) -> Path:
    return root.parent / "scripts"


def _argv(root: Path, log: Path, *, flows: Path = _FLOWS) -> list[str]:
    return [
        "--engine",
        "task",
        "--branch",
        _BRANCH,
        "--worktree",
        str(root),
        "--main-repo",
        str(root),
        "--plugin-dir",
        str(_PLUGIN_DIR),
        "--flows",
        str(flows),
        "--log",
        str(log),
        "--formatter",
        "cat",
        "--",
        "claude",
        "--model",
        "m",
    ]


def _main(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    status = main(argv, stdout=out, stderr=err)
    return status, out.getvalue(), err.getvalue()


_FULL_FLAGS: Final = [
    "--engine",
    "task",
    "--branch",
    "b",
    "--worktree",
    "w",
    "--main-repo",
    "m",
    "--plugin-dir",
    "p",
    "--flows",
    "f",
    "--log",
    "l",
    "--formatter",
    "cat",
]


@pytest.mark.parametrize(
    ("argv", "cause"),
    [
        ([], "missing '--' and the agent CLI after it"),
        (_FULL_FLAGS, "missing '--' and the agent CLI after it"),
        ([*_FULL_FLAGS, "--"], "missing the agent CLI after '--'"),
        ([*_FULL_FLAGS, "--", ""], "missing the agent CLI after '--'"),
        ([*_FULL_FLAGS[:-2], "--", "claude"], "missing --formatter"),
        ([*_FULL_FLAGS[2:], "--", "claude"], "missing --engine"),
        ([*_FULL_FLAGS[:2], *_FULL_FLAGS[4:], "--", "claude"], "missing --branch"),
        (
            ["--branch", "", *_FULL_FLAGS[:2], *_FULL_FLAGS[4:], "--", "claude"],
            "--branch needs a non-empty value",
        ),
        (["--engine", "", *_FULL_FLAGS[2:], "--", "claude"], "--engine needs a non-empty value"),
        (
            ["--engine", "review", *_FULL_FLAGS[2:], "--", "claude"],
            "unknown engine 'review' (known: task, user_review, docs)",
        ),
        (
            [*_FULL_FLAGS, "--engine", "bogus", "--", "claude"],
            "unknown engine 'bogus' (known: task, user_review, docs)",
        ),
        (["--bogus", "x", *_FULL_FLAGS, "--", "claude"], "unknown flag '--bogus'"),
        (
            ["--plugin-dir-added=1", *_FULL_FLAGS, "--", "claude"],
            "unknown flag '--plugin-dir-added=1'",
        ),
        ([*_FULL_FLAGS, "--log", "--", "claude"], "--log needs a value"),
        ([*_FULL_FLAGS, "--log"], "--log needs a value"),
        (
            [*_FULL_FLAGS, "--remote-skipped", "parity", "--", "claude"],
            "unknown --remote-skipped id 'parity' (known: qa)",
        ),
        (
            [*_FULL_FLAGS, "--remote-skipped", "qa,parity", "--", "claude"],
            "unknown --remote-skipped id 'parity' (known: qa)",
        ),
        ([*_FULL_FLAGS, "--remote-skipped", "--", "claude"], "--remote-skipped needs a value"),
        (
            [*_FULL_FLAGS, "--remote-skipped", "", "--", "claude"],
            "--remote-skipped needs a non-empty value",
        ),
    ],
)
def test_a_malformed_command_line_is_a_usage_fault(argv: list[str], cause: str) -> None:
    assert _main(argv) == (2, "", "run-driver: " + cause + "\n")


@pytest.mark.parametrize(
    ("flags", "remote_skipped"),
    [
        ([], ()),
        (["--remote-skipped", "qa"], ("qa",)),
        (["--remote-skipped", "none"], ()),
        (["--remote-skipped", "qa", "--remote-skipped", "none"], ()),
    ],
)
def test_the_remote_skipped_ids_are_read_off_the_optional_flag(
    flags: list[str], remote_skipped: tuple[str, ...]
) -> None:
    assert parse([*_FULL_FLAGS, *flags, "--", "claude"]).remote_skipped == remote_skipped


def test_a_fully_resolved_ledger_hands_off_done_consuming_nothing(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, p1="x", p2="-", p3="x")
    log = tmp_path / "run.log"
    argv = _argv(root, log)
    separator = argv.index("--")
    argv[separator:separator] = ["--plugin-dir-added"]
    assert _main(argv) == (0, "consumed:\nnext: done\n", "")
    assert log.read_text(encoding="utf-8").splitlines() == [
        _SETUP_PASSED,
        "[run-drive] phase task_plan_writing: resolved",
        "[run-drive] phase task_implementation: resolved",
        "[run-drive] phase task_parity_review: resolved",
        "[run-drive] phase task_architecture_review: resolved",
        "[run-drive] phase task_branch_review: resolved",
        "[run-drive] phase task_skeptic_review: resolved",
        "[run-drive] phase task_interactive_tests: resolved",
        "[run-drive] phase task_interactive_test_fixes: resolved",
        "[run-drive] phase task_run_gates: resolved",
        "[run-drive] phase task_docs_survey: resolved",
        "[run-drive] phase task_branch_statistics: resolved",
        "[run-drive] phase task_improvement_observations: resolved",
        "[run-drive] phase task_clarification_digest: resolved",
        "[run-drive] phase task_run_complete: resolved",
        "[run-drive] hand-off: next done",
    ]
    assert drive_record(_records(root)) == [
        "commit-on-branch.sh --artifact ledger",
        "commit-on-branch.sh --artifact ledger-flip --entry P0",
        _OBSERVATIONS_CALL,
    ]


_FINISHED_ROUND: Final = (
    "# Flow progress — feat_x   (engine: user_review, round 1)\n"
    "\n"
    "## Run mode\n"
    "- phases: parity=false, qa=false, docs=false\n"
    "- remote-skipped: none\n"
    "- graph-hash: {digest}\n"
    "\n"
    "## Fix planning\n"
    "- [x] R0. Untrusted input screened\n"
    "- [x] R1. Fix plan written & converged\n"
    "- [x] R2. Fix plan + source review committed\n"
    "## Fixing\n"
    "- [x] R3. All fix-plan findings implemented\n"
    "- [-] RU. UI-test plan updated for the fixes\n"
    "- [-] R4. QA passed\n"
    "- [x] RG. Run gates passed\n"
    "- [x] R5d. Docs phase resolved\n"
    "- [x] R5s. Post-user-review statistics resolved\n"
    "- [x] R5o. Improvement observations resolved\n"
    "- [x] R5c. Clarification digest resolved\n"
    "- [x] R5. Round complete\n"
)
_LABEL: Final = "# Task run (Phase D)\n"


_ROUND_LOG: Final = (
    _SETUP_PASSED,
    "[run-drive] phase user_review_fix_planning: resolved",
    "[run-drive] phase user_review_fixes: resolved",
    "[run-drive] phase user_review_ui_test_plan: resolved",
    "[run-drive] phase user_review_interactive_tests: resolved",
    "[run-drive] phase user_review_interactive_test_fixes: resolved",
    "[run-drive] phase user_review_run_gates: resolved",
    "[run-drive] phase user_review_docs_survey: resolved",
    "[run-drive] phase user_review_branch_statistics: resolved",
    "[run-drive] phase user_review_improvement_observations: resolved",
    "[run-drive] phase user_review_clarification_digest: resolved",
    "[run-drive] phase user_review_run_complete: resolved",
    "[run-drive] hand-off: next done",
)


def _plant_finished_round(tmp_path: Path) -> Path:
    """A repository whose committed ledger is a finished round's, with no end-of-run check."""
    root = tmp_path / "repo"
    _plant_repo(root)
    (root / _LEDGER).write_text(
        _FINISHED_ROUND.format(
            digest=run_digest(
                _FLOWS,
                (
                    "user_review_setup",
                    "user_review_fix_planning",
                    "user_review_fixes",
                    "user_review_ui_test_plan",
                    "user_review_interactive_tests",
                    "user_review_interactive_test_fixes",
                    "user_review_run_gates",
                    "user_review_docs_survey",
                    "user_review_branch_statistics",
                    "user_review_improvement_observations",
                    "user_review_clarification_digest",
                    "user_review_run_complete",
                ),
            )
        ),
        encoding="utf-8",
    )
    review = root / "state" / "user_reviews" / "feat_x_review.md"
    review.parent.mkdir()
    review.write_text("1. An observation\n", encoding="utf-8")
    index = review.with_name("feat_x_fix_plan.md")
    index.write_text("# Fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n", encoding="utf-8")
    commit(root, [root / _LEDGER, index], "fixture: the finished round")
    return root


def _round_argv(root: Path, log: Path) -> list[str]:
    argv = _argv(root, log)
    argv[argv.index("--engine") + 1] = "user_review"
    return argv


def _configure_end_of_run_check(root: Path, ran: Path) -> None:
    """One configured check, whose scripts create `ran` when either runs."""
    for name in ("check.sh", "fix.sh"):
        script = root / "bin" / name
        script.write_text(f'#!/usr/bin/env bash\ntouch "{ran}"\n', encoding="utf-8")
        script.chmod(0o755)
    config = json.loads((root / "devscene.config.json").read_text(encoding="utf-8"))
    config["endOfRunChecks"] = [{"name": "c", "check": "bin/check.sh", "fix": "bin/fix.sh"}]
    (root / "devscene.config.json").write_text(json.dumps(config), encoding="utf-8")


def test_a_finished_round_runs_its_end_of_run_check_and_hands_off_done_with_no_closing_label(
    tmp_path: Path,
) -> None:
    root = _plant_finished_round(tmp_path)
    ran = tmp_path / "check-ran"
    _configure_end_of_run_check(root, ran)
    log = tmp_path / "run.log"

    assert _main(_round_argv(root, log)) == (0, "consumed:\nnext: done\n", "")
    assert log.read_text(encoding="utf-8").splitlines() == [
        *_ROUND_LOG,
        "[checks-drive] c: running the check bin/check.sh",
    ]
    assert ran.exists()
    observed = (root / _OBSERVATIONS).read_text(encoding="utf-8")
    assert observed.startswith("# Run driver — ")
    assert _LABEL not in observed


def test_a_finished_round_with_no_check_configured_logs_no_check_line(tmp_path: Path) -> None:
    root = _plant_finished_round(tmp_path)
    log = tmp_path / "run.log"
    assert _main(_round_argv(root, log)) == (0, "consumed:\nnext: done\n", "")
    assert log.read_text(encoding="utf-8").splitlines() == list(_ROUND_LOG)


def test_a_task_runs_observations_end_with_the_closing_label(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, p1="x", p2="-", p3="x")
    assert _main(_argv(root, tmp_path / "run.log"))[0] == 0
    assert (root / _OBSERVATIONS).read_text(encoding="utf-8").endswith("\n\n" + _LABEL)


_OPEN_CHECKLIST: Final = "- [x] A document\n- [ ] Another document\n"
_TICKED_CHECKLIST: Final = "- [x] A document\n- [x] Another document\n"
_DOCS_DONE_LOG: Final = (_SETUP_PASSED, "[run-drive] hand-off: next done")


def _plant_docs_run(tmp_path: Path, checklist: str | None) -> Path:
    root = tmp_path / "repo"
    _plant_repo(root)
    (root / _LEDGER).unlink()
    if checklist is not None:
        path = root / _CHECKLIST
        path.parent.mkdir()
        path.write_text(checklist, encoding="utf-8")
        commit(root, [path], "fixture: the checklist")
    return root


def _docs_argv(root: Path, log: Path) -> list[str]:
    argv = _argv(root, log)
    argv[argv.index("--engine") + 1] = "docs"
    return argv


def _assert_a_docs_drive_wrote_no_record(root: Path) -> None:
    assert not (root / _OBSERVATIONS).exists()
    assert not (root / _LEDGER).exists()
    assert drive_record(_records(root)) == []


def test_a_finished_docs_run_runs_its_end_of_run_check_and_hands_off_done(tmp_path: Path) -> None:
    root = _plant_docs_run(tmp_path, _TICKED_CHECKLIST)
    ran = tmp_path / "check-ran"
    _configure_end_of_run_check(root, ran)
    log = tmp_path / "run.log"

    assert _main(_docs_argv(root, log)) == (0, "consumed:\nnext: done\n", "")
    assert log.read_text(encoding="utf-8").splitlines() == [
        *_DOCS_DONE_LOG,
        "[checks-drive] c: running the check bin/check.sh",
    ]
    assert ran.exists()
    _assert_a_docs_drive_wrote_no_record(root)


def test_a_finished_docs_run_with_no_check_configured_logs_no_check_line(tmp_path: Path) -> None:
    root = _plant_docs_run(tmp_path, _TICKED_CHECKLIST)
    log = tmp_path / "run.log"

    assert _main(_docs_argv(root, log)) == (0, "consumed:\nnext: done\n", "")
    assert log.read_text(encoding="utf-8").splitlines() == list(_DOCS_DONE_LOG)
    _assert_a_docs_drive_wrote_no_record(root)


def test_a_docs_run_with_an_open_entry_and_the_docs_phase_off_is_unfinished_and_runs_no_check(
    tmp_path: Path,
) -> None:
    root = _plant_docs_run(tmp_path, _OPEN_CHECKLIST)
    ran = tmp_path / "check-ran"
    _configure_end_of_run_check(root, ran)
    log = tmp_path / "run.log"

    assert _main(_docs_argv(root, log)) == (3, "stopped: unfinished\n", "")
    assert log.read_text(encoding="utf-8").splitlines() == [
        _SETUP_PASSED,
        "[catalog-drive] docs: the checklist's open entries stay open: phases.docs is not true",
    ]
    assert not ran.exists()
    _assert_a_docs_drive_wrote_no_record(root)


def test_a_docs_run_with_no_checklist_is_a_fault_naming_the_file(tmp_path: Path) -> None:
    root = _plant_docs_run(tmp_path, None)
    log = tmp_path / "run.log"
    cause = "no docs checklist at state/docs_catalog/feat_x_docs.md"

    assert _main(_docs_argv(root, log)) == (2, "", "run-driver: " + cause + "\n")
    assert log.read_text(encoding="utf-8").splitlines()[-1] == "[run-drive] " + cause
    assert not (root / _OBSERVATIONS).exists()
    assert drive_record(_records(root)) == []


def test_a_docs_run_without_the_documents_graph_is_a_fault_naming_the_file(tmp_path: Path) -> None:
    root = _plant_docs_run(tmp_path, _OPEN_CHECKLIST)
    flows = tmp_path / "flows"
    flows.mkdir()
    name = "docs_catalog_setup.graph.json"
    shutil.copyfile(_FLOWS / name, flows / name)
    log = tmp_path / "run.log"
    argv = _docs_argv(root, log)
    argv[argv.index("--flows") + 1] = str(flows)
    cause = f"no planning graph at {flows}/docs_catalog_documents.graph.json"

    assert _main(argv) == (2, "", "run-driver: " + cause + "\n")
    assert log.read_text(encoding="utf-8") == "[run-drive] " + cause + "\n"


def test_the_first_drive_records_and_commits_the_graph_hash(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, p1="x", p2="-", p3="x", recorded=None)
    log = tmp_path / "run.log"
    digest = run_digest(_FLOWS, _RUN_FLOWS)
    assert _main(_argv(root, log)) == (0, "consumed:\nnext: done\n", "")
    assert drive_record(_records(root)) == [
        "commit-on-branch.sh --artifact graph-hash",
        "commit-on-branch.sh --artifact ledger",
        "commit-on-branch.sh --artifact ledger-flip --entry P0",
        _OBSERVATIONS_CALL,
    ]
    ledger = (root / _LEDGER).read_text(encoding="utf-8")
    assert f"\n- skipped: none\n- graph-hash: {digest}\n\n## Planning\n" in ledger, ledger
    assert log.read_text(encoding="utf-8").splitlines() == [
        f"[run-drive] graph: recorded {digest}",
        _SETUP_PASSED,
        "[run-drive] phase task_plan_writing: resolved",
        "[run-drive] phase task_implementation: resolved",
        "[run-drive] phase task_parity_review: resolved",
        "[run-drive] phase task_architecture_review: resolved",
        "[run-drive] phase task_branch_review: resolved",
        "[run-drive] phase task_skeptic_review: resolved",
        "[run-drive] phase task_interactive_tests: resolved",
        "[run-drive] phase task_interactive_test_fixes: resolved",
        "[run-drive] phase task_run_gates: resolved",
        "[run-drive] phase task_docs_survey: resolved",
        "[run-drive] phase task_branch_statistics: resolved",
        "[run-drive] phase task_improvement_observations: resolved",
        "[run-drive] phase task_clarification_digest: resolved",
        "[run-drive] phase task_run_complete: resolved",
        "[run-drive] hand-off: next done",
    ]


def test_a_planted_kill_switch_is_a_clean_stop(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    (root / "state" / "AUTONOMOUS_STOP").write_text("", encoding="utf-8")
    log = tmp_path / "run.log"
    assert _main(_argv(root, log)) == (3, "stopped: kill-switch\n", "")
    assert log.read_text(encoding="utf-8").splitlines()[0] == (
        f"[plan-drive] halted: the global kill switch {root}/state/AUTONOMOUS_STOP is present"
    )
    observed = (root / _OBSERVATIONS).read_text(encoding="utf-8")
    assert "## The global kill switch ended the run\n" in observed
    assert drive_record(_records(root)) == [_OBSERVATIONS_CALL]


def test_a_refused_observations_commit_keeps_its_entries_beside_the_run_log(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    (root / "state" / "AUTONOMOUS_STOP").write_text("", encoding="utf-8")
    (root / "bin" / "commit-on-branch.sh").write_text(
        "#!/usr/bin/env bash\necho 'error: refused'\nexit 1\n", encoding="utf-8"
    )
    assert _main(_argv(root, tmp_path / "run.log")) == (3, "stopped: kill-switch\n", "")
    record = json.loads((tmp_path / "run.planning" / "observations.json").read_text("utf-8"))
    assert "## The global kill switch ended the run\n" in record["text"]


def test_a_graph_stop_answer_is_a_fault_with_its_detail(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, recorded=_OLD)
    pairs = root / _CLARIFICATIONS
    pairs.mkdir(parents=True)
    (pairs / "question_1.md").write_text(_CHANGE_QUESTION, encoding="utf-8")
    (pairs / "answer_1.md").write_text("stop\n", encoding="utf-8")
    log = tmp_path / "run.log"
    cause = (
        f"the run's graphs changed ({_OLD} to {run_digest(_FLOWS, _RUN_FLOWS)}) and the park was "
        "answered 'stop'"
    )
    assert _main(_argv(root, log)) == (2, "", "run-driver: " + cause + "\n")
    assert log.read_text(encoding="utf-8") == "[run-drive] " + cause + "\n"
    assert drive_record(_records(root)) == [_OBSERVATIONS_CALL]
    assert (root / _OBSERVATIONS).is_file()


def test_an_open_entry_no_row_runs_is_a_fault_naming_it(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, p1="x", p2="-", p3="x")
    with (root / _LEDGER).open("a", encoding="utf-8") as ledger:
        ledger.write("- [ ] Z9. An entry no row owns\n")
    log = tmp_path / "run.log"
    cause = "ledger entry 'Z9' is open, and no row of the 'task' engine runs it"
    assert _main(_argv(root, log)) == (2, "", "run-driver: " + cause + "\n")
    lines = log.read_text(encoding="utf-8").splitlines()
    assert lines[-1] == "[run-drive] " + cause
    assert not any("hand-off" in line for line in lines)


def test_a_graph_directory_without_the_graph_is_a_fault_naming_the_file(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    flows = tmp_path / "flows"
    flows.mkdir()
    # The setup graph is loaded first, so only the planning graph is left missing.
    shutil.copyfile(_FLOWS / "task_setup.graph.json", flows / "task_setup.graph.json")
    log = tmp_path / "run.log"
    cause = f"no planning graph at {flows}/task_plan_writing.graph.json"
    assert _main(_argv(root, log, flows=flows)) == (2, "", "run-driver: " + cause + "\n")
    assert log.read_text(encoding="utf-8") == "[run-drive] " + cause + "\n"


@pytest.mark.parametrize(
    ("kind", "consumed", "expected"),
    [
        ("handed_off", (), (0, "consumed:\nnext: done\n")),
        ("handed_off", (1, 3), (0, "consumed: 1 3\nnext: done\n")),
        ("unfinished", (), (3, "stopped: unfinished\n")),
        ("unfinished", (1,), (3, "stopped: unfinished\nconsumed: 1\n")),
        ("park", (), (3, "stopped: park\n")),
        ("pause", (), (3, "stopped: pause\n")),
        ("undelivered", (), (3, "stopped: undelivered\n")),
        ("stop", (), (3, "stopped: stop\n")),
        ("kill_switch", (1,), (3, "stopped: kill-switch\nconsumed: 1\n")),
        ("pause", (2,), (3, "stopped: pause\nconsumed: 2\n")),
        ("park", (1, 3), (3, "stopped: park\nconsumed: 1 3\n")),
        ("undelivered", (4,), (3, "stopped: undelivered\nconsumed: 4\n")),
        ("budget", (), (3, "stopped: budget\n")),
        ("budget", (2,), (3, "stopped: budget\nconsumed: 2\n")),
    ],
)
def test_each_outcome_answers_its_status_and_lines(
    kind: StopKind, consumed: tuple[int, ...], expected: tuple[int, str]
) -> None:
    assert answer(EngineOutcome(kind, consumed=consumed)) == expected


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        (EngineOutcome("park", held=(2,)), (3, "stopped: park\nheld: 2\n")),
        (
            EngineOutcome("park", consumed=(1,), held=(2, 4)),
            (3, "stopped: park\nconsumed: 1\nheld: 2 4\n"),
        ),
    ],
)
def test_a_park_names_the_pairs_it_holds_after_any_consumed_line(
    outcome: EngineOutcome, expected: tuple[int, str]
) -> None:
    assert answer(outcome) == expected


def test_the_module_runs_as_a_program_writing_to_the_real_stdout(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, p1="x", p2="-", p3="x")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "devscene_flow_host.commands.run_driver",
            *_argv(root, tmp_path / "run.log"),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode, result.stdout, result.stderr) == (
        0,
        "consumed:\nnext: done\n",
        "",
    )


def test_the_manifest_declares_the_console_script() -> None:
    manifest = tomllib.loads(_MANIFEST.read_text(encoding="utf-8"))
    assert (
        manifest["project"]["scripts"]["devscene-run-driver"]
        == "devscene_flow_host.commands.run_driver:main"
    )
