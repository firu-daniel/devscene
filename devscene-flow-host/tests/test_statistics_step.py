"""The rule this file exists to enforce: no failure of the branch-statistics step parks the run but
a tick that did not land. `StatisticsExecutor` narrates the heartbeat, returns the inner result
unchanged, and logs a `not_written` cause, with one observation, and every `Failed` but
`undelivered`, with none. `commit_statistics` makes one pushed `statistics --flip Ds` commit,
retries a ref lock alone up to three attempts, and answers `not_committed`, never a `Failed`, for a
missing file and for every refused or wrongly landed commit. `tick_statistics` ticks `Ds` and always
makes the pushed `ledger-flip --entry Ds` commit, a refusal a `Failed`. A push that did not land is
logged and changes no outcome. `STATISTICS_FUNCTIONS` binds exactly the shipped graph's functions.
Over a round's `R5s` and `statistics-update` with `require_change`, a file `HEAD` already holds is
`not_committed` with no wrapper call while `R5s` is open in `HEAD`, and is committed when `R5s` is
`[x]` there.

The worktree and the main checkout are planted under `tmp_path`; only the main checkout carries a
configuration and a commit wrapper, a bash script that logs its argv, prints a planted return block
and exits with a planted code per call. The `require_change` cases make the worktree a git
repository holding the planted ledger and file. Every expected value is a literal written from the
task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The real wrapper's `statistics` and `ledger-flip` kinds: its own suite's.
- The walk over the graph and its exits: the row runner's suite's.
"""

import asyncio
import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import (
    Call,
    Completed,
    Dispatch,
    Failed,
    FunctionNode,
    NodeResult,
    load_graph_file,
)

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.statistics_step import (
    STATISTICS_FUNCTIONS,
    StatisticsExecutor,
    StatisticsFunctions,
)
from round_fixtures import commit, git

_GRAPH = load_graph_file(
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_branch_statistics.graph.json"
)
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_FILE: Final = "harness-runs/branch_statistics/feat_x/statistics.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] G.      Gates\n- [ ] Ds.     Statistics\n"
_DONE_LEDGER: Final = "# Flow progress\n\n- [x] G.      Gates\n- [x] Ds.     Statistics\n"
_ROUND_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] R5.     Gates\n- [ ] R5s.    Statistics\n"
_ROUND_DONE_LEDGER: Final = "# Flow progress\n\n- [x] R5.     Gates\n- [x] R5s.    Statistics\n"
_HEARTBEAT: Final = "[D · statistics · iter 0] → statistics-plan-writer"
_LOCKED: Final = (4, "error: a ref lock is held\n")
_NOTHING: Final = (3, "error: nothing to commit\n")
_COMMITTED_LINE: Final = (
    "D: branch statistics committed: 1234567 chore: Add branch statistics for feat_x"
)
_TICKED_LINE: Final = "D: ledger entry Ds ticked: 1234567 chore: Flow progress Ds for feat_x"
_PUSH_OBSERVATION: Final = (
    "silent-failure",
    "A branch-statistics commit could not be pushed",
    "pushed: failed",
    "the landed commit stays unpushed until the next push",
)


def _statistics_return(*, files: int = 2, pushed: str = "yes") -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Add branch statistics for feat_x\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        "ledger_flipped: - [x] Ds.     Statistics\n"
        f"pushed: {pushed}\n"
    )


def _tick_return(*, files: int = 1, pushed: str = "yes") -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Flow progress Ds for feat_x\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        "ledger_flipped: none\n"
        f"pushed: {pushed}\n"
    )


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        super().add(category, problem, evidence, cost)
        self.added.append((category, problem, evidence, cost))


# --- the writer ---------------------------------------------------------------------------------


class _Stub:
    def __init__(self, result: NodeResult) -> None:
        self._result = result
        self.dispatched: list[Dispatch] = []

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self.dispatched.append(dispatch)
        return self._result


def _dispatch(node: str = "write") -> Dispatch:
    return Dispatch(node, "statistics-plan-writer", None, {}, None, None, (), ())


def _write(
    result: NodeResult, document: Mapping[str, object] | None = None, *, attempts: int = 1
) -> tuple[list[str], _Observations]:
    lines: list[str] = []
    observations = _Observations()
    inner = _Stub(result)
    executor = StatisticsExecutor(
        inner,
        graph=_GRAPH,
        documents={"write": document}.get,
        narrate=lines.append,
        observations=observations,
    )
    dispatch = _dispatch()
    for _ in range(attempts):
        assert asyncio.run(executor.run(dispatch)) is result
    assert inner.dispatched == [dispatch] * attempts
    return lines, observations


def test_a_written_return_logs_the_heartbeat_alone() -> None:
    lines, observations = _write(Completed("written"), {"outcome": "written"})
    assert lines == [_HEARTBEAT]
    assert observations.added == []


def test_not_written_logs_its_cause_on_one_line_and_is_observed() -> None:
    lines, observations = _write(
        Completed("not_written"),
        {"outcome": "not_written", "cause": "the story index\nis missing"},
    )
    assert lines == [_HEARTBEAT, "D: no branch statistics: the story index is missing"]
    assert observations.added == [
        (
            "silent-failure",
            "The statistics writer wrote no branch statistics",
            "the story index is missing",
            "the run closes without branch statistics",
        )
    ]


def test_a_carriage_return_in_the_cause_reads_the_same_in_the_log_and_the_observation() -> None:
    lines, observations = _write(
        Completed("not_written"),
        {"outcome": "not_written", "cause": "the story index\r\nis missing"},
    )
    assert lines == [_HEARTBEAT, "D: no branch statistics: the story index  is missing"]
    assert [evidence for _, _, evidence, _ in observations.added] == ["the story index  is missing"]


def test_not_written_with_no_document_says_the_cause_is_not_reported() -> None:
    lines, observations = _write(Completed("not_written"))
    assert lines == [_HEARTBEAT, "D: no branch statistics: not reported"]
    assert len(observations.added) == 1


@pytest.mark.parametrize("failure", ["agent", "infra"])
def test_a_failed_writer_is_logged_once_per_attempt_and_not_observed(failure: str) -> None:
    result = Failed("agent", "no\nreturn") if failure == "agent" else Failed("infra", "no\nreturn")
    lines, observations = _write(result, attempts=2)
    assert lines == [_HEARTBEAT, "D: the statistics writer failed: no return"] * 2
    assert observations.added == []


def test_an_undelivered_writer_is_not_logged_as_a_failure() -> None:
    lines, observations = _write(Failed("undelivered", "usage limit"))
    assert lines == [_HEARTBEAT]
    assert observations.added == []


def test_a_node_that_dispatches_nothing_is_a_value_error() -> None:
    executor = StatisticsExecutor(
        _Stub(Completed("written")),
        graph=_GRAPH,
        documents=lambda node: None,
        narrate=lambda line: None,
        observations=Observations(),
    )
    with pytest.raises(ValueError) as raised:
        asyncio.run(executor.run(_dispatch("commit")))
    assert str(raised.value) == "graph has no dispatch node 'commit'"


# --- the functions ------------------------------------------------------------------------------


class _Run:
    def __init__(
        self,
        tmp_path: Path,
        calls: Sequence[tuple[int, str]],
        *,
        file: bool = True,
        ledger: str | None = _OPEN_LEDGER,
        config: bool = True,
        entry: str = "Ds",
        artifact: str = "statistics",
        require_change: bool = False,
        committed: bool = False,
    ) -> None:
        """`calls` is one `(exit code, stdout)` per wrapper call, in order. `committed` makes the
        worktree a git repository whose `HEAD` holds the planted ledger and file."""
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.lines: list[str] = []
        self.observations = _Observations()
        scripts = self.main / "tools"
        scripts.mkdir(parents=True)
        if config:
            (self.main / "devscene.config.json").write_text(
                json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "tools"}),
                encoding="utf-8",
            )
        for n, (code, stdout) in enumerate(calls, start=1):
            (scripts / f"stdout_{n}.txt").write_text(stdout, encoding="utf-8")
            (scripts / f"code_{n}.txt").write_text(f"{code}\n", encoding="utf-8")
        wrapper = scripts / "commit-on-branch.sh"
        wrapper.write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
            'n="$(wc -l <"$here/calls.log" | tr -d " ")"\n'
            'cat "$here/stdout_$n.txt"\n'
            'exit "$(cat "$here/code_$n.txt")"\n',
            encoding="utf-8",
        )
        self.worktree.mkdir()
        self.ledger = self.worktree / _LEDGER_REL
        self.ledger.parent.mkdir(parents=True)
        if ledger is not None:
            self.ledger.write_text(ledger, encoding="utf-8")
        if file:
            statistics = self.worktree / _FILE
            statistics.parent.mkdir(parents=True)
            statistics.write_text("# Statistics\n", encoding="utf-8")
        if committed:
            git(self.worktree, "init", "-q", "-b", _BRANCH)
            commit(self.worktree, [self.worktree / _STATE], "plant")
        self.functions = StatisticsFunctions(
            repo_root=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            branch=_BRANCH,
            narrate=self.lines.append,
            observations=self.observations,
            latch=HeldPushLatch(),
            entry=entry,
            artifact=artifact,
            require_change=require_change,
        )

    def run(self, node: str, function: str) -> NodeResult:
        call = Call(node, function, MappingProxyType({}), MappingProxyType({}), (), ())
        return asyncio.run(self.functions.run(call))

    def commit(self) -> NodeResult:
        return self.run("commit", "commit_statistics")

    def tick(self) -> NodeResult:
        return self.run("tick", "tick_statistics")

    def wrapper_calls(self) -> list[str]:
        log = self.main / "tools" / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def commit_call(self) -> str:
        return f"--repo {self.worktree} --artifact statistics --flip Ds --push"

    @property
    def tick_call(self) -> str:
        return f"--repo {self.worktree} --artifact ledger-flip --entry Ds --push"


@pytest.fixture(autouse=True)
def _no_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _refused(cause: str) -> tuple[str, str, str, str]:
    return (
        "silent-failure",
        "The branch statistics were written but not committed",
        cause,
        "the branch statistics are missing from the branch",
    )


def test_the_table_binds_exactly_the_graphs_functions(tmp_path: Path) -> None:
    assert dict(STATISTICS_FUNCTIONS) == {
        "commit_statistics": "committed",
        "tick_statistics": "committed",
    }
    named = {node.function for node in _GRAPH.nodes.values() if isinstance(node, FunctionNode)}
    assert named == {"commit_statistics", "tick_statistics"}
    functions = _Run(tmp_path, []).functions
    assert functions.provides("commit_statistics")
    assert functions.provides("tick_statistics")
    assert not functions.provides("flip_run_gates")


def test_an_unknown_function_is_a_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError) as raised:
        _Run(tmp_path, []).run("x", "flip_run_gates")
    assert str(raised.value) == "StatisticsFunctions provides no function 'flip_run_gates'"


# --- commit_statistics --------------------------------------------------------------------------


def test_the_file_the_tick_and_the_push_go_in_one_call(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_statistics_return()])
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls() == [run.commit_call]
    assert run.lines == [_COMMITTED_LINE]
    assert run.observations.added == []


def test_a_missing_file_is_not_committed_before_any_effect(tmp_path: Path) -> None:
    run = _Run(tmp_path, [], file=False)
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls() == []
    assert run.ledger.read_text(encoding="utf-8") == _OPEN_LEDGER
    assert run.lines == [
        "D: the branch statistics were not committed: "
        "the writer returned written and wrote no "
        "harness-runs/branch_statistics/feat_x/statistics.md"
    ]
    assert run.observations.added == [
        (
            "silent-failure",
            "The statistics writer reported a file it did not write",
            "the writer returned written and wrote no "
            "harness-runs/branch_statistics/feat_x/statistics.md",
            "the run closes without branch statistics",
        )
    ]


def test_nothing_to_commit_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_NOTHING])
    assert run.commit() == Completed("committed")
    assert run.lines == ["D: branch statistics committed: not reported"]
    assert run.observations.added == []


def test_a_ref_lock_that_clears_on_the_second_call_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_LOCKED, _statistics_return()])
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls() == [run.commit_call] * 2
    assert run.lines == [_COMMITTED_LINE]
    assert run.observations.added == []


def test_a_ref_lock_that_never_clears_is_not_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_LOCKED] * 3)
    cause = "commit-on-branch.sh --artifact statistics exited 4: a ref lock is held"
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls() == [run.commit_call] * 3
    assert run.lines == [f"D: the branch statistics were not committed: {cause}"]
    assert run.observations.added == [_refused(cause)]


def test_a_refused_commit_is_not_committed_and_not_retried(tmp_path: Path) -> None:
    run = _Run(tmp_path, [(1, "error: the ledger carries no Ds entry\n")])
    cause = "commit-on-branch.sh --artifact statistics exited 1: the ledger carries no Ds entry"
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls() == [run.commit_call]
    assert run.lines == [f"D: the branch statistics were not committed: {cause}"]
    assert run.observations.added == [_refused(cause)]


def test_an_unreadable_configuration_is_not_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [], config=False)
    cause = f"no devscene.config.json at {run.main}"
    assert run.commit() == Completed("not_committed")
    assert run.lines == [f"D: the branch statistics were not committed: {cause}"]
    assert run.observations.added == [_refused(cause)]


def test_a_commit_that_landed_wrong_is_not_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_statistics_return(files=0)])
    cause = "commit_sha: 1234567 — files_committed: 0"
    assert run.commit() == Completed("not_committed")
    assert run.lines == [f"D: the branch statistics were not committed: {cause}"]
    assert run.observations.added == [_refused(cause)]


@pytest.mark.parametrize("value", ["refused", "gone", "no", "failed"])
def test_a_push_that_did_not_land_is_logged_and_changes_no_outcome(
    tmp_path: Path, value: str
) -> None:
    run = _Run(tmp_path, [_statistics_return(pushed=value)])
    assert run.commit() == Completed("committed")
    assert run.lines == [_COMMITTED_LINE, f"D: the push did not land: {value}"]
    assert run.observations.added == ([_PUSH_OBSERVATION] if value == "failed" else [])


# --- tick_statistics ----------------------------------------------------------------------------


def test_the_tick_flips_ds_and_commits_it(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_return()], file=False)
    assert run.tick() == Completed("committed")
    assert run.ledger.read_text(encoding="utf-8") == _DONE_LEDGER
    assert run.wrapper_calls() == [run.tick_call]
    assert run.lines == [_TICKED_LINE]
    assert run.observations.added == []


def test_a_re_run_over_a_ticked_uncommitted_entry_still_commits(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_return()], ledger=_DONE_LEDGER)
    assert run.tick() == Completed("committed")
    assert run.ledger.read_text(encoding="utf-8") == _DONE_LEDGER
    assert run.wrapper_calls() == [run.tick_call]
    assert run.lines == [_TICKED_LINE]


def test_a_tick_with_nothing_to_commit_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_NOTHING], ledger=_DONE_LEDGER)
    assert run.tick() == Completed("committed")
    assert run.lines == ["D: ledger entry Ds ticked: not reported"]


def test_a_refused_tick_is_an_agent_failure(tmp_path: Path) -> None:
    run = _Run(tmp_path, [(1, "error: refused\n")])
    assert run.tick() == Failed(
        "agent", "commit-on-branch.sh --artifact ledger-flip exited 1: refused"
    )
    assert run.lines == []


def test_a_ref_lock_at_the_tick_is_an_infra_failure_not_retried_here(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_LOCKED])
    assert run.tick() == Failed(
        "infra", "commit-on-branch.sh --artifact ledger-flip exited 4: a ref lock is held"
    )
    assert run.wrapper_calls() == [run.tick_call]


def test_a_missing_ledger_fails_the_tick_before_the_wrapper(tmp_path: Path) -> None:
    run = _Run(tmp_path, [], ledger=None)
    assert run.tick() == Failed("agent", f"the ledger '{_LEDGER_REL}' does not exist")
    assert run.wrapper_calls() == []


def test_a_tick_that_landed_wrong_is_landed_wrong(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_return(files=0)])
    assert run.tick() == Completed("landed_wrong", "commit_sha: 1234567 — files_committed: 0")
    assert run.lines == []


def test_a_failed_push_after_the_tick_is_logged_and_observed(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_return(pushed="failed")])
    assert run.tick() == Completed("committed")
    assert run.lines == [_TICKED_LINE, "D: the push did not land: failed"]
    assert run.observations.added == [_PUSH_OBSERVATION]


# --- a round's entry and artifact ---------------------------------------------------------------


def _round(tmp_path: Path, calls: Sequence[tuple[int, str]], *, ledger: str) -> _Run:
    return _Run(
        tmp_path,
        calls,
        ledger=ledger,
        entry="R5s",
        artifact="statistics-update",
        require_change=True,
        committed=True,
    )


def _update_return() -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Update branch statistics for feat_x\n"
        "files_committed: 2\n"
        "plan_flipped: none\n"
        "ledger_flipped: - [x] R5s.    Statistics\n"
        "pushed: yes\n"
    )


def test_a_changed_round_file_is_one_update_commit(tmp_path: Path) -> None:
    run = _round(tmp_path, [_update_return()], ledger=_ROUND_OPEN_LEDGER)
    (run.worktree / _FILE).write_text("# Statistics\n\nRound 5\n", encoding="utf-8")
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls() == [
        f"--repo {run.worktree} --artifact statistics-update --flip R5s --push"
    ]
    assert run.lines == [
        "D: branch statistics committed: 1234567 chore: Update branch statistics for feat_x"
    ]
    assert run.observations.added == []


def test_a_round_file_as_head_holds_it_is_not_committed_before_any_effect(
    tmp_path: Path,
) -> None:
    run = _round(tmp_path, [], ledger=_ROUND_OPEN_LEDGER)
    assert run.commit() == Completed("not_committed")
    assert run.wrapper_calls() == []
    assert run.ledger.read_text(encoding="utf-8") == _ROUND_OPEN_LEDGER
    assert run.lines == [
        "D: the branch statistics were not committed: "
        "the writer returned written and left "
        "harness-runs/branch_statistics/feat_x/statistics.md as HEAD holds it"
    ]
    assert run.observations.added == [
        (
            "silent-failure",
            "The statistics writer reported an update it did not make",
            "the writer returned written and left "
            "harness-runs/branch_statistics/feat_x/statistics.md as HEAD holds it",
            "the branch statistics stay as HEAD holds them",
        )
    ]


def test_a_round_file_as_head_holds_it_with_r5s_ticked_in_head_is_committed(
    tmp_path: Path,
) -> None:
    run = _round(tmp_path, [_NOTHING], ledger=_ROUND_DONE_LEDGER)
    assert run.commit() == Completed("committed")
    assert run.wrapper_calls() == [
        f"--repo {run.worktree} --artifact statistics-update --flip R5s --push"
    ]
    assert run.lines == ["D: branch statistics committed: not reported"]
    assert run.observations.added == []


def test_the_round_tick_flips_r5s_and_commits_it(tmp_path: Path) -> None:
    tick = (
        0,
        (
            "commit_sha: 1234567\n"
            "subject: chore: Flow progress R5s for feat_x\n"
            "files_committed: 1\n"
            "plan_flipped: none\n"
            "ledger_flipped: none\n"
            "pushed: yes\n"
        ),
    )
    run = _round(tmp_path, [tick], ledger=_ROUND_OPEN_LEDGER)
    assert run.tick() == Completed("committed")
    assert run.ledger.read_text(encoding="utf-8") == _ROUND_DONE_LEDGER
    assert run.wrapper_calls() == [
        f"--repo {run.worktree} --artifact ledger-flip --entry R5s --push"
    ]
    assert run.lines == ["D: ledger entry R5s ticked: 1234567 chore: Flow progress R5s for feat_x"]
    assert run.observations.added == []
