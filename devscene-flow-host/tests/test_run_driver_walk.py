"""The rule this file exists to enforce: `devscene-run-driver` walks the planning graph the host
routes, launching a round's three gates as one concurrent set that closes once, and a session
whose return it cannot take — a return failing its schema, a gate `PASS` whose schema-valid
`findings_file` is blank, no `init` event, or a round file with no verdict line,
on each of its three attempts — is held as `error` while its siblings run to their end, then
parks; one whose `init` event merely lacks declared tools is not refused, and is logged, the line
leaving out the `Glob` and `Grep` a session with `Bash` never has. A
converging walk's function nodes make one commit per artifact with its flip riding on it —
`plan-round --flip P1`, with QA `ui-test-plan --flip P2`, `task-plan --flip P3` — none carrying
`--push`, one `push-branch.sh --hold-workflows` before the walk and one after each commit, and on
the `no_ui` path a `ledger-flip --entry P2` between the round and the task plan; the hand-off
narrates the lines the retired `PlanningHooks` narrated, its skips included, under `[plan-drive] `,
byte for byte as the planning driver did. The setup row commits `ledger` and then
`ledger-flip --entry P0`, neither carrying `--push`, before the planning row's first
`push-branch.sh --hold-workflows`. A first drive records and commits the graph hash before the
setup row, and the driver's own lines — the record, each resolved row, the hand-off — are the only
`[run-drive] ` lines. A held session's `Launch` is paired with its usage record,
so the log carries no `no usage record for <node> (total-run timeout)` line. A hand-off logs
the `tasks_count` the writer's return object carries. This is the rule the retired
`cli/test/planning-driver-walk.test.mjs` held for `pd_drive`, re-said against the Python driver.

Each case runs `main --engine task` end to end over `cli/templates/scripts/flows` and a plugin
directory built under `tmp_path` from this checkout's `plugin/` — the manifest, the six planning
agents, their return schemas and the planning core, with the screen reviewer's definition, return
schema and dispatch block the setup row reads, copied from a read-only source. Every node
session is `fake_planning_agent.py`, behind an agent CLI planted under `tmp_path` that can hand the
fake a second plugin copy, so the fake and the driver read different contracts; the commit wrapper
is a fake logging each `--artifact` call and printing the return block, and the push and restore
scripts are `drive_scripts.py`'s fakes, recording every call in order. The ledger is seeded as the
run's `phases.qa` seeds it — `P2` `[-]` with QA off — and, but in the graph-hash case, already
carries the setup, planning, implementation, parity-review, architecture-review, branch-review,
skeptic-review, Run gates, docs-survey, branch-statistics, improvement-observations,
clarification-digest and run-complete graphs' `- graph-hash:` line
(`drive_scripts.py` → `run_digest`); the repository is on the run branch and carries the task
prompt, so the setup row passes. The ledger's `A` is `[x]`, its `A1.5g`, `A1.5f`, `E` and
`Dd` `[-]` and its `A2g`, `A2f`, `Bg`, `Bm`, `C`, three skeptic-review entries, `G`, `Ds`, `Do`,
`Dc` and `D` `[x]`, each of the three ticked reviews has a clean index in the seed commit
(`drive_scripts.py` → `plant_clean_review_indexes`), and the fake wrapper
writes a finished story index on its `task-plan` call (`drive_scripts.py` →
`finished_index_on_task_plan`), so every row after planning is resolved and a converging walk hands
off `done`. Every
expected literal — a wrapper call, a prompt's first line, a `held:`
section, a log line — is written here, never read from the graph or the code under test.

Every case sets `PD_BACKOFF_SECS=0`, so a held case's retries go out with no backoff; the
60-second default and ceiling are held by `tests/test_run_control.py`.

Deliberately not covered:
- Parks for questions, stops, retries on their own and observations:
  `tests/test_run_driver_control.py`.
- The return fields the hand-off reads: `tests/test_driver_return_fields.py`.
"""

import io
import json
import os
import shlex
import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.commands.run_driver import main
from drive_scripts import (
    drive_record,
    finished_index_on_task_plan,
    plant_clean_review_indexes,
    plant_drive_scripts,
    return_block,
    run_digest,
)
from fake_planning_agent import plant, read_calls

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_SOURCE_PLUGIN: Final = _CHECKOUT / "plugin"
_FLOWS: Final = _CHECKOUT / "cli" / "templates" / "scripts" / "flows"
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
_BRANCH: Final = "feat_x"
_PLANNING_AGENTS: Final = (
    "task-plan-writer",
    "business-parity-reviewer",
    "architecture-reviewer",
    "task-plan-reviewer",
    "ui-tests-plan-writer",
    "ui-tests-plan-reviewer",
)
_CORE: Final = "instructions/task_plan_writing_instructions_core.md"
_SCREEN_FILES: Final = (
    "agents/prompt-injection-reviewer.md",
    "schemas/prompt-injection-reviewer.return.json",
    "instructions/prompt_injection_screen.md",
)
_WRITER: Final = "task-plan-writer"
_GATES: Final = ("business-parity-reviewer", "architecture-reviewer", "task-plan-reviewer")
_LEDGER: Final = "devscene/flow_progress/feat_x_progress.md"
_PROMPT: Final = "devscene/task_prompts/feat_x_task_prompt.md"
_STORY_INDEX: Final = "devscene/story_plans/feat_x_story_plan.md"
_HANDED_OFF: Final = "consumed:\nnext: done\n"
_QUESTION: Final = "devscene/clarifications/feat_x/question_1.md"
_LEDGER_TEMPLATE: Final = (
    "# Flow progress — feat_x   (engine: task)\n"
    "\n"
    "## Run mode\n"
    "Source: devscene/task_prompts/feat_x_task_prompt.md → `### Run mode`\n"
    "- skipped: none\n"
    "- phases: parity=true, qa={qa}, docs=false\n"
    "- remote-skipped: {remote_skipped}\n"
    "{hash_line}"
    "\n"
    "## Planning\n"
    "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    "- [ ] P1. Task plan converged (business_parity + architecture + task-plan-reviewer all PASS)\n"
    "- [{p2}] P2. UI-test plan converged (ui-tests-plan-reviewer PASS) — or no_ui\n"
    "- [ ] P3. Plans committed & pushed (story index + per-task dir + UI-test plan)\n"
    "\n"
    "## Implementation\n"
    "- [x] A.      Tasks implemented (story-index readiness all [x])\n"
    "- [-] A1.5g.  Branch parity review resolved (index committed, with or without findings)\n"
    "- [-] A1.5f.  Parity findings fixed (findings index all [x], or listing none)\n"
    "- [x] A2g.    Branch architecture review resolved (index committed, with or without "
    "findings)\n"
    "- [x] A2f.    Architecture findings fixed (findings index all [x], or listing none)\n"
    "- [x] Bg.     Branch review generated & committed\n"
    "- [x] Bm.     Review-plan meta-review PASS (B.2)\n"
    "- [x] C.      Code-review findings fixed\n"
    "- [x] C2g.    Skeptic review resolved\n"
    "- [x] C2m.    Skeptic meta-review PASS\n"
    "- [x] C2f.    Skeptic findings fixed\n"
    "- [-] E.      QA passed\n"
    "- [x] G.      Run gates passed\n"
    "- [-] Dd.     Docs phase resolved (docs committed, nothing to write, or failed with the "
    "cause logged)\n"
    "- [x] Ds.     Branch statistics resolved (committed & pushed, or none written with the "
    "cause logged)\n"
    "- [x] Do.     Improvement observations resolved (committed & pushed, none to write, or "
    "failed with the cause logged)\n"
    "- [x] Dc.     Clarification digest resolved (committed & pushed, nothing to digest, or "
    "failed with the cause logged)\n"
    "- [x] D.      Run complete (completion check passed; the Done summary follows)\n"
)
_GIT_IDENTITY: Final = (
    "-c",
    "user.name=fixture",
    "-c",
    "user.email=fixture@example.invalid",
    "-c",
    "commit.gpgsign=false",
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


@dataclass(frozen=True)
class Drive:
    status: int
    stdout: str
    stderr: str
    calls: list[dict[str, object]]
    wrapper: list[str]
    stamps: list[tuple[int, str]]
    log: list[str]
    repo: Path
    scripts: list[str]


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *_GIT_IDENTITY, "-C", str(repo), *args], check=True, capture_output=True)


def _ledger_text(*, qa: bool, recorded: bool) -> str:
    hash_line = f"- graph-hash: {run_digest(_FLOWS, _RUN_FLOWS)}\n" if recorded else ""
    return _LEDGER_TEMPLATE.format(
        qa="true" if qa else "false",
        remote_skipped="qa" if qa else "none",
        hash_line=hash_line,
        p2=" " if qa else "-",
    )


def _plant_repo(tmp_path: Path, *, qa: bool = False, recorded: bool = True) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "devscene.config.json").write_text(
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "devscene",
                "scriptsDir": "bin",
                "phases": {"parity": True, "qa": qa},
            }
        ),
        encoding="utf-8",
    )
    for relative, text in (
        (_LEDGER, _ledger_text(qa=qa, recorded=recorded)),
        (_PROMPT, "# Task prompt\n\nAdd a fixture feature.\n"),
    ):
        path = repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    wrapper = repo / "bin" / "commit-on-branch.sh"
    wrapper.parent.mkdir()
    calls = shlex.quote(str(tmp_path / "wrapper-calls.log"))
    stamps = shlex.quote(str(tmp_path / "wrapper-stamps.log"))
    clock = f"{shlex.quote(sys.executable)} -c 'import time; print(time.time_ns())'"
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'args=("$@")\n'
        'call="${args[*]:3}"\n'
        f"printf '%s\\n' \"$call\" >>{calls}\n"
        f'printf \'%s %s\\n\' "$({clock})" "$call" >>{stamps}\n'
        + finished_index_on_task_plan(_STORY_INDEX)
        + return_block(_LEDGER, tmp_path / "scripts")
        + "exit 0\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    plant_drive_scripts(wrapper.parent, tmp_path / "scripts", branch=_BRANCH)
    reviews = plant_clean_review_indexes(repo, _BRANCH)
    _git(repo, "init", "-q", "-b", _BRANCH)
    _git(
        repo,
        "add",
        "--",
        "devscene.config.json",
        _LEDGER,
        _PROMPT,
        *reviews,
        "bin/commit-on-branch.sh",
        "bin/push-branch.sh",
        "bin/restore-run-copy.sh",
    )
    _git(repo, "commit", "-q", "-m", "fixture: seed")
    return repo


def _plant_plugin(directory: Path) -> Path:
    for relative in (
        ".claude-plugin/plugin.json",
        _CORE,
        *(f"agents/{agent}.md" for agent in _PLANNING_AGENTS),
        *(f"schemas/{agent}.return.json" for agent in _PLANNING_AGENTS),
        *_SCREEN_FILES,
    ):
        target = directory / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(_SOURCE_PLUGIN / relative, target)
    return directory


def _plant_agent_cli(tmp_path: Path, returns: dict[str, object], fake_plugin: Path | None) -> Path:
    directory = tmp_path / "agent"
    directory.mkdir()
    script = {"calls_log": str(directory / "calls.jsonl"), "returns": returns}
    command = " ".join(shlex.quote(word) for word in plant(directory, script))
    if fake_plugin is None:
        body = f'exec {command} "$@"\n'
    else:
        body = (
            "args=()\n"
            'while [ "$#" -gt 0 ]; do\n'
            '  if [ "$1" = --plugin-dir ]; then\n'
            f'    args+=("$1" {shlex.quote(str(fake_plugin))}); shift 2; continue\n'
            "  fi\n"
            '  args+=("$1"); shift\n'
            "done\n"
            f'exec {command} "${{args[@]}}"\n'
        )
    cli = directory / "agent-cli"
    cli.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    cli.chmod(0o755)
    return cli


def _drive(
    tmp_path: Path,
    returns: dict[str, object] | None = None,
    *,
    fake_plugin_edit: Callable[[Path], None] | None = None,
    repo_files: dict[str, str] | None = None,
    qa: bool = False,
    recorded: bool = True,
) -> Drive:
    repo = _plant_repo(tmp_path, qa=qa, recorded=recorded)
    for relative, text in (repo_files or {}).items():
        (repo / relative).write_text(text, encoding="utf-8")
    plugin = _plant_plugin(tmp_path / "plugin")
    fake_plugin = None
    if fake_plugin_edit is not None:
        fake_plugin = _plant_plugin(tmp_path / "fake-plugin")
        fake_plugin_edit(fake_plugin)
    cli = _plant_agent_cli(tmp_path, returns or {}, fake_plugin)
    log = tmp_path / "run.log"
    out, err = io.StringIO(), io.StringIO()
    status = main(
        [
            "--engine",
            "task",
            "--branch",
            _BRANCH,
            "--worktree",
            str(repo),
            "--main-repo",
            str(repo),
            "--plugin-dir",
            str(plugin),
            "--flows",
            str(_FLOWS),
            "--log",
            str(log),
            "--formatter",
            "true",
            "--",
            str(cli),
        ],
        stdout=out,
        stderr=err,
    )
    calls_log = tmp_path / "wrapper-calls.log"
    stamps_log = tmp_path / "wrapper-stamps.log"
    stamps: list[tuple[int, str]] = []
    if stamps_log.exists():
        for line in stamps_log.read_text(encoding="utf-8").splitlines():
            stamp, _, call = line.partition(" ")
            stamps.append((int(stamp), call))
    return Drive(
        status=status,
        stdout=out.getvalue(),
        stderr=err.getvalue(),
        calls=read_calls(tmp_path / "agent" / "calls.jsonl"),
        wrapper=calls_log.read_text(encoding="utf-8").splitlines() if calls_log.exists() else [],
        stamps=stamps,
        log=log.read_text(encoding="utf-8").splitlines() if log.exists() else [],
        repo=repo,
        scripts=drive_record(tmp_path / "scripts"),
    )


def _of(drive: Drive, agent: str) -> list[dict[str, object]]:
    return [call for call in drive.calls if call["agent"] == agent]


def _time(call: dict[str, object], key: str) -> int:
    value = call[key]
    assert isinstance(value, int)
    return value


def _show(drive: Drive) -> str:
    return "\n".join(
        [f"status {drive.status}", drive.stdout, drive.stderr, *drive.wrapper, *drive.log]
    )


def test_a_full_walk_revises_once_and_hands_off(tmp_path: Path) -> None:
    drive = _drive(
        tmp_path,
        {"architecture-reviewer": [{"return": {"outcome": "FAIL", "must_fix_count": 1}}]},
    )
    assert (drive.status, drive.stdout, drive.stderr) == (0, _HANDED_OFF, ""), _show(drive)

    assert drive.wrapper[:5] == [
        "ledger",
        "ledger-flip --entry P0",
        "plan-round --round 0",
        "plan-round --round 1 --flip P1",
        "task-plan --flip P3",
    ], _show(drive)
    assert drive.wrapper.count("plan-round --round 0") == 1
    assert drive.wrapper.count("plan-round --round 1 --flip P1") == 1
    assert drive.wrapper.count("task-plan --flip P3") == 1
    assert [call for call in drive.wrapper if call.startswith("ledger-flip")] == [
        "ledger-flip --entry P0"
    ], _show(drive)

    ledger = (drive.repo / _LEDGER).read_text(encoding="utf-8").splitlines()
    assert any(line.startswith("- [x] P1. ") for line in ledger), ledger
    assert any(line.startswith("- [x] P3. ") for line in ledger), ledger

    writers = _of(drive, _WRITER)
    assert len(writers) == 2
    # `judge_session` resolves each `findings_file` against the session's working directory.
    repo = drive.repo.resolve()
    assert str(writers[1]["prompt"]).split("\n")[0] == (
        f"Revise the task plan per findings at "
        f"{repo}/devscene/business_parity_reviews/feat_x/review_0.md, "
        f"{repo}/devscene/architecture_reviews/feat_x/review_0.md, "
        f"{repo}/devscene/task_plan_reviews/feat_x/review_0.md."
    )
    for gate in _GATES:
        assert len(_of(drive, gate)) == 2, gate


def test_a_converging_first_drive_records_the_graph_hash_and_narrates_the_same_hand_off(
    tmp_path: Path,
) -> None:
    drive = _drive(tmp_path, recorded=False)
    assert (drive.status, drive.stdout, drive.stderr) == (0, _HANDED_OFF, ""), _show(drive)
    # The `qa` phase is off, so the UI loop is skipped: no `ui-test-plan` commit, no `P2` flip.
    # `graph-hash` is the gate's, before the setup row. The plan writer's return created
    # `run-reports` during the planning row, so the row's own record commit follows its last
    # commit; this wrapper commits nothing, so the command's flush, `observations` and then
    # `run-reports`, commits the record again after.
    assert drive.wrapper == [
        "graph-hash",
        "ledger",
        "ledger-flip --entry P0",
        "plan-round --round 0 --flip P1",
        "task-plan --flip P3",
        "run-reports --push",
        "observations --push",
        "run-reports --push",
    ], _show(drive)
    # The drive start narrates its publish before the walk is entered.
    assert [line for line in drive.log if line.startswith("[plan-drive] ")] == [
        "[plan-drive] publish: pushed",
        "[plan-drive] CONVERGED: feat_x — planning handed off",
        "[plan-drive] tasks_count: 1",
        "[plan-drive] story index: devscene/story_plans/feat_x_story_plan.md",
        "[plan-drive] per-task files: devscene/task_plans/feat_x/",
        "[plan-drive] ui_test: QA phase not enabled",
        "[plan-drive] passed without dispatch: ui_writer skipped;",
        "[plan-drive] 📌 Dispatch additions: none",
    ], _show(drive)
    assert [line for line in drive.log if line.startswith("[setup-drive] ")] == [
        "[setup-drive] setup: passed"
    ], _show(drive)
    assert [line for line in drive.log if line.startswith("[run-drive] ")] == [
        f"[run-drive] graph: recorded {run_digest(_FLOWS, _RUN_FLOWS)}",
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
    ], _show(drive)


def _push(drive: Drive) -> str:
    return f"push-branch.sh --hold-workflows {drive.repo}"


def test_a_converging_drive_with_qa_makes_two_convergence_commits_each_followed_by_a_push(
    tmp_path: Path,
) -> None:
    drive = _drive(tmp_path, qa=True)
    assert (drive.status, drive.stdout, drive.stderr) == (0, _HANDED_OFF, ""), _show(drive)
    assert drive.scripts == [
        "commit-on-branch.sh --artifact ledger",
        "commit-on-branch.sh --artifact ledger-flip --entry P0",
        _push(drive),
        f"restore-run-copy.sh {drive.repo}",
        "commit-on-branch.sh --artifact plan-round --round 0 --flip P1",
        _push(drive),
        "commit-on-branch.sh --artifact ui-test-plan --flip P2",
        _push(drive),
        "commit-on-branch.sh --artifact task-plan --flip P3",
        _push(drive),
        "commit-on-branch.sh --artifact run-reports --push",
        "commit-on-branch.sh --artifact observations --push",
        "commit-on-branch.sh --artifact run-reports --push",
    ], _show(drive)
    ledger = (drive.repo / _LEDGER).read_text(encoding="utf-8").splitlines()
    for entry in ("P1", "P2", "P3"):
        assert any(line.startswith(f"- [x] {entry}. ") for line in ledger), ledger


def test_a_no_ui_drive_commits_the_p2_flip_alone_between_the_round_and_the_task_plan(
    tmp_path: Path,
) -> None:
    drive = _drive(
        tmp_path,
        {"ui-tests-plan-writer": [{"return": {"outcome": "no_ui", "reason": "no UI change"}}]},
        qa=True,
    )
    assert (drive.status, drive.stdout, drive.stderr) == (0, _HANDED_OFF, ""), _show(drive)
    assert drive.scripts == [
        "commit-on-branch.sh --artifact ledger",
        "commit-on-branch.sh --artifact ledger-flip --entry P0",
        _push(drive),
        f"restore-run-copy.sh {drive.repo}",
        "commit-on-branch.sh --artifact plan-round --round 0 --flip P1",
        _push(drive),
        "commit-on-branch.sh --artifact ledger-flip --entry P2",
        _push(drive),
        "commit-on-branch.sh --artifact task-plan --flip P3",
        _push(drive),
        "commit-on-branch.sh --artifact run-reports --push",
        "commit-on-branch.sh --artifact observations --push",
        "commit-on-branch.sh --artifact run-reports --push",
    ], _show(drive)


def test_a_rounds_gates_run_as_one_set_that_closes_once_after_its_last_gate(
    tmp_path: Path,
) -> None:
    drive = _drive(
        tmp_path,
        {
            "business-parity-reviewer": [{"sleep": 1.0}],
            "architecture-reviewer": [{"sleep": 0.4}],
            "task-plan-reviewer": [{"sleep": 0.4}],
        },
    )
    assert (drive.status, drive.stdout) == (0, _HANDED_OFF), _show(drive)
    round_0 = [_of(drive, gate)[0] for gate in _GATES]
    assert max(_time(call, "start") for call in round_0) < min(
        _time(call, "end") for call in round_0
    ), round_0
    commit_0 = "plan-round --round 0 --flip P1"
    assert [call for _, call in drive.stamps].count(commit_0) == 1, _show(drive)
    closed = next(stamp for stamp, call in drive.stamps if call == commit_0)
    assert closed > max(_time(call, "end") for call in round_0)


_NO_VERDICT_FILE: Final = "no-verdict-round-file.md"


@pytest.mark.parametrize(
    ("agent", "node", "entries", "reason"),
    [
        pytest.param(
            "task-plan-reviewer",
            "plan_review",
            [{"return": {"outcome": "PASS", "stray": True}}] * 3,
            "the return fails its schema: ",
            id="schema",
        ),
        pytest.param(
            "architecture-reviewer",
            "architecture_review",
            # One space meets the schema's `minLength` 1, so the driver's own check refuses it.
            [{"return": {"outcome": "PASS", "findings_file": " "}}] * 3,
            "PASS carries no findings_file",
            id="no-findings-file",
        ),
        pytest.param(
            "business-parity-reviewer",
            "business_parity_review",
            [{"no_init": True}] * 3,
            "the agent did not resolve: no init event",
            id="no-init",
        ),
        pytest.param(
            "task-plan-reviewer",
            "plan_review",
            [{"return": {"outcome": "PASS", "findings_file": _NO_VERDICT_FILE}}] * 3,
            "the round file was refused: no single verdict line",
            id="no-verdict-line",
        ),
    ],
)
def test_a_session_the_driver_cannot_take_is_held_while_its_siblings_finish_then_parks(
    tmp_path: Path,
    agent: str,
    node: str,
    entries: list[dict[str, object]],
    reason: str,
) -> None:
    siblings = [gate for gate in _GATES if gate != agent]
    returns: dict[str, object] = {agent: entries}
    for sibling in siblings:
        returns[sibling] = [{"sleep": 1.0}]
    drive = _drive(
        tmp_path,
        returns,
        repo_files={_NO_VERDICT_FILE: "# review\n"},
    )

    assert (drive.status, drive.stdout) == (3, "stopped: park\n"), _show(drive)
    held = _of(drive, agent)
    assert len(held) == 3, _show(drive)
    for sibling in siblings:
        calls = _of(drive, sibling)
        assert len(calls) == 1, sibling
        assert _time(held[0], "end") < _time(calls[0], "end"), sibling
    assert len(_of(drive, _WRITER)) == 1, "nothing dispatched after the park"

    question = (drive.repo / _QUESTION).read_text(encoding="utf-8")
    heading = f"\n### `{node}` — error\n\n- agent: `{agent}`\n- reason: "
    assert heading in question, question
    assert question.split(heading, 1)[1].startswith(reason), question
    assert not (drive.repo / "devscene/clarifications/feat_x/question_2.md").exists()
    timeouts = [line for line in drive.log if "no usage record for" in line]
    assert timeouts == [], _show(drive)


def _withhold_edit_glob_and_grep(plugin: Path) -> None:
    path = plugin / "agents" / "task-plan-writer.md"
    declared = "tools: Read, Write, Edit, Bash, Glob, Grep, mcp__devscene-docs__search_docs\n"
    text = path.read_text(encoding="utf-8")
    assert declared in text
    path.write_text(
        text.replace(declared, "tools: Read, Write, Bash, mcp__devscene-docs__search_docs\n"),
        encoding="utf-8",
    )


def test_a_hand_off_logs_the_writers_tasks_count_and_a_withheld_tool_is_logged_not_refused(
    tmp_path: Path,
) -> None:
    drive = _drive(
        tmp_path,
        {
            _WRITER: [
                {
                    "return": {
                        "outcome": "returned",
                        "story_file": "story.md",
                        "task_files_dir": "tasks/",
                        "tasks_count": 3,
                        "story_points_total": 1,
                    }
                }
            ]
        },
        fake_plugin_edit=_withhold_edit_glob_and_grep,
    )
    assert (drive.status, drive.stdout) == (0, _HANDED_OFF), _show(drive)
    assert "[plan-drive] tasks_count: 3" in drive.log, _show(drive)
    assert (
        "[plan-drive] #1 plan_writer (task-plan-writer): the init event lacks declared tools "
        "[Edit] (a lacking tool is never refused)"
    ) in drive.log, _show(drive)
    assert len(_of(drive, _WRITER)) == 1
    assert "task-plan --flip P3" in drive.wrapper, _show(drive)
