"""The rule this file exists to enforce: `run_planning` dispatches nothing when the main
checkout's kill switch or the worktree's STOP is present, refuses a missing ledger with its exact
message, reports `done` when `P1`–`P3` are resolved, and otherwise drives the planning walk once
to its `RunExit` through `PlanningFunctions`, after the drive start publishes and restores: a
fresh walk reaches the convergence `End` with each flip riding its commit — `plan-round --flip
P1`, with QA `ui-test-plan --flip P2`, `task-plan --flip P3` — one push before the walk and one
after each commit, and on the `no_ui` path a `ledger-flip --entry P2` between the round and the
task plan; a round whose gates both pass, one with no finding and one with none above Should Fix,
keeps both saved round files and revises nothing; a `FAIL` round is committed and its findings
handed to the writer's revision,
`last_round` is the last committed round, a STOP planted after a commit halts with its push node
pending, a planted PAUSE halts with the pending dispatch's round and node and no dispatch cap, a
`HARNESS_JOB_DEADLINE_EPOCH` long past dispatches the first set and halts before the second with
its `time_stop` while the same walk with none runs on, a saved walk that cannot be read is
narrated as rebuilt from the ledger before the start, the last dispatched round is reported, an
answered pair is spent on the writer and reported in `consumed` only once the writer's result is
taken, a failed commit parked through `act_on_exit` and answered re-runs only that commit and
dispatches no agent; a held push parks at its push node naming the held path and, answered, the
next drive resumes there with no restore; unanswered after `P3`, the next drive is `parked` at
that node, running no node and writing no park; a restore that changed the run copy enters from
the ledger rather than the saved dispatch; a branch the remote deleted is a fault at publish
naming it; no node session inherits `VIRTUAL_ENV` or `PYTHONPATH`, and no more than 5 node
sessions run at once.

The graph is `cli/templates/scripts/flows/task_plan_writing.graph.json` and the plugin directory
is this checkout's `plugin/`, both read-only. Every node session is `fake_planning_agent.py`, every
commit wrapper a fake planted under `tmp_path` logging its argv and printing the return block, and
the push and restore scripts `drive_scripts.py`'s fakes, recording every call in order; every
configuration and ledger is planted under `tmp_path`. Every expected value is a literal written
from the task plan's contract and the graph file, never taken from the code under test.

Deliberately not covered:
- Acting on the exit and the observation flush: Tasks 17 and 18's suites.
- The concurrency limit itself being reached: the planning graph's widest set is three gates, so
  only the bound is asserted, from the fake's recorded start and end order and no duration.
"""

import asyncio
import json
import os
import shlex
from datetime import UTC, datetime
from pathlib import Path

import pytest
from graphscene import End, Halt, Interrupt, load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome, PlanningRequest, run_planning
from devscene_flow_host.host.push_points import PushPointError
from devscene_flow_host.host.run_exits import act_on_exit
from devscene_flow_host.host.store import walk_state_path
from devscene_flow_host.records.errors import RecordError
from drive_scripts import (
    drive_record,
    plant_drive_scripts,
    push_stdout_path,
    pushed,
    return_block,
    set_push_stdout,
    set_restore_stdout,
)
from fake_planning_agent import plant, read_calls

_ROOT = Path(__file__).resolve().parents[2]
_GRAPH = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_plan_writing.graph.json"
_PLUGIN_DIR = _ROOT / "plugin"
_BRANCH = "feat_x"
_LEDGER = "state/flow_progress/feat_x_progress.md"
_LEDGER_TEMPLATE = (
    "# Flow progress\n"
    "\n"
    "## Run mode\n"
    "- skipped: none\n"
    "\n"
    "## Planning\n"
    "- [{p1}] P1. Task plan converged\n"
    "- [{p2}] P2. UI-test plan converged\n"
    "- [{p3}] P3. Planning committed\n"
)
_HELD_PATH = ".github/workflows/ci.yml"
# `push-branch.sh`'s header: the hold line, then one `held workflow path:` line per path.
_HOLD = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
    f"push-branch.sh: held workflow path: {_HELD_PATH}\n"
)
_GONE = (
    "push-branch.sh: origin no longer has feat_x, which this checkout tracks; not pushing it back"
)


def _plant_repo(
    root: Path,
    *,
    p1: str = " ",
    p2: str = " ",
    p3: str = " ",
    parity: bool = False,
    qa: bool = False,
) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "devscene.config.json").write_text(
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": parity, "qa": qa},
            }
        ),
        encoding="utf-8",
    )
    ledger = root / _LEDGER
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(_LEDGER_TEMPLATE.format(p1=p1, p2=p2, p3=p3), encoding="utf-8")


def _plant_wrapper(
    root: Path,
    *,
    stop_after: str | None = None,
    fail_once: str | None = None,
    hold_after: str | None = None,
) -> Path:
    wrapper = root / "bin" / "commit-on-branch.sh"
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    # `hold_after` makes every push after that artifact's commit print the hold lines.
    push_out = shlex.quote(str(push_stdout_path(_records(root))))
    hold = (
        ""
        if hold_after is None
        else f'if [ "${{args[3]}}" = {hold_after} ]; then\n'
        f"  printf '%s' {shlex.quote(_HOLD)} >{push_out}\n"
        "fi\n"
    )
    # `stop_after` plants STOP once that artifact's commit has run, so the next step halts.
    stop = (
        ""
        if stop_after is None
        else f'[ "${{args[3]}}" = {stop_after} ] && : >"$here/../state/STOP"\n'
    )
    # `fail_once` makes that artifact's first commit exit 1 with an `error: ` line.
    fail = (
        ""
        if fail_once is None
        else f'if [ "${{args[3]}}" = {fail_once} ] && [ ! -e "$here/failed" ]; then\n'
        '  : >"$here/failed"; echo "error: the remote refused the push"; exit 1\n'
        "fi\n"
    )
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'args=("$@")\n'
        'call="${args[*]:3}"\n'
        'printf \'%s\\n\' "$call" >>"$here/calls.log"\n'
        + stop
        + fail
        + hold
        + return_block(_LEDGER, _records(root))
        + "exit 0\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    plant_drive_scripts(wrapper.parent, _records(root), branch=_BRANCH)
    return wrapper


def _records(root: Path) -> Path:
    return root.parent / "scripts"


def _wrapper_calls(root: Path) -> list[str]:
    log = root / "bin" / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _push(root: Path) -> str:
    return f"push-branch.sh --hold-workflows {root}"


def _restore(root: Path) -> str:
    return f"restore-run-copy.sh {root}"


def _request(
    tmp_path: Path,
    root: Path,
    returns: dict[str, object] | None = None,
    narrated: list[str] | None = None,
    environ: dict[str, str] | None = None,
) -> PlanningRequest:
    agent_dir = tmp_path / "agent"
    agent_dir.mkdir(exist_ok=True)
    scratch = tmp_path / "scratch"
    scratch.mkdir(exist_ok=True)
    logs = tmp_path / "logs"
    logs.mkdir(exist_ok=True)
    command = plant(
        agent_dir, {"calls_log": str(agent_dir / "calls.jsonl"), "returns": returns or {}}
    )
    return PlanningRequest(
        branch=_BRANCH,
        worktree=root,
        main_repo=root,
        plugin_dir=_PLUGIN_DIR,
        graph=load_graph_file(_GRAPH),
        log_path=logs / "planning.log",
        formatter="true",
        plugin_dir_added=False,
        command=command,
        shared_args=(),
        environ={
            "PATH": os.environ.get("PATH", ""),
            "VIRTUAL_ENV": str(tmp_path / "venv"),
            "PYTHONPATH": str(tmp_path / "pythonpath"),
            **(environ or {}),
        },
        venv=None,
        scratch=scratch,
        observations=Observations(),
        narrate=(lambda _line: None) if narrated is None else narrated.append,
    )


def _agent_calls(tmp_path: Path) -> list[dict[str, object]]:
    return read_calls(tmp_path / "agent" / "calls.jsonl")


def _run(request: PlanningRequest) -> PlanningOutcome:
    return asyncio.run(run_planning(request))


def test_the_kill_switch_dispatches_nothing(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    (root / "state" / "AUTONOMOUS_STOP").write_text("", encoding="utf-8")
    outcome = _run(_request(tmp_path, root))
    assert outcome == PlanningOutcome("kill_switch")
    assert _agent_calls(tmp_path) == []
    assert _wrapper_calls(root) == []


def test_stop_dispatches_nothing(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    (root / "state" / "STOP").write_text("", encoding="utf-8")
    outcome = _run(_request(tmp_path, root))
    assert outcome == PlanningOutcome("stop_file")
    assert _agent_calls(tmp_path) == []
    assert not (root / "state" / ".dispatch_counter").exists()


def test_a_missing_ledger_is_refused(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    ledger = root / "state" / "flow_progress" / "feat_x_progress.md"
    ledger.unlink()
    with pytest.raises(RecordError) as caught:
        _run(_request(tmp_path, root))
    assert str(caught.value) == (
        f"the flow-progress ledger '{ledger}' does not exist;"
        " the setup graph's write_ledger node creates it"
    )


def test_every_planning_entry_resolved_is_done(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, p1="x", p2="-", p3="x")
    _plant_wrapper(root)
    outcome = _run(_request(tmp_path, root))
    assert outcome == PlanningOutcome("done")
    assert outcome.consumed == ()
    assert _agent_calls(tmp_path) == []


def test_a_fresh_walk_runs_to_the_end_committing_in_order(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    outcome = _run(_request(tmp_path, root))
    assert outcome.kind == "run"
    assert isinstance(outcome.exit, End), outcome.exit
    assert (outcome.exit.node, outcome.exit.binding) == ("convergence", "<terminal_handoff>")
    assert _wrapper_calls(root) == ["plan-round --round 0 --flip P1", "task-plan --flip P3"]
    assert drive_record(_records(root)) == [
        _push(root),
        _restore(root),
        "commit-on-branch.sh --artifact plan-round --round 0 --flip P1",
        _push(root),
        "commit-on-branch.sh --artifact task-plan --flip P3",
        _push(root),
    ]
    assert outcome.last_round == 0
    assert outcome.pending_round is None
    assert outcome.pending_nodes == ()
    assert outcome.dispatched_round == 0
    assert outcome.consumed == ()
    assert [call["agent"] for call in _agent_calls(tmp_path)][0] == "task-plan-writer"
    assert sorted(str(call["agent"]) for call in _agent_calls(tmp_path)[1:]) == [
        "architecture-reviewer",
        "task-plan-reviewer",
    ]
    assert outcome.sessions is not None
    assert len(outcome.sessions.rows) == 3
    assert (root / "state" / ".dispatch_counter").read_text(encoding="utf-8") == "3\n"


def test_a_round_passing_with_no_must_fix_keeps_both_files_and_revises_nothing(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    clean = "# Architecture review — round 0\n\nverdict: PASS\nreview_mode: full\n\nNo findings.\n"
    minor = (
        "# Task plan review — round 0\n\nverdict: PASS\nreview_mode: full\n\n"
        "## Should Fix\n\n1. **s** — a\n\n## Nice to Have\n\n1. **n** — b\n"
    )
    returns: dict[str, object] = {
        "architecture-reviewer": [{"review_text": clean}],
        "task-plan-reviewer": [{"review_text": minor}],
    }
    outcome = _run(_request(tmp_path, root, returns))
    assert isinstance(outcome.exit, End), outcome.exit
    assert _wrapper_calls(root) == ["plan-round --round 0 --flip P1", "task-plan --flip P3"]
    assert outcome.last_round == 0
    assert sorted(str(call["agent"]) for call in _agent_calls(tmp_path)) == [
        "architecture-reviewer",
        "task-plan-reviewer",
        "task-plan-writer",
    ]
    state = root / "state"
    architecture = state / "architecture_reviews" / _BRANCH / "review_0.md"
    plan = state / "task_plan_reviews" / _BRANCH / "review_0.md"
    assert architecture.read_text(encoding="utf-8") == clean
    assert plan.read_text(encoding="utf-8") == minor


def test_a_fail_round_is_committed_then_revised_with_its_findings(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    returns: dict[str, object] = {
        "architecture-reviewer": [{"return": {"outcome": "FAIL", "must_fix_count": 1}}]
    }
    outcome = _run(_request(tmp_path, root, returns))
    assert isinstance(outcome.exit, End), outcome.exit
    assert _wrapper_calls(root) == [
        "plan-round --round 0",
        "plan-round --round 1 --flip P1",
        "task-plan --flip P3",
    ]
    assert outcome.last_round == 1
    writers = [call for call in _agent_calls(tmp_path) if call["agent"] == "task-plan-writer"]
    assert len(writers) == 2
    repo = root.resolve()
    assert str(writers[1]["prompt"]).split("\n")[0] == (
        f"Revise the task plan per findings at "
        f"{repo}/state/architecture_reviews/feat_x/review_0.md, "
        f"{repo}/state/task_plan_reviews/feat_x/review_0.md."
    )


def test_a_stop_before_a_call_reports_the_call_as_pending(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root, stop_after="plan-round")
    outcome = _run(_request(tmp_path, root))
    assert isinstance(outcome.exit, Halt), outcome.exit
    assert outcome.exit.reason == "stop"
    assert outcome.pending_nodes == ("push_round_pass",)
    assert outcome.pending_round is None
    assert outcome.last_round == 0
    assert _wrapper_calls(root) == ["plan-round --round 0 --flip P1"]


def test_a_planted_pause_halts_with_the_pending_round(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    (root / "state" / "PAUSE").write_text("", encoding="utf-8")
    outcome = _run(_request(tmp_path, root))
    assert outcome.kind == "run"
    assert isinstance(outcome.exit, Halt), outcome.exit
    assert outcome.exit.reason == "pause"
    assert outcome.pending_round == 0
    assert outcome.pending_nodes == ("plan_writer",)
    assert outcome.dispatched_round is None
    assert outcome.dispatch_cap is None
    assert outcome.last_round is None
    assert _agent_calls(tmp_path) == []
    assert _wrapper_calls(root) == []


def test_a_past_deadline_dispatches_the_first_set_then_halts_before_the_second(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    outcome = _run(_request(tmp_path, root, environ={"HARNESS_JOB_DEADLINE_EPOCH": "1"}))
    assert outcome.kind == "run"
    assert isinstance(outcome.exit, Halt), outcome.exit
    assert outcome.exit.reason == "pause"
    # Two review dispatches fit one concurrent batch of 960s; the deadline is long past.
    assert outcome.time_stop == "960s needed, 0s left before HARNESS_JOB_DEADLINE_EPOCH"
    assert outcome.pending_nodes == ("architecture_review", "plan_review")
    assert [call["agent"] for call in _agent_calls(tmp_path)] == ["task-plan-writer"]
    assert _wrapper_calls(root) == []


def test_no_deadline_runs_past_the_second_set(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    outcome = _run(_request(tmp_path, root))
    assert isinstance(outcome.exit, End), outcome.exit
    assert outcome.time_stop is None
    assert len(_agent_calls(tmp_path)) == 3


def test_an_unreadable_saved_walk_is_narrated_as_rebuilt_from_the_ledger(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    (root / "state" / "PAUSE").write_text("", encoding="utf-8")
    state = walk_state_path(root, "state", _BRANCH, "task_plan_writing")
    state.parent.mkdir(parents=True)
    state.write_text('{"version": 2}', encoding="utf-8")
    narrated: list[str] = []
    outcome = _run(_request(tmp_path, root, narrated=narrated))
    assert isinstance(outcome.exit, Halt), outcome.exit
    lost = [line for line in narrated if line.startswith("walk: ")]
    assert len(lost) == 1, narrated
    assert lost[0].startswith(f"walk: the saved walk could not be read ({state}: "), lost
    assert lost[0].endswith("); rebuilt from the ledger"), lost


def test_an_answered_pair_is_consumed_and_reported(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    pairs = root / "state" / "clarifications" / _BRANCH
    pairs.mkdir(parents=True)
    (pairs / "question_1.md").write_text(
        "Raised by: task-plan-writer\nWhich cache?\n", encoding="utf-8"
    )
    (pairs / "answer_1.md").write_text("Use the shared cache.\n", encoding="utf-8")
    outcome = _run(_request(tmp_path, root))
    assert outcome.consumed == (1,)
    writer = _agent_calls(tmp_path)[0]
    assert writer["agent"] == "task-plan-writer"
    assert "Use the shared cache." in str(writer["prompt"])
    assert "Which cache?" in str(writer["prompt"])


def test_a_pair_appended_to_a_writer_whose_result_is_never_taken_is_not_consumed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    pairs = root / "state" / "clarifications" / _BRANCH
    pairs.mkdir(parents=True)
    (pairs / "question_1.md").write_text(
        "Raised by: task-plan-writer\nWhich cache?\n", encoding="utf-8"
    )
    (pairs / "answer_1.md").write_text("Use the shared cache.\n", encoding="utf-8")
    returns: dict[str, object] = {"task-plan-writer": [{"return": {"outcome": "returned"}}] * 3}
    outcome = _run(_request(tmp_path, root, returns))
    assert outcome.consumed == ()
    calls = _agent_calls(tmp_path)
    assert [call["agent"] for call in calls] == ["task-plan-writer"] * 3
    assert all("Use the shared cache." in str(call["prompt"]) for call in calls)


def test_an_answered_failed_commit_re_runs_only_that_commit(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, p1="x", p2="x")
    wrapper = _plant_wrapper(root, fail_once="task-plan")
    request = _request(tmp_path, root)

    first = _run(request)
    assert isinstance(first.exit, Interrupt), first.exit
    assert (first.exit.node, first.exit.resume) == ("commit_task_plan", "commit_task_plan")
    kind = asyncio.run(
        act_on_exit(
            first,
            graph=request.graph,
            repo_root=root,
            main_repo=root,
            state_dir="state",
            branch=_BRANCH,
            wrapper=wrapper,
            observations=Observations(),
            narrate=lambda _line: None,
            now=datetime(2026, 12, 1, tzinfo=UTC),
        )
    )
    assert kind == "park"
    pairs = root / "state" / "clarifications" / _BRANCH
    assert "Raised by: commit_task_plan (script-driven planning)\n" in (
        pairs / "question_1.md"
    ).read_text(encoding="utf-8")
    (pairs / "answer_1.md").write_text("The remote is back.\n", encoding="utf-8")

    second = _run(request)
    assert isinstance(second.exit, End), second.exit
    assert _wrapper_calls(root) == ["task-plan --flip P3", "task-plan --flip P3"]
    assert _agent_calls(tmp_path) == []
    assert second.consumed == ()


def _act(outcome: PlanningOutcome, request: PlanningRequest, root: Path) -> str:
    return asyncio.run(
        act_on_exit(
            outcome,
            graph=request.graph,
            repo_root=root,
            main_repo=root,
            state_dir="state",
            branch=_BRANCH,
            wrapper=root / "bin" / "commit-on-branch.sh",
            observations=Observations(),
            narrate=lambda _line: None,
            now=datetime(2026, 12, 1, tzinfo=UTC),
        )
    )


def test_a_converging_drive_with_qa_commits_each_flip_once_and_pushes_after_each(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, qa=True)
    _plant_wrapper(root)
    outcome = _run(_request(tmp_path, root))
    assert isinstance(outcome.exit, End), outcome.exit
    assert drive_record(_records(root)) == [
        _push(root),
        _restore(root),
        "commit-on-branch.sh --artifact plan-round --round 0 --flip P1",
        _push(root),
        "commit-on-branch.sh --artifact ui-test-plan --flip P2",
        _push(root),
        "commit-on-branch.sh --artifact task-plan --flip P3",
        _push(root),
    ]
    ledger = (root / _LEDGER).read_text(encoding="utf-8")
    assert ledger.endswith(
        "- [x] P1. Task plan converged\n"
        "- [x] P2. UI-test plan converged\n"
        "- [x] P3. Planning committed\n"
    ), ledger


def test_a_no_ui_drive_commits_the_p2_flip_alone_between_the_round_and_the_task_plan(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, qa=True)
    _plant_wrapper(root)
    returns: dict[str, object] = {
        "ui-tests-plan-writer": [{"return": {"outcome": "no_ui", "reason": "no UI change"}}]
    }
    outcome = _run(_request(tmp_path, root, returns))
    assert isinstance(outcome.exit, End), outcome.exit
    assert drive_record(_records(root)) == [
        _push(root),
        _restore(root),
        "commit-on-branch.sh --artifact plan-round --round 0 --flip P1",
        _push(root),
        "commit-on-branch.sh --artifact ledger-flip --entry P2",
        _push(root),
        "commit-on-branch.sh --artifact task-plan --flip P3",
        _push(root),
    ]


def test_a_held_push_parks_at_its_node_and_the_answer_resumes_there_with_no_restore(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, qa=True)
    _plant_wrapper(root, hold_after="ui-test-plan")
    request = _request(tmp_path, root)

    first = _run(request)
    assert isinstance(first.exit, Interrupt), first.exit
    assert (first.exit.node, first.exit.resume) == ("push_ui_test_plan", "push_ui_test_plan")
    assert _act(first, request, root) == "park"
    pairs = root / "state" / "clarifications" / _BRANCH
    question = (pairs / "question_1.md").read_text(encoding="utf-8")
    assert "Raised by: push_ui_test_plan (script-driven planning)\n" in question, question
    assert f"```text\n{_HELD_PATH}\n```\n" in question, question
    first_record = len(drive_record(_records(root)))
    agents = len(_agent_calls(tmp_path))

    set_push_stdout(_records(root), pushed(_BRANCH))
    (pairs / "answer_1.md").write_text("Pushed by hand.\n", encoding="utf-8")
    second = _run(request)
    assert isinstance(second.exit, End), second.exit
    assert drive_record(_records(root))[first_record:] == [
        _push(root),
        _push(root),
        "commit-on-branch.sh --artifact task-plan --flip P3",
        _push(root),
    ]
    assert len(_agent_calls(tmp_path)) == agents


def test_an_unanswered_held_push_after_p3_stays_parked_and_runs_no_node(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, qa=True)
    _plant_wrapper(root, hold_after="task-plan")
    request = _request(tmp_path, root)

    first = _run(request)
    assert isinstance(first.exit, Interrupt), first.exit
    assert (first.exit.node, first.exit.resume) == ("push_task_plan", "push_task_plan")
    assert _act(first, request, root) == "park"
    wrapper_calls = _wrapper_calls(root)
    agent_calls = _agent_calls(tmp_path)

    second = _run(request)
    assert second == PlanningOutcome("parked", pending_nodes=("push_task_plan",))
    assert _wrapper_calls(root) == wrapper_calls
    assert _agent_calls(tmp_path) == agent_calls
    assert _act(second, request, root) == "park"
    assert not (root / "state" / "clarifications" / _BRANCH / "question_2.md").exists()


def test_a_restore_that_changed_the_run_copy_enters_from_the_ledger_not_the_saved_dispatch(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    (root / "state" / "PAUSE").write_text("", encoding="utf-8")
    paused = _run(_request(tmp_path, root))
    assert isinstance(paused.exit, Halt), paused.exit
    assert paused.pending_nodes == ("plan_writer",)
    (root / "state" / "PAUSE").unlink()
    story_index = root / "state" / "story_plans" / "feat_x_story_plan.md"
    story_index.parent.mkdir(parents=True)
    story_index.write_text("# Story\n", encoding="utf-8")

    set_restore_stdout(_records(root), "restored: 1 tracked, 0 untracked\n")
    narrated: list[str] = []
    outcome = _run(_request(tmp_path, root, narrated=narrated))
    assert isinstance(outcome.exit, End), outcome.exit
    assert "restored: 1 tracked, 0 untracked" in narrated, narrated
    assert sorted(str(call["agent"]) for call in _agent_calls(tmp_path)) == [
        "architecture-reviewer",
        "task-plan-reviewer",
    ]


def test_a_branch_the_remote_deleted_at_publish_is_a_fault_naming_it(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    set_push_stdout(_records(root), _GONE + "\n")
    with pytest.raises(PushPointError) as caught:
        _run(_request(tmp_path, root))
    assert str(caught.value) == f"publish: the remote deleted this run's branch: {_GONE}"
    assert drive_record(_records(root)) == [_push(root)]
    assert _agent_calls(tmp_path) == []
    assert _wrapper_calls(root) == []


def test_no_node_session_inherits_the_flow_hosts_python_environment(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root)
    _plant_wrapper(root)
    _run(_request(tmp_path, root))
    calls = _agent_calls(tmp_path)
    assert len(calls) == 3
    assert [(call["VIRTUAL_ENV"], call["PYTHONPATH"]) for call in calls] == [(None, None)] * 3


def test_at_most_five_node_sessions_run_at_once(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    _plant_repo(root, parity=True)
    _plant_wrapper(root)
    returns: dict[str, object] = {
        agent: [{"sleep": 0.2}]
        for agent in ("business-parity-reviewer", "architecture-reviewer", "task-plan-reviewer")
    }
    outcome = _run(_request(tmp_path, root, returns))
    assert isinstance(outcome.exit, End), outcome.exit
    calls = _agent_calls(tmp_path)
    assert len(calls) == 4
    events: list[tuple[int, int]] = []
    for call in calls:
        start, end = call["start"], call["end"]
        assert isinstance(start, int) and isinstance(end, int)
        events.extend(((start, 1), (end, -1)))
    running = peak = 0
    for _, change in sorted(events, key=lambda event: (event[0], event[1])):
        running += change
        peak = max(peak, running)
    assert peak <= 5
