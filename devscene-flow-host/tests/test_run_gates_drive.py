"""The rule this file exists to enforce: the shipped `task_run_gates` graph, driven through
`host/run_gates_run.py` → `run_gates_row` over a planted repository, takes every route
`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` and
`### G.1 Run the gates` settle — a pass commits `G` `[x]` then pushes; a complete round 1
launches round 2; a refusal parks until answered, and never reaches the run copy's own suite;
PAUSE tries to end the round and a resumed drive launches it again; STOP tries to end the round and
halts; a run that never starts is relaunched once, then parks. And `### G.2 Write and
review the test fix plan` through `### G.3 Commit the test fix plan`, run by the driver: a `fail`
below the cap writes, gates, commits and pushes the plan; a gate `FAIL` revises against its
findings file; a gate `PASS`, with no finding or with none above Should Fix, commits its saved
review with the plan and revises nothing; a `fixable: 0` plan is committed, pushed and parked, and
the park answered is written in answer mode, committed and followed by the next round's gates. That
park names the round and index just committed: on round 1, on a later round, and where an
answered question keeps the index pending an answer — the answer-mode write left out its
`Park answer consumed:` line, or an earlier answered park quotes the index path. A writer return
with no index parks quoting the failed check.

And `### G.4 Fix loop` and `### G.5 Re-run, and the round cap`, run by the driver too: each open
finding of the committed plan gets one `layer-implementer` session, one commit and one push, in the
plan's order, and with none open the next round's gates run; a later round that fails gets its own
plan, and its findings their own files; an `already_passing` return is closed by a commit that
requires no work file; a tracked plan with an open entry is fixed before any launch; a drive halted
by STOP or PAUSE after a finding's commit resumes at the next open finding; a finding's `blocker`
parks once, naming the finding with its round, and its answer reaches that finding alone. A finding
whose commit twice finds no work file parks the same way, and its answer reaches its next
implementer. A `fail` at the round cap writes no plan and parks, naming the logs that exist; once
answered, the round is launched again, and parks again on a `fail` or ticks `G` on a pass.

With every launch answering `in-session`, the run copy's own suite, planted through `plant_suite`,
runs each round to the same ends: fail, plan, fix, next round and pass in one drive; the round-cap
park; a park on the suite's refusal, whose answer starts the round again; and, after a STOP during
the round, a live round joined or a finished one's verdict taken, neither started again. The other
suites test the parts; this one shows them composed.

The graph is the real `cli/templates/scripts/flows/task_run_gates.graph.json` and the prompts the
real `plugin/` core, both read only. The worktree is a `git init` repository under `tmp_path` with
its `devscene.config.json` and ledger committed; the main checkout's launcher is planted through
`fake_launcher.plant_launcher`, its commit wrapper is a stub that commits the ledger, the `--plan`
index with its per-finding and `--extra` folders, or, with `--unit review_item`, the index with its
`--id` entry ticked and the work files under `cli/`; its push and restore scripts are stubs. The
three log their argv to one `calls.log`, with `PD_GATE_POLL_SECS=0`. Every node session is
`fake_planning_agent.py`. PAUSE and STOP are planted by the narrator: when the gates heartbeat is
narrated, so each lands at the wait's first poll, or when a finding's commit is. The process table
is `_empty_process_table`, never the host's `ps`: the fake launcher starts no supervisor. Every
expected line is a literal written from the task plan's rules, never taken from the output of the
code under test, and no case asserts a duration.

Deliberately not covered:
- A real `bwrap` round: the launcher is the fake; a sandboxed round is recorded by hand from a
  real run.
- The watcher's stall watchdog (`autonomous-watcher.sh` → `check_stalled_runs`): a real run's.
- A GitHub job's budget stop: a real run's, recorded by hand.
"""

import asyncio
import json
import os
from collections.abc import Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

import fake_launcher
from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.gate_rounds import GateRound, resolve_gate_round
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.phases import RUN_GATES_PHASE, table_graph_files
from devscene_flow_host.host.run_gates_run import (
    RunGatesOutcome,
    RunGatesRequest,
    run_gates_row,
)
from devscene_flow_host.records.review_park import ReviewParkPair
from drive_scripts import run_digest
from fake_launcher import LauncherStep
from fake_planning_agent import plant as plant_agent
from fake_planning_agent import read_calls
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _ROOT / "cli" / "templates" / "scripts" / "flows"
_GRAPH: Final = _FLOWS / "task_run_gates.graph.json"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_CONFIG_REL: Final = "devscene.config.json"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_LEDGER: Final = "# Flow progress\n\n- [x] C. Code review\n- [ ] G.      Run gates passed\n"
_TICKED: Final = "# Flow progress\n\n- [x] C. Code review\n- [x] G.      Run gates passed\n"
_INDEX_1: Final = "harness-runs/test_fix_plans/feat_x_task_round_1.md"
_INDEX_2: Final = "harness-runs/test_fix_plans/feat_x_task_round_2.md"
_LEAD: Final = "# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\nEach entry opens `[ ]`.\n\n"
_OPEN: Final = f"{_LEAD}1. [ ] **Finding 1** — a _(layer: cli)_\n\n## Must Fix\n\n### 1. a\n"
_DONE: Final = f"{_LEAD}1. [x] **Finding 1** — a _(layer: cli)_\n\n## Must Fix\n\n### 1. a\n"
# Two findings whose ids differ from their positions.
_TWO_HEADINGS: Final = "\n## Must Fix\n\n### 1. a\n\n### 3. c\n"
_OPEN_TWO: Final = (
    f"{_LEAD}1. [ ] **Finding 3** — c _(layer: cli)_\n2. [ ] **Finding 1** — a _(layer: cli)_\n"
    f"{_TWO_HEADINGS}"
)
_HALF_TWO: Final = (
    f"{_LEAD}1. [x] **Finding 3** — c _(layer: cli)_\n2. [ ] **Finding 1** — a _(layer: cli)_\n"
    f"{_TWO_HEADINGS}"
)
_DONE_TWO: Final = (
    f"{_LEAD}1. [x] **Finding 3** — c _(layer: cli)_\n2. [x] **Finding 1** — a _(layer: cli)_\n"
    f"{_TWO_HEADINGS}"
)
_NOT_FIXABLE: Final = (
    "# Index\n\nfixable: 0\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
)
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_SUBJECT: Final = "chore: Flow progress G for feat_x"
_FAIL: Final = "fail harness-runs/test_run_logs/feat_x/task_round_1.log"
_FAIL_2: Final = "fail harness-runs/test_run_logs/feat_x/task_round_2.log"
_FAIL_5: Final = "fail harness-runs/test_run_logs/feat_x/task_round_5.log"
_UNSANDBOXED: Final = (
    "G: the main checkout's profile has the sandbox off; the driver runs {label} unsandboxed"
)
_PARKED: Final = "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
_TITLE_1: Final = "# Phase G round 1: nothing on the test fix plan is the branch's to fix"
_REVIEWS_1: Final = "harness-runs/test_fix_plan_reviews/feat_x_task_round_1/"
_PLAN_SUBJECT: Final = "chore: add code review for feat_x"
_PLAN_COMMIT: Final = f"--unit review_plan_file --plan {_INDEX_1} --extra {_REVIEWS_1}"
_PLAN_COMMITTED: Final = f"G: round 1's test fix plan committed: {_SHA} {_PLAN_SUBJECT}"
_WRITE_BEAT: Final = "[G · test-fix-plan · iter 0] → test-fix-plan-writer"
_ARCH_BEAT: Final = "[G · test-fix-plan · arch · iter 0] → architecture-reviewer"
_PLAN_COMMIT_2: Final = (
    f"--unit review_plan_file --plan {_INDEX_2} "
    "--extra harness-runs/test_fix_plan_reviews/feat_x_task_round_2/"
)
_FIX_LINE: Final = "G: round 1's test fix plan has open findings; the driver fixes them"
_ITEM_1_BEAT: Final = "[G · Item 1 · cli · iter 0] → layer-implementer"
_ITEM_2_BEAT: Final = "[G · Item 2 · cli · iter 0] → layer-implementer"
_PUBLISHED: Final = "publish: pushed"
_ROUND_2_PASSES: Final = (
    "G: round 2 runs its gates",
    "[G · gates · round 2] → run-test-suite.sh",
    "[G · gates · round 2] pass",
    f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
)
_LOGS: Final = "harness-runs/test_run_logs/feat_x"
_INDEX_4: Final = "harness-runs/test_fix_plans/feat_x_task_round_4.md"
_CAP_TITLE: Final = "# Phase G round 5: the gates failed at the round cap of 5"
_QUESTION_1: Final = "harness-runs/clarifications/feat_x/question_1.md"
_ANSWER_1: Final = "harness-runs/clarifications/feat_x/answer_1.md"
_QUESTION_2: Final = "harness-runs/clarifications/feat_x/question_2.md"
_ANSWER_2: Final = "harness-runs/clarifications/feat_x/answer_2.md"
_ANSWERED: Final = (
    "Park answer consumed: harness-runs/clarifications/feat_x/question_1.md + "
    "harness-runs/clarifications/feat_x/answer_1.md\n"
)
# With `--unit review_item` the stub exits 5 on `--require-work` with no changed file under `cli/`;
# otherwise it ticks the `--id` entry and commits the index with those files. Any other `--plan`
# call commits the index with its per-finding folder and the `--extra` folder, each skipped when
# absent, under G.3's fixed subject; any other call commits the ledger.
_WRAPPER: Final = (
    "#!/usr/bin/env bash\n"
    'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
    'printf \'commit %s\\n\' "$*" >>"$here/calls.log"\n'
    'unit=""\n'
    'plan=""\n'
    'extra=""\n'
    'id=""\n'
    'require_work=""\n'
    'previous=""\n'
    'for word in "$@"; do\n'
    '  if [ "$previous" = --unit ]; then unit="$word"; fi\n'
    '  if [ "$previous" = --plan ]; then plan="$word"; fi\n'
    '  if [ "$previous" = --extra ]; then extra="$word"; fi\n'
    '  if [ "$previous" = --id ]; then id="$word"; fi\n'
    '  if [ "$word" = --require-work ]; then require_work=1; fi\n'
    '  previous="$word"\n'
    "done\n"
    'g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@" >&2; }\n'
    'if [ "$unit" = review_item ]; then\n'
    '  work="$(git status --porcelain --untracked-files=all -- cli)"\n'
    '  if [ -n "$require_work" ] && [ -z "$work" ]; then\n'
    "    echo 'error: no work file'\n"
    "    exit 5\n"
    "  fi\n"
    '  subject="fix: Test fix $id"\n'
    '  entry="\\*\\*Finding $id\\*\\* — "\n'
    '  sed "s/^\\([0-9]*\\. \\)\\[ \\] \\($entry\\)/\\1[x] \\2/" "$plan" >"$here/ticked.md"\n'
    '  cat "$here/ticked.md" >"$plan"\n'
    '  g add -- "$plan"\n'
    '  if [ -n "$work" ]; then g add -- cli; fi\n'
    '  printf \'plan_flipped: %s\\n\' "$(grep "^[0-9]*\\. \\[x\\] $entry" "$plan")"\n'
    'elif [ -n "$plan" ]; then\n'
    f"  subject='{_PLAN_SUBJECT}'\n"
    '  g add -- "$plan"\n'
    '  if [ -d "${plan%.md}" ]; then g add -- "${plan%.md}"; fi\n'
    '  if [ -d "$extra" ]; then g add -- "$extra"; fi\n'
    "else\n"
    f"  subject='{_SUBJECT}'\n"
    f"  g add -- {_LEDGER_REL}\n"
    "fi\n"
    'g commit -q -m "$subject"\n'
    f"printf 'commit_sha: {_SHA}\\nsubject: %s\\nfiles_committed: 1\\n' \"$subject\"\n"
)
_PUSH: Final = """#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
printf 'push %s\\n' "$*" >>"$here/calls.log"
"""
_RESTORE: Final = """#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
printf 'restore %s\\n' "$*" >>"$here/calls.log"
echo 'restored: none'
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _executable(path: Path, text: str) -> None:
    _write(path, text).chmod(0o755)


def _setup(
    tmp_path: Path, script: Sequence[LauncherStep], *, ledger_text: str = _LEDGER
) -> tuple[Path, Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "copy"
    config = _write(
        worktree / _CONFIG_REL,
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": _STATE,
                "scriptsDir": "scripts",
                "layers": [{"name": "cli", "path": "cli", "conventions": "c.md"}],
            }
        ),
    )
    ledger = _write(worktree / _LEDGER_REL, ledger_text)
    git(worktree, "init", "-q", "-b", _BRANCH)
    commit(worktree, [config, ledger], "plant the run copy")
    record = fake_launcher.plant_launcher(main, worktree, _STATE, _BRANCH, script)
    scripts = main / fake_launcher.SCRIPTS_DIR
    _executable(scripts / "commit-on-branch.sh", _WRAPPER)
    _executable(scripts / "push-branch.sh", _PUSH)
    _executable(scripts / "restore-run-copy.sh", _RESTORE)
    return main, worktree, record


async def _empty_process_table(request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


def _scratch(tmp_path: Path) -> Path:
    scratch = tmp_path / "scratch"
    scratch.mkdir(exist_ok=True)
    return scratch


def _drive(
    tmp_path: Path,
    main: Path,
    worktree: Path,
    *,
    on_heartbeat: Path | None = None,
    on_item_1_committed: Path | None = None,
    command: tuple[str, ...] = ("false",),
) -> tuple[RunGatesOutcome, list[str]]:
    lines: list[str] = []

    def narrate(line: str) -> None:
        lines.append(line)
        if on_heartbeat is not None and line.endswith("] → run-test-suite.sh"):
            _write(on_heartbeat, "")
        if on_item_1_committed is not None and line.startswith("Item 1 committed:"):
            _write(on_item_1_committed, "")

    request = RunGatesRequest(
        branch=_BRANCH,
        worktree=worktree,
        main_repo=main,
        state_dir=_STATE,
        graph=load_graph_file(_GRAPH),
        log_path=tmp_path / "logs" / "run.log",
        formatter="true",
        observations=Observations(),
        narrate=narrate,
        environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
        read_process_table=_empty_process_table,
        plugin_dir=_PLUGIN_DIR,
        command=command,
        scratch=_scratch(tmp_path),
    )
    return asyncio.run(run_gates_row(request)), lines


def _agents(tmp_path: Path, returns: dict[str, list[dict[str, object]]]) -> tuple[str, ...]:
    directory = tmp_path / "agents"
    directory.mkdir(exist_ok=True)
    return plant_agent(directory, {"calls_log": str(directory / "calls.log"), "returns": returns})


def _agent_calls(tmp_path: Path) -> list[dict[str, object]]:
    return read_calls(tmp_path / "agents" / "calls.log")


def _prompts(tmp_path: Path, agent: str) -> list[str]:
    return [str(call["prompt"]) for call in _agent_calls(tmp_path) if call["agent"] == agent]


def _returned(fixable: int, writes: str, index: str = _INDEX_1) -> dict[str, object]:
    document = {
        "outcome": "returned",
        "fix_plan_file": index,
        "fix_plan_dir": index.removesuffix(".md") + "/",
        "fixable": fixable,
        "not_fixable": 0 if fixable else 1,
    }
    return {"return": document, "writes": {index: writes}}


def _implemented(work_file: str) -> dict[str, object]:
    return {"return": {"outcome": "implemented"}, "writes": {work_file: "fixed\n"}}


def _implement_prompt(index: str, finding: int, title: str) -> str:
    """The whole prompt of a finding with no answered escalation."""
    return (
        f"Implement {finding}. {title} from {index.removesuffix('.md')}/finding_{finding}.md.\n"
        "layer: cli\n"
        "layers[].path: cli\n"
        "layers[].conventions: c.md"
    )


def _fix_commit(worktree: Path, index: str, finding: int) -> str:
    return (
        f"commit --repo {worktree} --unit review_item --plan {index} --id {finding} --require-work"
    )


def _committed(item: int, finding: int) -> str:
    return f"Item {item} committed: {_SHA} fix: Test fix {finding}"


def _committed_files(worktree: Path, revision: str) -> list[str]:
    return git(worktree, "show", "--format=", "--name-only", revision).splitlines()


def _argv(record: Path) -> list[str]:
    return record.read_text(encoding="utf-8").splitlines()


def _calls(main: Path) -> list[str]:
    log = main / fake_launcher.SCRIPTS_DIR / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _committed_ledger(worktree: Path) -> str:
    return git(worktree, "show", f"HEAD:{_LEDGER_REL}")


def _question(worktree: Path, index: int) -> str:
    return (worktree / _CLARIFICATIONS / f"question_{index}.md").read_text(encoding="utf-8")


def _questions(worktree: Path) -> list[str]:
    return sorted(path.name for path in (worktree / _CLARIFICATIONS).glob("question_*.md"))


def _plant_index(worktree: Path, text: str, index: str = _INDEX_1) -> None:
    commit(worktree, [_write(worktree / index, text)], f"plant {index}")


# Route 1 — G.0 "**None** → run **G.1**"; G.1 "`pass` → leave the phase for **Phase D**".
def test_no_index_and_a_pass_commits_g_ticked_then_pushes(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _committed_ledger(worktree) == _TICKED
    assert _calls(main) == [
        f"commit --repo {worktree} --artifact ledger-flip --entry G",
        f"push --hold-workflows {worktree}",
    ]
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "[G · gates · round 1] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# Route 2 — G.1 "`fail <log>` otherwise → … go to **G.2**"; G.2.1 "`PASS` → **G.3**"; G.3 "Then run
# **G.4** when the index has `[ ]` entries"; `docs/flow-graph-walker.md` → `### Phase G — the Run
# gates row`: each finding gets one commit and one push; G.5 "Increment `<gate_round>` … and return
# to **G.1**".
def test_a_fail_is_planned_fixed_one_commit_per_finding_and_regated_in_one_drive(
    tmp_path: Path,
) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.pending(_FAIL), fake_launcher.pending("pass")]
    )
    command = _agents(
        tmp_path,
        {
            "test-fix-plan-writer": [_returned(2, _OPEN_TWO)],
            "layer-implementer": [_implemented("cli/c.txt"), _implemented("cli/a.txt")],
        },
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_2"]
    assert _calls(main) == [
        f"commit --repo {worktree} {_PLAN_COMMIT}",
        f"push --hold-workflows {worktree}",
        _fix_commit(worktree, _INDEX_1, 3),
        f"push --hold-workflows {worktree}",
        _fix_commit(worktree, _INDEX_1, 1),
        f"push --hold-workflows {worktree}",
        f"commit --repo {worktree} --artifact ledger-flip --entry G",
        f"push --hold-workflows {worktree}",
    ]
    assert git(worktree, "log", "-4", "--format=%s").splitlines() == [
        _SUBJECT,
        "fix: Test fix 1",
        "fix: Test fix 3",
        _PLAN_SUBJECT,
    ]
    assert git(worktree, "show", f"HEAD~3:{_INDEX_1}") == _OPEN_TWO
    assert git(worktree, "show", f"HEAD~2:{_INDEX_1}") == _HALF_TWO
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _DONE_TWO
    assert _committed_files(worktree, "HEAD~2") == ["cli/c.txt", _INDEX_1]
    assert _committed_files(worktree, "HEAD~1") == ["cli/a.txt", _INDEX_1]
    assert _committed_ledger(worktree) == _TICKED
    assert [call["agent"] for call in _agent_calls(tmp_path)] == [
        "test-fix-plan-writer",
        "architecture-reviewer",
        "layer-implementer",
        "layer-implementer",
    ]
    assert _prompts(tmp_path, "layer-implementer") == [
        _implement_prompt(_INDEX_1, 3, "c"),
        _implement_prompt(_INDEX_1, 1, "a"),
    ]
    assert _prompts(tmp_path, "test-fix-plan-writer") == [
        "Write the test fix plan. Branch: feat_x. Test log: "
        "harness-runs/test_run_logs/feat_x/task_round_1.log. Earlier logs: none. "
        f"Output: {_INDEX_1}."
    ]
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        f"[G · gates · round 1] {_FAIL}",
        _WRITE_BEAT,
        _ARCH_BEAT,
        _PLAN_COMMITTED,
        _FIX_LINE,
        _ITEM_1_BEAT,
        _committed(1, 3),
        _ITEM_2_BEAT,
        _committed(2, 1),
        *_ROUND_2_PASSES,
    ]


# Route 2a — G.2.1 "An `outcome` of `FAIL` → increment `iteration`. … Else run **G.2.2**", whose
# prompt names `<findings_file>`, and "`<test_fix_review_index>` is the **next free index**".
def test_a_gate_fail_revises_against_its_findings_file_and_regates_at_the_next_index(
    tmp_path: Path,
) -> None:
    main, worktree, _ = _setup(
        tmp_path, [fake_launcher.pending(_FAIL), fake_launcher.pending("pass")]
    )
    revised = _OPEN.replace("— a", "— a, revised")
    command = _agents(
        tmp_path,
        {
            "test-fix-plan-writer": [_returned(1, _OPEN), _returned(1, revised)],
            "architecture-reviewer": [{"return": {"outcome": "FAIL", "must_fix_count": 1}}],
            "layer-implementer": [_implemented("cli/a.txt")],
        },
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    writer = _prompts(tmp_path, "test-fix-plan-writer")
    assert writer[1] == (
        f"Revise the test fix plan at {_INDEX_1} per architecture findings: "
        f"{_REVIEWS_1}review_0.md."
    )
    assert "Park answer:" not in writer[1]
    gate = _prompts(tmp_path, "architecture-reviewer")
    assert (worktree / _REVIEWS_1 / "review_0.md").is_file()
    assert "\niteration: 0" in gate[0]
    assert "\niteration: 1" in gate[1]
    # `HEAD` is the ledger's tick and `HEAD~1` the finding's commit.
    assert git(worktree, "show", f"HEAD~2:{_INDEX_1}") == revised
    assert lines[3:] == [
        _WRITE_BEAT,
        _ARCH_BEAT,
        "[G · test-fix-plan · iter 1] → test-fix-plan-writer",
        "[G · test-fix-plan · arch · iter 1] → architecture-reviewer",
        _PLAN_COMMITTED,
        _FIX_LINE,
        _ITEM_1_BEAT,
        _committed(1, 1),
        *_ROUND_2_PASSES,
    ]
    assert _committed_ledger(worktree) == _TICKED


# Route 2, the gate's saved file — G.2.1 "`PASS` → **G.3**", whose commit carries the review folder.
@pytest.mark.parametrize(
    "review",
    [
        "# Architecture review — iteration 0\n\nNo findings.\n",
        "# Architecture review — iteration 0\n\n## Should Fix\n\n1. **s** — a\n\n"
        "## Nice to Have\n\n1. **n** — b\n",
    ],
    ids=["no-finding", "no-must-fix"],
)
def test_a_gate_pass_commits_its_saved_review_with_the_plan_and_the_findings_are_fixed(
    tmp_path: Path, review: str
) -> None:
    main, worktree, _ = _setup(
        tmp_path, [fake_launcher.pending(_FAIL), fake_launcher.pending("pass")]
    )
    command = _agents(
        tmp_path,
        {
            "test-fix-plan-writer": [_returned(1, _OPEN)],
            "architecture-reviewer": [{"review_text": review}],
            "layer-implementer": [_implemented("cli/a.txt")],
        },
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert [call["agent"] for call in _agent_calls(tmp_path)] == [
        "test-fix-plan-writer",
        "architecture-reviewer",
        "layer-implementer",
    ]
    # `HEAD` is the ledger's tick and `HEAD~1` the finding's commit.
    assert _committed_files(worktree, "HEAD~2") == [f"{_REVIEWS_1}review_0.md", _INDEX_1]
    assert git(worktree, "show", f"HEAD~2:{_REVIEWS_1}review_0.md") == review
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _DONE
    assert lines[3:] == [
        _WRITE_BEAT,
        _ARCH_BEAT,
        _PLAN_COMMITTED,
        _FIX_LINE,
        _ITEM_1_BEAT,
        _committed(1, 1),
        *_ROUND_2_PASSES,
    ]
    assert _committed_ledger(worktree) == _TICKED


def _not_fixable_park(tmp_path: Path) -> tuple[Path, Path, Path]:
    """The launcher fails round 1 and passes round 2."""
    return _setup(tmp_path, [fake_launcher.pending(_FAIL), fake_launcher.pending("pass")])


# Route 2b — G.2 "`returned` with `fixable` `0`, **without** the clause → **G.3**, then
# `<escalate>`", and **The `fixable: 0` park's routes.**
def test_a_not_fixable_plan_is_committed_pushed_then_parked_and_stays_parked(
    tmp_path: Path,
) -> None:
    main, worktree, _ = _not_fixable_park(tmp_path)
    command = _agents(tmp_path, {"test-fix-plan-writer": [_returned(0, _NOT_FIXABLE)]})
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _calls(main) == [
        f"commit --repo {worktree} {_PLAN_COMMIT}",
        f"push --hold-workflows {worktree}",
    ]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _NOT_FIXABLE
    assert [call["agent"] for call in _agent_calls(tmp_path)] == ["test-fix-plan-writer"]
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert question.startswith(f"{_TITLE_1}\n")
    assert "Raised by: task_run_gates unfixable_push (script-driven planning)\n" in question
    assert f"Origin: Phase G test-fix-plan-writer\nTest fix plan: {_INDEX_1}\n" in question
    assert (
        "- Authorise fixing named failures on this branch, naming each one: the writer moves "
        "each named failure into the readiness list.\n"
    ) in question
    assert (
        "- The cause was cleared outside the branch — the environment or a tool changed — so no "
        "code changes: the writer returns `fixable` `0`, and the next round's gates run.\n"
    ) in question
    assert lines[:4] == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        f"[G · gates · round 1] {_FAIL}",
        _WRITE_BEAT,
    ]
    assert lines[-2:] == [_PLAN_COMMITTED, _PARKED]

    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == ["PARKED: feat_x — the park at unfixable_push is still unanswered; no node ran"]
    assert len(_agent_calls(tmp_path)) == 1
    assert len(_calls(main)) == 2


# Route 2c — G.0 "**Pending an answer** … Resume at **G.2 for this round, in answer mode**"; G.2
# "`returned` with `fixable` `0`, **under** the clause → **G.3**, then **G.5**";
# `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`: an answer pair the writer was
# given is consumed once G.3's commit lands.
def test_an_answered_not_fixable_park_is_written_in_answer_mode_then_round_two_runs(
    tmp_path: Path,
) -> None:
    main, worktree, record = _not_fixable_park(tmp_path)
    answered = _NOT_FIXABLE + "\n" + _ANSWERED
    command = _agents(
        tmp_path,
        {"test-fix-plan-writer": [_returned(0, _NOT_FIXABLE), _returned(0, answered)]},
    )
    _drive(tmp_path, main, worktree, command=command)
    _write(worktree / _ANSWER_1, "The runner image was fixed.\n")

    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    writer = _prompts(tmp_path, "test-fix-plan-writer")
    assert len(writer) == 2
    assert writer[1].endswith(f" Park answer: {_QUESTION_1} + {_ANSWER_1}.")
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == answered
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_2"]
    assert _committed_ledger(worktree) == _TICKED
    assert _calls(main)[2:] == [
        f"commit --repo {worktree} {_PLAN_COMMIT}",
        f"push --hold-workflows {worktree}",
        f"commit --repo {worktree} --artifact ledger-flip --entry G",
        f"push --hold-workflows {worktree}",
    ]
    assert lines[:2] == [
        "G: round 1 is pending an answer; the driver writes its test fix plan in answer mode",
        _WRITE_BEAT,
    ]
    assert lines[-5:] == [
        _PLAN_COMMITTED,
        "G: round 2 runs its gates",
        "[G · gates · round 2] → run-test-suite.sh",
        "[G · gates · round 2] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# Route 2c, the missing line — G.0's **Pending an answer.** holds while the index has no entry and
# no `Park answer consumed:` line, so round 1 is still pending when its second park is written.
def test_an_answer_mode_plan_without_the_consumed_line_parks_again_on_round_one(
    tmp_path: Path,
) -> None:
    main, worktree, record = _not_fixable_park(tmp_path)
    archived_question = "harness-runs/clarifications/feat_x/answered/question_1.md"
    archived_answer = "harness-runs/clarifications/feat_x/answered/answer_1.md"
    unmarked = _NOT_FIXABLE + "- b\n"
    marked = (
        f"{_NOT_FIXABLE}\nPark answer consumed: {archived_question} + {archived_answer}, "
        f"{_QUESTION_2} + {_ANSWER_2}\n"
    )
    command = _agents(
        tmp_path,
        {
            "test-fix-plan-writer": [
                _returned(0, _NOT_FIXABLE),
                _returned(0, unmarked),
                _returned(0, marked),
            ]
        },
    )
    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _questions(worktree) == ["question_1.md"]
    _write(worktree / _ANSWER_1, "The runner image was fixed.\n")

    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (1,), None)
    assert len(_prompts(tmp_path, "test-fix-plan-writer")) == 2
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == unmarked
    question = _question(worktree, 2)
    assert question.startswith(f"{_TITLE_1}\n")
    assert f"\nTest fix plan: {_INDEX_1}\n" in question
    assert "round 0" not in question
    assert "round_0" not in question

    (worktree / archived_question).parent.mkdir()
    (worktree / _QUESTION_1).rename(worktree / archived_question)
    (worktree / _ANSWER_1).rename(worktree / archived_answer)
    _write(worktree / _ANSWER_2, "The runner image was fixed, again.\n")

    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (1, 2), None)
    writer = _prompts(tmp_path, "test-fix-plan-writer")
    assert len(writer) == 3
    assert writer[2].endswith(
        f" Park answer: {archived_question} + {archived_answer}; {_QUESTION_2} + {_ANSWER_2}."
    )
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == marked
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_2"]
    assert _committed_ledger(worktree) == _TICKED


# Route 2b after an earlier park — an answered `error` park quoting the index path already names
# round 1's index, so the index reads pending an answer as soon as it is committed.
def test_a_not_fixable_plan_after_an_answered_error_park_parks_on_round_one(
    tmp_path: Path,
) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.pending(_FAIL), fake_launcher.pending(_FAIL)]
    )
    unwritten = {**_returned(1, _OPEN), "writes": {}}
    command = _agents(tmp_path, {"test-fix-plan-writer": [unwritten, _returned(0, _NOT_FIXABLE)]})
    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _INDEX_1 in _question(worktree, 1)
    _write(worktree / _ANSWER_1, "Run it again.\n")

    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    question = _question(worktree, 2)
    assert question.startswith(f"{_TITLE_1}\n")
    assert "Raised by: task_run_gates unfixable_push (script-driven planning)\n" in question
    assert f"\nTest fix plan: {_INDEX_1}\n" in question

    _write(worktree / _ANSWER_2, "The runner image was fixed.\n")
    assert resolve_gate_round(worktree, _STATE, _BRANCH, "task") == GateRound(
        1,
        "answer",
        (ReviewParkPair(1, _QUESTION_1, _ANSWER_1), ReviewParkPair(2, _QUESTION_2, _ANSWER_2)),
    )


# Route 2b on a later round — with no answered pair the committed index reads complete, so the
# tree already resolves to round 3 when the park is written.
def test_a_not_fixable_plan_on_round_two_parks_naming_round_two(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending(_FAIL_2)])
    _plant_index(worktree, _DONE)
    command = _agents(
        tmp_path, {"test-fix-plan-writer": [_returned(0, _NOT_FIXABLE, index=_INDEX_2)]}
    )
    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert git(worktree, "show", f"HEAD:{_INDEX_2}") == _NOT_FIXABLE
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert question.startswith(
        "# Phase G round 2: nothing on the test fix plan is the branch's to fix\n"
    )
    assert f"\nTest fix plan: {_INDEX_2}\n" in question


_ENGINE_LEDGER: Final = (
    "# Flow progress\n\n## Run mode\n- skipped: none\n"
    f"- graph-hash: {run_digest(_FLOWS, ('task_run_gates',))}\n\n"
    "## Phases\n- [x] C. Code review\n- [ ] G.      Run gates passed\n"
)


def _engine(tmp_path: Path, main: Path, worktree: Path, command: tuple[str, ...]) -> EngineOutcome:
    request = EngineRequest(
        branch=_BRANCH,
        worktree=worktree,
        main_repo=main,
        plugin_dir=_PLUGIN_DIR,
        log_path=tmp_path / "logs" / "engine.log",
        formatter="true",
        plugin_dir_added=False,
        command=command,
        shared_args=(),
        environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
        venv=None,
        scratch=_scratch(tmp_path),
        observations=Observations(),
        engine="task",
        table=(RUN_GATES_PHASE,),
        setup=(),
        graphs={RUN_GATES_PHASE.flow: load_graph_file(_GRAPH)},
        graph_files=table_graph_files(_FLOWS, (RUN_GATES_PHASE,)),
        narrator=lambda prefix: lambda line: None,
    )
    return asyncio.run(run_engine(request))


# Route 2d — G.2 "`questions` …, **under** the clause → `<escalate>` as above, also naming the
# index"; `host/engine_run.py` → `run_engine` holds the pending pair, which no commit consumed.
def test_an_answer_mode_question_parks_naming_the_index_and_holds_the_pair(
    tmp_path: Path,
) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)], ledger_text=_ENGINE_LEDGER)
    asked: dict[str, object] = {
        "return": {"outcome": "questions", "questions": ["Which runner image?"]}
    }
    command = _agents(tmp_path, {"test-fix-plan-writer": [_returned(0, _NOT_FIXABLE), asked]})
    first = _engine(tmp_path, main, worktree, command)
    assert (first.kind, first.consumed, first.held) == ("park", (), ())
    _write(worktree / _ANSWER_1, "The runner image was fixed.\n")

    outcome = _engine(tmp_path, main, worktree, command)
    assert (outcome.kind, outcome.consumed, outcome.held) == ("park", (), (1,))
    assert _questions(worktree) == ["question_1.md", "question_2.md"]
    question = _question(worktree, 2)
    assert "Raised by: task_run_gates write (script-driven planning)\n" in question
    assert f"Origin: Phase G test-fix-plan-writer\nTest fix plan: {_INDEX_1}\n" in question
    assert "## Q1 — Which runner image?" in question
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _NOT_FIXABLE


# G.2 "The third consecutive return that fails the check … → `<escalate>`, naming the check that
# failed": a `returned` with no index on disk is one `Failed("agent")`, never retried, and the
# park quotes its recorded reason rather than a fixed "three times".
def test_a_writer_return_with_no_index_parks_quoting_the_failed_check(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    unwritten = {**_returned(1, _OPEN), "writes": {}}
    command = _agents(tmp_path, {"test-fix-plan-writer": [unwritten]})
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert [call["agent"] for call in _agent_calls(tmp_path)] == ["test-fix-plan-writer"]
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates write (script-driven planning)\n" in question
    assert (
        "Cause: the writer's dispatch failed:\n"
        "\n"
        f"> test-fix-plan-writer returned and wrote no {_INDEX_1}\n"
    ) in question
    assert "three times" not in question
    assert lines[-1] == _PARKED


# G.5 "Increment `<gate_round>`, re-resolve the four test-fix paths through it, and return to
# **G.1**".
def test_a_second_failed_round_gets_its_own_plan_and_its_own_finding_file(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path,
        [
            fake_launcher.pending(_FAIL),
            fake_launcher.pending(_FAIL_2),
            fake_launcher.pending("pass"),
        ],
    )
    command = _agents(
        tmp_path,
        {
            "test-fix-plan-writer": [_returned(1, _OPEN), _returned(1, _OPEN, index=_INDEX_2)],
            "layer-implementer": [_implemented("cli/a.txt"), _implemented("cli/b.txt")],
        },
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [
        f"{worktree} task_round_1",
        f"{worktree} task_round_2",
        f"{worktree} task_round_3",
    ]
    assert _prompts(tmp_path, "layer-implementer") == [
        _implement_prompt(_INDEX_1, 1, "a"),
        _implement_prompt(_INDEX_2, 1, "a"),
    ]
    assert _calls(main)[4:8] == [
        f"commit --repo {worktree} {_PLAN_COMMIT_2}",
        f"push --hold-workflows {worktree}",
        _fix_commit(worktree, _INDEX_2, 1),
        f"push --hold-workflows {worktree}",
    ]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _DONE
    assert git(worktree, "show", f"HEAD:{_INDEX_2}") == _DONE
    assert _committed_ledger(worktree) == _TICKED
    assert lines[9:] == [
        "G: round 2 runs its gates",
        "[G · gates · round 2] → run-test-suite.sh",
        f"[G · gates · round 2] {_FAIL_2}",
        _WRITE_BEAT,
        _ARCH_BEAT,
        f"G: round 2's test fix plan committed: {_SHA} {_PLAN_SUBJECT}",
        "G: round 2's test fix plan has open findings; the driver fixes them",
        _ITEM_1_BEAT,
        _committed(1, 1),
        "G: round 3 runs its gates",
        "[G · gates · round 3] → run-test-suite.sh",
        "[G · gates · round 3] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`: each finding gets one commit and
# one push, an `already_passing` close included.
def test_an_already_passing_finding_is_committed_without_work_and_the_next_round_runs(
    tmp_path: Path,
) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _OPEN_TWO)
    cause = "already passing after an earlier fix"
    command = _agents(
        tmp_path,
        {
            "layer-implementer": [
                _implemented("cli/c.txt"),
                {"return": {"outcome": "already_passing", "cause": cause}},
            ]
        },
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert _calls(main) == [
        f"push --hold-workflows {worktree}",
        f"restore {worktree}",
        _fix_commit(worktree, _INDEX_1, 3),
        f"push --hold-workflows {worktree}",
        f"commit --repo {worktree} --unit review_item --plan {_INDEX_1} --id 1",
        f"push --hold-workflows {worktree}",
        f"commit --repo {worktree} --artifact ledger-flip --entry G",
        f"push --hold-workflows {worktree}",
    ]
    assert _committed_files(worktree, "HEAD~1") == [_INDEX_1]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _DONE_TWO
    assert _questions(worktree) == []
    assert lines == [
        _PUBLISHED,
        _FIX_LINE,
        _ITEM_1_BEAT,
        _committed(1, 3),
        _ITEM_2_BEAT,
        f"{_committed(2, 1)}; already passing: {cause}",
        *_ROUND_2_PASSES,
    ]


def _halting_drive(
    tmp_path: Path, signal: str
) -> tuple[RunGatesOutcome, list[str], Path, Path, Path, tuple[str, ...]]:
    """Two open findings, with `signal` planted once the first one's commit is narrated, then
    cleared."""
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _OPEN_TWO)
    command = _agents(
        tmp_path,
        {"layer-implementer": [_implemented("cli/c.txt"), _implemented("cli/a.txt")]},
    )
    planted = worktree / _STATE / signal
    outcome, lines = _drive(tmp_path, main, worktree, on_item_1_committed=planted, command=command)
    assert _argv(record) == []
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _HALF_TWO
    planted.unlink()
    return outcome, lines, main, worktree, record, command


def _assert_resumes_at_finding_two(
    tmp_path: Path, main: Path, worktree: Path, record: Path, command: tuple[str, ...]
) -> None:
    before = len(_calls(main))
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert _calls(main)[before:] == [
        f"push --hold-workflows {worktree}",
        f"restore {worktree}",
        _fix_commit(worktree, _INDEX_1, 1),
        f"push --hold-workflows {worktree}",
        f"commit --repo {worktree} --artifact ledger-flip --entry G",
        f"push --hold-workflows {worktree}",
    ]
    assert _prompts(tmp_path, "layer-implementer") == [
        _implement_prompt(_INDEX_1, 3, "c"),
        _implement_prompt(_INDEX_1, 1, "a"),
    ]
    assert lines == [_PUBLISHED, _FIX_LINE, _ITEM_2_BEAT, _committed(2, 1), *_ROUND_2_PASSES]
    assert _committed_ledger(worktree) == _TICKED


# G.0 "**Tracked, with a `[ ]` entry** — … Resume at **G.4** on it". STOP is asked before every
# node, so the halt falls before finding 1's push, which the next drive's opening publish makes.
def test_stop_after_a_findings_commit_resumes_at_the_next_finding(tmp_path: Path) -> None:
    outcome, lines, main, worktree, record, command = _halting_drive(tmp_path, "STOP")
    assert outcome == RunGatesOutcome("stop", (), None)
    assert _calls(main) == [
        f"push --hold-workflows {worktree}",
        f"restore {worktree}",
        _fix_commit(worktree, _INDEX_1, 3),
    ]
    assert lines == [
        _PUBLISHED,
        _FIX_LINE,
        _ITEM_1_BEAT,
        _committed(1, 3),
        "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue.",
    ]
    _assert_resumes_at_finding_two(tmp_path, main, worktree, record, command)


# The same arm of G.0. A PAUSE waits for `pick`, the loop's one stopping point, so finding 1's push
# is made before the halt.
def test_pause_after_a_findings_commit_resumes_at_the_next_finding(tmp_path: Path) -> None:
    outcome, lines, main, worktree, record, command = _halting_drive(tmp_path, "PAUSE")
    assert outcome == RunGatesOutcome("pause", (), None)
    assert _calls(main) == [
        f"push --hold-workflows {worktree}",
        f"restore {worktree}",
        _fix_commit(worktree, _INDEX_1, 3),
        f"push --hold-workflows {worktree}",
    ]
    progress = (worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: G\n- next step: call pick\n" in progress
    assert lines == [
        _PUBLISHED,
        _FIX_LINE,
        _ITEM_1_BEAT,
        _committed(1, 3),
        "PAUSED: feat_x — G",
    ]
    _assert_resumes_at_finding_two(tmp_path, main, worktree, record, command)


# `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`: an answered park of a finding
# reaches that finding's next implementer and is consumed once its commit lands. Round 2's finding
# carries the same id.
def test_an_answered_blocker_reaches_round_ones_finding_and_not_round_twos(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path,
        [
            fake_launcher.pending(_FAIL),
            fake_launcher.pending(_FAIL_2),
            fake_launcher.pending("pass"),
        ],
    )
    blocked: dict[str, object] = {
        "return": {"outcome": "blocker", "blocker": "the fixture's owner is unknown"}
    }
    command = _agents(
        tmp_path,
        {
            "test-fix-plan-writer": [_returned(1, _OPEN), _returned(1, _OPEN, index=_INDEX_2)],
            "layer-implementer": [
                blocked,
                _implemented("cli/a.txt"),
                _implemented("cli/b.txt"),
            ],
        },
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates implement (script-driven planning)\n" in question
    assert (
        "The G loop escalated at `implement`, reason `blocker`, on Finding 1 of gate round 1.\n"
    ) in question
    assert "\nthe fixture's owner is unknown\n" in question
    assert lines[-2:] == [_ITEM_1_BEAT, _PARKED]
    _write(worktree / _ANSWER_1, "The cli team owns it.\n")

    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert _questions(worktree) == ["question_1.md"]
    prompts = _prompts(tmp_path, "layer-implementer")
    assert len(prompts) == 3
    assert prompts[0] == _implement_prompt(_INDEX_1, 1, "a")
    assert prompts[1].startswith(
        f"{_implement_prompt(_INDEX_1, 1, 'a')}\n"
        "context_notes: answered escalation of Finding 1 of gate round 1 — "
        f"{_QUESTION_1}, {_ANSWER_1}\n"
    )
    assert "\nThe cli team owns it.\n" in prompts[1]
    assert prompts[2] == _implement_prompt(_INDEX_2, 1, "a")
    assert _argv(record) == [
        f"{worktree} task_round_1",
        f"{worktree} task_round_2",
        f"{worktree} task_round_3",
    ]
    assert _committed_ledger(worktree) == _TICKED


# `unit_loop_core.md` row `G.4` over `commit`'s `no_work`: two commits in a row with no work file
# park the finding, and its answer reaches the same finding's next implementer.
def test_a_finding_with_no_work_parks_and_its_answer_reaches_the_next_implementer(
    tmp_path: Path,
) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _OPEN)
    no_work: dict[str, object] = {"return": {"outcome": "implemented"}}
    command = _agents(
        tmp_path, {"layer-implementer": [no_work, no_work, _implemented("cli/a.txt")]}
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines[-1] == _PARKED
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates commit (script-driven planning)\n" in question
    assert (
        "The G loop escalated at `commit`, reason `no_work`, on Finding 1 of gate round 1.\n"
    ) in question
    assert _argv(record) == []
    _write(worktree / _ANSWER_1, "Write the file.\n")

    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    prompts = _prompts(tmp_path, "layer-implementer")
    assert len(prompts) == 3
    assert "\nWrite the file.\n" in prompts[2]
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert _committed_ledger(worktree) == _TICKED


def _round_cap(
    tmp_path: Path, script: Sequence[LauncherStep]
) -> tuple[Path, Path, Path, tuple[str, ...]]:
    """Rounds 1 to 4 complete, with the logs of rounds 1, 2 and 5 alone on disk."""
    main, worktree, record = _setup(tmp_path, script)
    for j in range(1, 5):
        _plant_index(worktree, _DONE, f"harness-runs/test_fix_plans/feat_x_task_round_{j}.md")
    for j in (1, 2, 5):
        _write(worktree / _LOGS / f"task_round_{j}.log", "failed\n")
    return main, worktree, record, _agents(tmp_path, {})


# Route 2e — G.5 "a `fail` on round 5 escalates without a fifth" fix loop;
# `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`: on a `fail` at `MAX_GATE_ROUNDS`
# or later the driver raises the round-cap park and writes no plan.
def test_a_fail_at_the_round_cap_parks_and_stays_parked(tmp_path: Path) -> None:
    main, worktree, record, command = _round_cap(tmp_path, [fake_launcher.pending(_FAIL_5)])
    head = git(worktree, "rev-parse", "HEAD")
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == [
        "G: round 5 runs its gates",
        "[G · gates · round 5] → run-test-suite.sh",
        f"[G · gates · round 5] {_FAIL_5}",
        "G: round 5 failed at the round cap of 5; the run parks",
        _PARKED,
    ]
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert question.startswith(f"{_CAP_TITLE}\n")
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert (
        f"Logs:\n\n- `{_LOGS}/task_round_1.log`\n- `{_LOGS}/task_round_2.log`\n"
        f"- `{_LOGS}/task_round_5.log`\n\n"
    ) in question
    assert "task_round_3" not in question
    assert "task_round_4.log" not in question
    assert f"\nLatest test fix plan: {_INDEX_4}\n" in question
    assert f"delete `{worktree}/{_LOGS}/task_round_5.commit`." in question

    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == ["PARKED: feat_x — the park at gates is still unanswered; no node ran"]
    assert _argv(record) == [f"{worktree} task_round_5"]
    assert _questions(worktree) == ["question_1.md"]
    assert _agent_calls(tmp_path) == []
    assert _calls(main) == []
    assert git(worktree, "rev-parse", "HEAD") == head


# G.5 "**An answered park never buys a fresh cap.** … Either way a `fail` escalates again without
# another fix loop."
def test_an_answered_round_cap_park_that_fails_again_parks_again(tmp_path: Path) -> None:
    main, worktree, record, command = _round_cap(
        tmp_path, [fake_launcher.pending(_FAIL_5), fake_launcher.pending(_FAIL_5)]
    )
    _drive(tmp_path, main, worktree, command=command)
    _write(worktree / _ANSWER_1, "Run it again.\n")

    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_5", f"{worktree} task_round_5"]
    assert _questions(worktree) == ["question_1.md", "question_2.md"]
    question = _question(worktree, 2)
    assert question.startswith(f"{_CAP_TITLE}\n")
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert lines[-1] == _PARKED
    assert _agent_calls(tmp_path) == []
    assert _calls(main) == []
    assert _committed_ledger(worktree) == _LEDGER


# G.1 "`pass` → leave the phase for **Phase D**", on the round the answered park launched again.
def test_an_answered_round_cap_park_that_passes_ticks_g(tmp_path: Path) -> None:
    main, worktree, record, command = _round_cap(
        tmp_path, [fake_launcher.pending(_FAIL_5), fake_launcher.pending("pass")]
    )
    _drive(tmp_path, main, worktree, command=command)
    _write(worktree / _ANSWER_1, "The runner image was fixed.\n")

    outcome, _ = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_5", f"{worktree} task_round_5"]
    assert _agent_calls(tmp_path) == []
    assert _committed_ledger(worktree) == _TICKED


def _suite(worktree: Path, *steps: LauncherStep) -> Path:
    return fake_launcher.plant_suite(worktree, _STATE, _BRANCH, steps)


# Route 3 — G.1 step 2 "`in-session` — issue the run form below", over route 2's whole sequence.
def test_unsandboxed_rounds_are_planned_fixed_and_regated_in_one_drive(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.in_session()] * 2)
    suite = _suite(worktree, fake_launcher.pending(_FAIL), fake_launcher.pending("pass"))
    command = _agents(
        tmp_path,
        {
            "test-fix-plan-writer": [_returned(1, _OPEN)],
            "layer-implementer": [_implemented("cli/a.txt")],
        },
    )
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_2"]
    assert _argv(suite) == ["task_round_1", "task_round_2"]
    assert git(worktree, "log", "-3", "--format=%s").splitlines() == [
        _SUBJECT,
        "fix: Test fix 1",
        _PLAN_SUBJECT,
    ]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _DONE
    assert _committed_ledger(worktree) == _TICKED
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        _UNSANDBOXED.format(label="task_round_1"),
        f"[G · gates · round 1] {_FAIL}",
        _WRITE_BEAT,
        _ARCH_BEAT,
        _PLAN_COMMITTED,
        _FIX_LINE,
        _ITEM_1_BEAT,
        _committed(1, 1),
        "G: round 2 runs its gates",
        "[G · gates · round 2] → run-test-suite.sh",
        _UNSANDBOXED.format(label="task_round_2"),
        "[G · gates · round 2] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# Route 3 at the cap: route 2e's park over an unsandboxed round 5.
def test_an_unsandboxed_fail_at_the_round_cap_parks_naming_its_log(tmp_path: Path) -> None:
    main, worktree, record, command = _round_cap(tmp_path, [fake_launcher.in_session()])
    suite = _suite(worktree, fake_launcher.pending(_FAIL_5))
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _argv(record) == [f"{worktree} task_round_5"]
    assert _argv(suite) == ["task_round_5"]
    question = _question(worktree, 1)
    assert question.startswith(f"{_CAP_TITLE}\n")
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert f"- `{_LOGS}/task_round_5.log`\n" in question
    assert lines[-2:] == ["G: round 5 failed at the round cap of 5; the run parks", _PARKED]
    assert _agent_calls(tmp_path) == []
    assert _committed_ledger(worktree) == _LEDGER


# Route 3 with route 7's refusal, made by the suite.
def test_a_suite_refusal_parks_until_answered_then_starts_the_round_again(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.in_session()] * 2)
    suite = _suite(worktree, fake_launcher.refuse("no config"), fake_launcher.pending("pass"))
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert "```text\nrun-test-suite.sh: no config\n```\n" in question
    assert _committed_ledger(worktree) == _LEDGER

    _write(worktree / _ANSWER_1, "Fixed.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    assert _argv(suite) == ["task_round_1", "task_round_1"]
    assert _committed_ledger(worktree) == _TICKED


def _stopped_unsandboxed(tmp_path: Path, *steps: LauncherStep) -> tuple[Path, Path, Path]:
    """A drive STOP halted during unsandboxed round 1, with STOP cleared."""
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()] * 2)
    suite = _suite(worktree, *steps)
    stop = worktree / _STATE / "STOP"
    outcome, _ = _drive(tmp_path, main, worktree, on_heartbeat=stop)
    assert outcome == RunGatesOutcome("stop", (), None)
    assert _argv(suite) == ["task_round_1"]
    assert _committed_ledger(worktree) == _LEDGER
    stop.unlink()
    return main, worktree, suite


# Route 3 after route 9's halt: a live round is joined.
def test_a_drive_stopped_during_an_unsandboxed_round_resumes_on_the_live_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    main, worktree, suite = _stopped_unsandboxed(tmp_path, fake_launcher.pending())
    fake_launcher.finish_once_joined(monkeypatch, "pass")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(suite) == ["task_round_1"]
    assert _committed_ledger(worktree) == _TICKED


# The same halt over a finished round: the script is asked, and answers the verdict it kept.
def test_a_drive_stopped_during_an_unsandboxed_round_takes_a_finished_rounds_verdict(
    tmp_path: Path,
) -> None:
    main, worktree, suite = _stopped_unsandboxed(
        tmp_path, fake_launcher.pending("pass"), fake_launcher.reused()
    )
    verdict = worktree / _LOGS / "task_round_1.verdict"
    written = verdict.stat().st_mtime_ns
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(suite) == ["task_round_1", "task_round_1"]
    assert verdict.stat().st_mtime_ns == written
    assert _committed_ledger(worktree) == _TICKED


# Route 4 — G.0 "**Tracked, with a `[ ]` entry** — … Resume at **G.4** on it; do not re-run the
# gates for this round."
def test_a_tracked_open_index_is_fixed_before_any_launch(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _OPEN)
    command = _agents(tmp_path, {"layer-implementer": [_implemented("cli/a.txt")]})
    outcome, lines = _drive(tmp_path, main, worktree, command=command)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert [call["agent"] for call in _agent_calls(tmp_path)] == ["layer-implementer"]
    assert lines == [_PUBLISHED, _FIX_LINE, _ITEM_1_BEAT, _committed(1, 1), *_ROUND_2_PASSES]
    assert _committed_ledger(worktree) == _TICKED


# Route 6 — G.0 "`<gate_round>` = 1 + the number of complete indices."
def test_a_complete_round_one_launches_round_two(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _DONE)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert _committed_ledger(worktree) == _TICKED
    assert lines == [
        "G: round 2 runs its gates",
        "[G · gates · round 2] → run-test-suite.sh",
        "[G · gates · round 2] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# Route 7 — G.1 "**No verdict line** — the launcher refused on stderr … → `<escalate>`, … quoting
# the launcher's or the wrapper's one stderr line."
def test_a_refusal_parks_until_answered_then_relaunches(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.refuse("not a run copy"), fake_launcher.pending("pass")]
    )
    suite = _suite(worktree, fake_launcher.pending("pass"))
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert "```text\nlaunch-sandboxed-gates.sh: not a run copy\n```\n" in question
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        _PARKED,
    ]

    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == ["PARKED: feat_x — the park at gates is still unanswered; no node ran"]
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert _questions(worktree) == ["question_1.md"]

    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    assert _argv(suite) == []
    assert _committed_ledger(worktree) == _TICKED


# Route 8 — `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`: a PAUSE during the wait
# tries, best effort, to end the round's process group, and the resumed drive starts it again.
def test_pause_tries_to_end_the_round_and_a_resumed_drive_launches_it_again(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path,
        [fake_launcher.pending(), fake_launcher.pending("pass")],
    )
    pause = worktree / _STATE / "PAUSE"
    outcome, lines = _drive(tmp_path, main, worktree, on_heartbeat=pause)
    assert outcome == RunGatesOutcome("pause", (), None)
    assert _argv(record) == [f"{worktree} task_round_1"]
    progress = (worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: G\n- next step: call resolve\n" in progress
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "G: PAUSE during task_round_1: no round in flight to end",
        "PAUSED: feat_x — G",
    ]
    assert _committed_ledger(worktree) == _LEDGER

    pause.unlink()
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [
        f"{worktree} task_round_1",
        f"{worktree} task_round_1",
    ]
    assert _committed_ledger(worktree) == _TICKED
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "[G · gates · round 1] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# Route 9 — `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`: STOP, the kill switch
# and a PAUSE during the wait each try, best effort, to end the round's process group.
def test_stop_mid_wait_tries_to_end_the_round_and_halts(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    outcome, lines = _drive(tmp_path, main, worktree, on_heartbeat=worktree / _STATE / "STOP")
    assert outcome == RunGatesOutcome("stop", (), None)
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert lines[-2:] == [
        "G: STOP during task_round_1: no round in flight to end",
        "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue.",
    ]
    assert _committed_ledger(worktree) == _LEDGER


# Route 10 — G.1 "A `--wait` refusal (no run in flight, nothing on stdout) is the no-verdict-line
# case below."
def test_a_run_that_never_starts_is_relaunched_once_then_parks(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.pending_dead(), fake_launcher.pending_dead()]
    )
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert "```text\nno run in flight for task_round_1\n```\n" in question
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "G: no run in flight for task_round_1; launching it once more",
        _PARKED,
    ]
