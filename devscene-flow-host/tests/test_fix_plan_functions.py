"""The rule this file exists to enforce: `FixPlanFunctions` runs the fix-planning graph's five
functions — `commit_lessons` one `lessons` commit; `commit_fix_plan_draft` one
`fix-plan-round-partial` commit numbered one past the highest review file of the round's two
findings folders; `commit_fix_plan_round` one `fix-plan-round` commit numbered by the call's last
closed round, with `--flip <args.flip>` when given; `commit_fix_plan` one `fix-plan --flip
<args.flip>` commit; every commit without `--push` — and `push_branch` one `push-branch.sh
--hold-workflows` run. A commit answers `Completed("committed")`, nothing to commit included, a
landing its return block contradicts `Completed("landed_wrong", <reason>)`, the wrapper's exit 4
`Failed("infra")` and another refusal `Failed("agent", <its message>)`; a flip naming no
fix-planning entry, and a round commit with no closed round, are `Failed("agent")` with no child
run; a push answers by its kind. `commit_review_round` pushes only when asked.

Every wrapper and push script is a fake planted under `tmp_path` that logs its whole argv. Every
expected value is a literal written from the task plan's contract, never taken from the code under
test. The graph is the shipped one, its `{review_round}` filled here.

Deliberately not covered:
- The real `commit-on-branch.sh` and `push-branch.sh`, `commit_artifact`'s exit mapping and the
  push line classification: `tests/test_commit_points.py`, `tests/test_push_points.py` and the
  scripts' own suites.
- A walk over the graph: the fix-planning row's suite.
"""

import asyncio
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import (
    Call,
    Completed,
    DispatchNode,
    Failed,
    FlowGraph,
    MilestonePassage,
    Passage,
    RoundPassage,
    load_graph_file,
)

from devscene_flow_host.host.fix_plan_functions import (
    FIX_PLAN_FUNCTIONS,
    FixPlanFunctions,
    commit_review_round,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import PushPointError

_GRAPH = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "user_review_fix_planning.graph.json"
)
_SHA = "0123456789abcdef0123456789abcdef01234567"
_PARITY = "state/business_parity_user_review_reviews/feat_x/user_review_{n}"
_ARCHITECTURE = "state/architecture_user_review_reviews/feat_x/user_review_{n}"
_R1_FLIPPED = "- [x] R1. Fix plan converged"
_R2_FLIPPED = "- [x] R2. Fix plan committed"
_PUSHED = "push-branch.sh: pushed feat_x to origin\n"


class _RecordingObservations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self.added.append((category, problem, evidence, cost))


def _plant_wrapper(
    tmp_path: Path, *, status: int = 0, ledger_flipped: str = "none", files: int = 2
) -> Path:
    wrapper = tmp_path / "bin" / "commit-on-branch.sh"
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    (wrapper.parent / "return.out").write_text(
        f"commit_sha: {_SHA}\n"
        "subject: chore: fix-plan artifact for feat_x\n"
        f"files_committed: {files}\n"
        "plan_flipped: none\n"
        f"ledger_flipped: {ledger_flipped}\n"
        "pushed: not requested\n",
        encoding="utf-8",
    )
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
        f'if [ {status} -eq 0 ]; then cat "$here/return.out"; '
        f"elif [ {status} -eq 3 ]; then echo 'error: nothing to commit'; "
        "else echo 'error: refused'; fi\n"
        f"exit {status}\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return wrapper


def _plant_push(tmp_path: Path, stdout: str = _PUSHED) -> Path:
    script = tmp_path / "bin" / "push-branch.sh"
    script.parent.mkdir(parents=True, exist_ok=True)
    (script.parent / "push.out").write_text(stdout, encoding="utf-8")
    script.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'push %s\\n\' "$*" >>"$here/calls.log"\n'
        'cat "$here/push.out"\n',
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def _calls(tmp_path: Path) -> list[str]:
    log = tmp_path / "bin" / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _root(tmp_path: Path) -> Path:
    root = tmp_path / "worktree"
    root.mkdir(exist_ok=True)
    return root


def _argv(tmp_path: Path, tail: str) -> str:
    return f"--repo {tmp_path / 'worktree'} --artifact {tail}"


def _bound_graph(review_round: int) -> FlowGraph:
    graph = load_graph_file(_GRAPH)
    nodes = {
        name: replace(
            node,
            findings_folder=node.findings_folder.replace("{review_round}", str(review_round)),
        )
        if isinstance(node, DispatchNode) and node.findings_folder is not None
        else node
        for name, node in graph.nodes.items()
    }
    return replace(graph, nodes=MappingProxyType(nodes))


def _run(
    tmp_path: Path,
    node: str,
    function: str,
    *,
    review_round: int = 1,
    flip: str | None = None,
    passed: tuple[Passage, ...] = (),
    wrapper: Path | None = None,
    push: Path | None = None,
    observations: Observations | None = None,
) -> object:
    functions = FixPlanFunctions(
        _bound_graph(review_round),
        repo_root=_root(tmp_path),
        state_dir="state",
        branch="feat_x",
        review_round=review_round,
        commit_wrapper=wrapper if wrapper is not None else _plant_wrapper(tmp_path),
        push_script=push if push is not None else _plant_push(tmp_path),
        observations=observations if observations is not None else _RecordingObservations(),
    )
    args = MappingProxyType({} if flip is None else {"flip": flip})
    return asyncio.run(functions.run(Call(node, function, args, {}, (), passed)))


def _plant_review(tmp_path: Path, folder: str, review_round: int, number: int) -> None:
    path = _root(tmp_path) / folder.format(n=review_round) / f"review_{number}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("verdict: FAIL\n", encoding="utf-8")


# --- The commits --------------------------------------------------------------------------------


@pytest.mark.parametrize("review_round", [1, 2])
def test_commit_lessons_is_one_lessons_commit(tmp_path: Path, review_round: int) -> None:
    result = _run(tmp_path, "commit_lessons", "commit_lessons", review_round=review_round)

    assert result == Completed("committed")
    assert _calls(tmp_path) == [_argv(tmp_path, "lessons")]


@pytest.mark.parametrize("review_round", [1, 2])
def test_a_first_draft_is_numbered_0(tmp_path: Path, review_round: int) -> None:
    result = _run(tmp_path, "commit_draft", "commit_fix_plan_draft", review_round=review_round)

    assert result == Completed("committed")
    assert _calls(tmp_path) == [
        _argv(tmp_path, f"fix-plan-round-partial --round {review_round} --iteration 0")
    ]


@pytest.mark.parametrize(
    ("parity", "architecture", "expected"),
    [((0,), (), 1), ((), (0, 1), 2), ((0, 1), (0, 1, 2), 3), ((0, 1, 2, 3), (0,), 4)],
)
def test_a_draft_is_numbered_one_past_the_highest_review_of_either_gate(
    tmp_path: Path, parity: tuple[int, ...], architecture: tuple[int, ...], expected: int
) -> None:
    for number in parity:
        _plant_review(tmp_path, _PARITY, 2, number)
    for number in architecture:
        _plant_review(tmp_path, _ARCHITECTURE, 2, number)

    result = _run(tmp_path, "commit_draft", "commit_fix_plan_draft", review_round=2)

    assert result == Completed("committed")
    assert _calls(tmp_path) == [
        _argv(tmp_path, f"fix-plan-round-partial --round 2 --iteration {expected}")
    ]


def test_a_draft_reads_no_other_user_review_rounds_files(tmp_path: Path) -> None:
    _plant_review(tmp_path, _ARCHITECTURE, 1, 4)

    _run(tmp_path, "commit_draft", "commit_fix_plan_draft", review_round=2)

    assert _calls(tmp_path) == [_argv(tmp_path, "fix-plan-round-partial --round 2 --iteration 0")]


@pytest.mark.parametrize("review_round", [1, 2])
def test_a_passed_round_is_committed_under_its_last_number_with_its_flip(
    tmp_path: Path, review_round: int
) -> None:
    result = _run(
        tmp_path,
        "commit_round_pass",
        "commit_fix_plan_round",
        review_round=review_round,
        flip="R1",
        passed=(
            RoundPassage("fix_plan_round", 2, "fail"),
            RoundPassage("fix_plan_round", 3, "pass"),
            MilestonePassage("R1"),
        ),
        wrapper=_plant_wrapper(tmp_path, ledger_flipped=_R1_FLIPPED),
    )

    assert result == Completed("committed")
    assert _calls(tmp_path) == [
        _argv(tmp_path, f"fix-plan-round --round {review_round} --iteration 3 --flip R1")
    ]


@pytest.mark.parametrize("review_round", [1, 2])
def test_a_failed_round_is_committed_with_no_flip(tmp_path: Path, review_round: int) -> None:
    result = _run(
        tmp_path,
        "commit_round_fail",
        "commit_fix_plan_round",
        review_round=review_round,
        passed=(RoundPassage("fix_plan_round", 0, "fail"),),
    )

    assert result == Completed("committed")
    assert _calls(tmp_path) == [
        _argv(tmp_path, f"fix-plan-round --round {review_round} --iteration 0")
    ]


def test_a_round_commit_with_no_closed_round_fails_as_the_agent(tmp_path: Path) -> None:
    result = _run(
        tmp_path, "commit_round_fail", "commit_fix_plan_round", passed=(MilestonePassage("R1"),)
    )

    assert result == Failed(
        "agent", "commit_fix_plan_round at 'commit_round_fail' carries no closed round"
    )
    assert _calls(tmp_path) == []


@pytest.mark.parametrize("review_round", [1, 2])
def test_commit_fix_plan_commits_the_plan_with_its_flip(tmp_path: Path, review_round: int) -> None:
    result = _run(
        tmp_path,
        "commit_fix_plan",
        "commit_fix_plan",
        review_round=review_round,
        flip="R2",
        wrapper=_plant_wrapper(tmp_path, ledger_flipped=_R2_FLIPPED),
    )

    assert result == Completed("committed")
    assert _calls(tmp_path) == [_argv(tmp_path, f"fix-plan --round {review_round} --flip R2")]


@pytest.mark.parametrize(
    ("node", "function", "flip"),
    [
        ("commit_round_pass", "commit_fix_plan_round", "R3"),
        ("commit_fix_plan", "commit_fix_plan", "R3"),
        ("commit_fix_plan", "commit_fix_plan", None),
    ],
)
def test_a_flip_naming_no_fix_planning_entry_fails_with_no_child_run(
    tmp_path: Path, node: str, function: str, flip: str | None
) -> None:
    result = _run(
        tmp_path,
        node,
        function,
        flip=flip,
        passed=(RoundPassage("fix_plan_round", 0, "pass"),),
    )

    assert result == Failed("agent", f"{function} at '{node}' flips no fix-planning entry")
    assert _calls(tmp_path) == []


# --- How a commit answers -----------------------------------------------------------------------

_COMMITS = [
    ("commit_lessons", "commit_lessons", None, "lessons"),
    ("commit_draft", "commit_fix_plan_draft", None, "fix-plan-round-partial"),
    ("commit_round_pass", "commit_fix_plan_round", "R1", "fix-plan-round"),
    ("commit_fix_plan", "commit_fix_plan", "R2", "fix-plan"),
]


def _answer(tmp_path: Path, node: str, function: str, flip: str | None, wrapper: Path) -> object:
    return _run(
        tmp_path,
        node,
        function,
        flip=flip,
        passed=(RoundPassage("fix_plan_round", 0, "pass"),),
        wrapper=wrapper,
    )


@pytest.mark.parametrize(("node", "function", "flip", "kind"), _COMMITS)
def test_nothing_to_commit_is_committed(
    tmp_path: Path, node: str, function: str, flip: str | None, kind: str
) -> None:
    wrapper = _plant_wrapper(tmp_path, status=3)

    assert _answer(tmp_path, node, function, flip, wrapper) == Completed("committed")
    assert len(_calls(tmp_path)) == 1


@pytest.mark.parametrize(("node", "function", "flip", "kind"), _COMMITS)
def test_a_ref_lock_fails_as_infra(
    tmp_path: Path, node: str, function: str, flip: str | None, kind: str
) -> None:
    wrapper = _plant_wrapper(tmp_path, status=4)

    assert _answer(tmp_path, node, function, flip, wrapper) == Failed(
        "infra", f"commit-on-branch.sh --artifact {kind} exited 4: refused"
    )


@pytest.mark.parametrize(("node", "function", "flip", "kind"), _COMMITS)
def test_a_refused_commit_fails_as_the_agent(
    tmp_path: Path, node: str, function: str, flip: str | None, kind: str
) -> None:
    wrapper = _plant_wrapper(tmp_path, status=1)

    assert _answer(tmp_path, node, function, flip, wrapper) == Failed(
        "agent", f"commit-on-branch.sh --artifact {kind} exited 1: refused"
    )


@pytest.mark.parametrize(("node", "function", "flip", "kind"), _COMMITS)
def test_a_commit_of_no_file_is_landed_wrong(
    tmp_path: Path, node: str, function: str, flip: str | None, kind: str
) -> None:
    wrapper = _plant_wrapper(tmp_path, files=0)

    assert _answer(tmp_path, node, function, flip, wrapper) == Completed(
        "landed_wrong",
        "commit_sha: 0123456789abcdef0123456789abcdef01234567 — files_committed: 0",
    )


@pytest.mark.parametrize(
    ("node", "function", "flip"),
    [
        ("commit_round_pass", "commit_fix_plan_round", "R1"),
        ("commit_fix_plan", "commit_fix_plan", "R2"),
    ],
)
def test_a_flip_that_did_not_land_is_landed_wrong(
    tmp_path: Path, node: str, function: str, flip: str
) -> None:
    wrapper = _plant_wrapper(tmp_path, ledger_flipped="none")

    assert _answer(tmp_path, node, function, flip, wrapper) == Completed(
        "landed_wrong",
        f"commit_sha: 0123456789abcdef0123456789abcdef01234567 — ledger_flipped: none, not {flip}",
    )


@pytest.mark.parametrize(
    ("partial", "flip", "push", "tail"),
    [
        (False, None, True, "fix-plan-round --round 2 --iteration 4 --push"),
        (True, None, True, "fix-plan-round-partial --round 2 --iteration 4 --push"),
        (False, "R1", False, "fix-plan-round --round 2 --iteration 4 --flip R1"),
    ],
)
def test_commit_review_round_takes_its_kind_flip_and_push_from_the_caller(
    tmp_path: Path, partial: bool, flip: str | None, push: bool, tail: str
) -> None:
    wrapper = _plant_wrapper(tmp_path)

    result = asyncio.run(
        commit_review_round(wrapper, _root(tmp_path), 2, 4, partial=partial, flip=flip, push=push)
    )

    assert result.commit_sha == _SHA
    assert _calls(tmp_path) == [_argv(tmp_path, tail)]


# --- The push -----------------------------------------------------------------------------------


def _push(tmp_path: Path, stdout: str) -> tuple[object, _RecordingObservations]:
    observations = _RecordingObservations()
    push = _plant_push(tmp_path, stdout)
    result = _run(tmp_path, "push_draft", "push_branch", push=push, observations=observations)
    return result, observations


def test_a_pushed_push_is_pushed_and_runs_the_held_form(tmp_path: Path) -> None:
    result, observations = _push(tmp_path, _PUSHED)

    assert result == Completed("pushed")
    assert _calls(tmp_path) == [f"push --hold-workflows {tmp_path / 'worktree'}"]
    assert observations.added == []


def test_a_failed_push_is_pushed_with_one_observation(tmp_path: Path) -> None:
    line = (
        "push-branch.sh: push failed for feat_x: origin has commits this branch does not"
        " (not retried)"
    )
    result, observations = _push(tmp_path, f"{line}\n")

    assert result == Completed("pushed")
    assert observations.added == [
        (
            "silent-failure",
            "A push node could not publish a landed commit",
            line,
            "the landed commit stays unpushed until the next push",
        )
    ]


def test_a_held_push_is_push_held_with_the_held_paths(tmp_path: Path) -> None:
    result, _ = _push(
        tmp_path,
        "push-branch.sh: holding the push: the commits to send change a file under "
        ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
        "push-branch.sh: held workflow path: .github/workflows/ci.yml\n",
    )

    assert result == Completed("push_held", ".github/workflows/ci.yml")


def test_a_gone_branch_is_branch_gone_with_the_line(tmp_path: Path) -> None:
    line = (
        "push-branch.sh: origin no longer has feat_x, which this checkout tracks;"
        " not pushing it back"
    )
    result, _ = _push(tmp_path, f"{line}\n")

    assert result == Completed("branch_gone", line)


def test_a_refused_push_raises(tmp_path: Path) -> None:
    line = "push-branch.sh: refusing to push: could not scan the commits to send for a credential"
    with pytest.raises(PushPointError) as raised:
        _push(tmp_path, f"{line}\n")

    assert str(raised.value) == f"push: refused: {line}"


# --- The table ----------------------------------------------------------------------------------


def test_the_table_holds_the_five_functions_and_their_step_mode_outcomes() -> None:
    assert dict(FIX_PLAN_FUNCTIONS) == {
        "commit_lessons": "committed",
        "commit_fix_plan_draft": "committed",
        "commit_fix_plan_round": "committed",
        "commit_fix_plan": "committed",
        "push_branch": "pushed",
    }


def test_an_unknown_function_is_a_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError) as raised:
        _run(tmp_path, "flip", "flip_ledger")

    assert str(raised.value) == "FixPlanFunctions provides no function 'flip_ledger'"
    assert _calls(tmp_path) == []
