"""The rule this file exists to enforce: `run_fix_planning_row` drives a round's fix planning once,
from the kill switch and STOP to its stop, publishing first and restoring nothing; a pause or a time
stop falls only before an agent is sent, with every commit before it made; and `consumed` is only
the answers a committed draft carries and those that answered a failed call.

Every node session is `fake_planning_agent.py`. The commit wrapper is a fake that logs its
arguments, ticks the ledger and commits the state directory for real, since the row reads `HEAD`;
the push and restore scripts are `drive_scripts.py`'s. Everything is planted under `tmp_path`; the
graph and the plugin are this checkout's, read only. Every expected value is a literal written from
the task plan, never taken from the code under test.

Deliberately not covered:
- Which entry each saved state takes: `tests/test_fix_plan_entry.py`.
- What each park says and what each halt saves: `tests/test_fix_plan_exits.py`.
- The prompts: `tests/test_fix_plan_dispatch.py`.
"""

import asyncio
import json
import os
from collections.abc import Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Dispatch, load_graph_file

from devscene_flow_host.host.fix_plan_run import FixPlanBoundary, run_fix_planning_row
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.store import walk_state_path
from devscene_flow_host.records.errors import RecordError
from drive_scripts import drive_record, plant_drive_scripts, return_block
from fake_planning_agent import plant, read_calls
from round_fixtures import commit, git, init_repo

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _CHECKOUT / "cli/templates/scripts/flows/user_review_fix_planning.graph.json"
_FLOW: Final = "user_review_fix_planning"
_WRITER: Final = "user-review-fix-plan-writer"
_ARCH: Final = "architecture-reviewer"
_PARITY: Final = "business-parity-reviewer"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_NOTE: Final = "state/plan_revisions/feat_x/fix_plan_1_revision_{n}.md"
_RECORD: Final = "state/plan_revisions/feat_x/fix_plan_1_answers.md"
_RETURNED: Final[dict[str, object]] = {
    "outcome": "returned",
    "fix_plan_file": _INDEX,
    "fix_plan_dir": "state/user_reviews/feat_x_fix_plan/",
    "valid_must_fix": 2,
    "valid_should_fix": 1,
    "valid_nice_to_have": 0,
    "invalid": 3,
}
_PLAN: Final[dict[str, object]] = {"return": _RETURNED, "writes": {_INDEX: "# Fix plan\n"}}
_QUESTIONS: Final[dict[str, object]] = {
    "return": {"outcome": "questions", "questions": ["Which screen?"]}
}
_FAIL: Final[dict[str, object]] = {"return": {"outcome": "FAIL", "must_fix_count": 1}}

_LESSONS_CALL: Final = "commit-on-branch.sh --artifact lessons"
_DRAFT_CALL: Final = (
    "commit-on-branch.sh --artifact fix-plan-round-partial --round 1 --iteration {k}"
)
_ROUND_CALL: Final = "commit-on-branch.sh --artifact fix-plan-round --round 1 --iteration {k}"
_PLAN_CALL: Final = "commit-on-branch.sh --artifact fix-plan --round 1 --flip R2"


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Row:
    def __init__(
        self,
        tmp_path: Path,
        *,
        committed: dict[str, str] | None = None,
        resolved: bool = False,
        parity: bool = False,
        review: bool = True,
        refuse: str | None = None,
    ) -> None:
        self.tmp_path = tmp_path
        self.root = tmp_path / "repo"
        self.records = tmp_path / "scripts"
        self.narrated: list[str] = []
        init_repo(self.root)
        config = {
            "defaultBranch": "main",
            "stateDir": "state",
            "scriptsDir": "bin",
            "phases": {"parity": parity},
        }
        mark = "x" if resolved else " "
        files = {
            "devscene.config.json": json.dumps(config),
            _LEDGER: (
                "# Flow progress\n\n"
                f"- [{mark}] R1. Fix plan converged\n"
                f"- [{mark}] R2. Fix plan committed\n"
            ),
            **({"state/user_reviews/feat_x_review.md": "# Review\n"} if review else {}),
            **(committed or {}),
        }
        commit(self.root, [self.write(rel, body) for rel, body in files.items()], "start")
        wrapper = self.write(
            "bin/commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            + (
                ""
                if refuse is None
                else f'if [ "$4" = {refuse} ]; then echo "error: refused"; exit 1; fi\n'
            )
            + return_block(_LEDGER, self.records)
            # A lessons commit never carries the draft, so it stages nothing here.
            + 'if [ "$4" != lessons ]; then git -C "$2" add -A -- state; fi\n'
            'git -C "$2" -c user.name=r -c user.email=r@r -c commit.gpgsign=false '
            "commit -q --allow-empty -m fake\n",
        )
        wrapper.chmod(0o755)
        plant_drive_scripts(self.root / "bin", self.records, branch="feat_x")

    def write(self, rel: str, body: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return path

    def pair(self, n: int, node: str) -> None:
        folder = "state/clarifications/feat_x"
        self.write(
            f"{folder}/question_{n}.md",
            f"# Q\n\nRaised by: {_FLOW} {node} (script-driven planning)\n\n"
            f"Fix plan: {_INDEX}\n\n## Q1 — Which?\n",
        )
        self.write(f"{folder}/answer_{n}.md", f"answer {n}\n")

    def run(
        self, deadline: str | None = None, **returns: Sequence[dict[str, object]]
    ) -> RowOutcome:
        """`returns` holds the scripted `writer`, `arch` and `parity` sessions."""
        names = {"writer": _WRITER, "arch": _ARCH, "parity": _PARITY}
        for folder in ("agent", "scratch", "logs"):
            (self.tmp_path / folder).mkdir(exist_ok=True)
        agent = self.tmp_path / "agent"
        script = {
            "calls_log": str(agent / "calls.jsonl"),
            "returns": {names[key]: list(entries) for key, entries in returns.items()},
        }
        environ = {"PATH": os.environ.get("PATH", "")}
        if deadline is not None:
            environ["HARNESS_JOB_DEADLINE_EPOCH"] = deadline
        return asyncio.run(
            run_fix_planning_row(
                RowRequest(
                    branch="feat_x",
                    worktree=self.root,
                    main_repo=self.root,
                    state_dir="state",
                    graph=load_graph_file(_GRAPH),
                    log_path=self.tmp_path / "logs" / "run.log",
                    formatter="true",
                    observations=Observations(),
                    narrate=self.narrated.append,
                    environ=environ,
                    plugin_dir=_CHECKOUT / "plugin",
                    plugin_dir_added=False,
                    command=plant(agent, script),
                    shared_args=(),
                    venv=None,
                    scratch=self.tmp_path / "scratch",
                )
            )
        )

    def agents(self) -> list[str]:
        return [str(call["agent"]) for call in self._calls()]

    def prompts(self, agent: str) -> list[str]:
        return [str(call["prompt"]) for call in self._calls() if call["agent"] == agent]

    def _calls(self) -> list[dict[str, object]]:
        return read_calls(self.tmp_path / "agent" / "calls.jsonl")

    def record(self) -> list[str]:
        """The script calls in order, every push shortened to `push`."""
        push = f"push-branch.sh --hold-workflows {self.root}"
        return ["push" if line == push else line for line in drive_record(self.records)]

    def head(self, rel: str) -> str:
        return git(self.root, "show", f"HEAD:{rel}")

    def state_file(self, name: str) -> bool:
        return (self.root / "state" / name).exists()


# --- The boundary --------------------------------------------------------------------------------


def _dispatch(node: str) -> Dispatch:
    return Dispatch(
        node=node,
        agent="a",
        prompt_variant=None,
        counters={},
        round_number=0,
        converging=None,
        closed_round=(),
        passed=(),
    )


def _graph_calls() -> list[tuple[str, str]]:
    nodes = json.loads(_GRAPH.read_text(encoding="utf-8"))["nodes"]
    return [(name, n["function"]) for name, n in nodes.items() if n["kind"] == "function"]


@pytest.mark.parametrize(("node", "function"), _graph_calls())
def test_no_set_of_calls_is_a_stopping_point(node: str, function: str) -> None:
    call = Call(node=node, function=function, args={}, counters={}, closed_round=(), passed=())
    assert FixPlanBoundary().seconds([call]) is None
    assert FixPlanBoundary().seconds([call, call]) is None


def test_a_set_of_dispatches_needs_its_agents_and_three_calls() -> None:
    boundary = FixPlanBoundary()
    assert boundary.seconds([_dispatch("fix_plan_writer")]) == 1140.0
    assert boundary.seconds([_dispatch("parity"), _dispatch("architecture")]) == 1140.0
    assert boundary.seconds([_dispatch(f"d{n}") for n in range(6)]) == 2100.0


# --- The opening ---------------------------------------------------------------------------------


@pytest.mark.parametrize(("file", "kind"), [("AUTONOMOUS_STOP", "kill_switch"), ("STOP", "stop")])
def test_a_stop_comes_before_everything(tmp_path: Path, file: str, kind: str) -> None:
    row = _Row(tmp_path, review=False)
    row.write(f"state/{file}", "")

    outcome = row.run()

    assert (outcome.kind, outcome.consumed) == (kind, ())
    assert row.record() == []
    assert not row.state_file(".dispatch_counter")


def test_no_review_file_is_a_record_error_before_any_publish(tmp_path: Path) -> None:
    row = _Row(tmp_path, review=False)
    with pytest.raises(RecordError) as raised:
        row.run()
    assert str(raised.value) == "no user-review file exists for branch 'feat_x'"
    assert row.record() == []


def test_the_highest_round_is_the_one_planned(tmp_path: Path) -> None:
    row = _Row(tmp_path, committed={"state/user_reviews/feat_x_review_2.md": "# Review 2\n"})
    second = "state/user_reviews/feat_x_fix_plan_2.md"

    assert row.run(writer=[{"return": _RETURNED, "writes": {second: "p\n"}}]).kind == "handed_off"
    assert row.record()[-2] == "commit-on-branch.sh --artifact fix-plan --round 2 --flip R2"


def test_a_lost_walk_is_narrated(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    walk = walk_state_path(row.root, "state", "feat_x", _FLOW)
    row.write(walk.relative_to(row.root).as_posix(), "{")

    assert row.run(writer=[_PLAN]).kind == "handed_off"
    lost = [line for line in row.narrated if line.startswith("walk: ")]
    assert len(lost) == 1
    assert lost[0].startswith("walk: the saved walk could not be read (")


# --- Whole drives --------------------------------------------------------------------------------


def test_a_first_round_pass_is_handed_off_and_restores_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    mine = row.write("notes/mine.md", "a person's\n")

    assert row.run(writer=[_PLAN]) == RowOutcome("handed_off")
    assert row.agents() == [_WRITER, _ARCH]
    assert row.record() == [
        "push",
        _LESSONS_CALL,
        _DRAFT_CALL.format(k=0),
        "push",
        _ROUND_CALL.format(k=0) + " --flip R1",
        "push",
        _PLAN_CALL,
        "push",
    ]
    assert mine.read_text(encoding="utf-8") == "a person's\n"
    assert row.narrated == [
        "publish: pushed",
        "CONVERGED: feat_x — the fix plan converged",
        "fix plan index: state/user_reviews/feat_x_fix_plan.md",
        "per-finding files: state/user_reviews/feat_x_fix_plan/",
        "valid_must_fix: 2",
        "valid_should_fix: 1",
        "valid_nice_to_have: 0",
        "invalid: 3",
        "passed without dispatch: business_parity_review skipped;",
        "📌 Dispatch additions: none",
    ]
    assert (row.root / "state/.dispatch_counter").read_text(encoding="utf-8") == "2\n"


def test_a_failed_round_is_revised_and_its_last_counts_are_reported(tmp_path: Path) -> None:
    row = _Row(tmp_path, parity=True)
    revision: dict[str, object] = {
        "return": {**_RETURNED, "valid_must_fix": 5},
        "writes": {_INDEX: "# Revised\n", _NOTE.format(n=1): "note\n"},
    }

    assert row.run(writer=[_PLAN, revision], arch=[_FAIL]).kind == "handed_off"
    agents = row.agents()
    assert agents[0] == agents[3] == _WRITER
    assert sorted(agents[1:3]) == sorted(agents[4:]) == [_ARCH, _PARITY]
    assert row.record() == [
        "push",
        _LESSONS_CALL,
        _DRAFT_CALL.format(k=0),
        "push",
        _ROUND_CALL.format(k=0),
        "push",
        _LESSONS_CALL,
        _DRAFT_CALL.format(k=1),
        "push",
        _ROUND_CALL.format(k=1) + " --flip R1",
        "push",
        _PLAN_CALL,
        "push",
    ]
    assert "valid_must_fix: 5" in row.narrated
    assert row.head(_INDEX) == "# Revised\n"


def test_a_pause_while_the_writer_is_out_stops_before_the_gates(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    writes = {_INDEX: "# Fix plan\n", "state/PAUSE": ""}

    assert row.run(writer=[{"return": _RETURNED, "writes": writes}]).kind == "pause"
    assert row.agents() == [_WRITER]
    assert row.record()[:4] == ["push", _LESSONS_CALL, _DRAFT_CALL.format(k=0), "push"]
    assert row.head(_INDEX) == "# Fix plan\n"
    assert row.narrated[-1] == "PAUSED: feat_x — fix planning"


def test_a_deadline_the_gates_do_not_fit_is_a_budget_stop(tmp_path: Path) -> None:
    row = _Row(tmp_path)

    assert row.run(deadline="1", writer=[_PLAN]).kind == "budget"
    assert row.agents() == [_WRITER]
    assert row.head(_INDEX) == "# Fix plan\n"
    progress = (row.root / "state/PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert progress.endswith(
        "- phase: fix planning (job time limit)\n"
        "- next step: dispatch architecture_review; "
        "1140s needed, 0s left before HARNESS_JOB_DEADLINE_EPOCH\n"
    )


def test_three_undelivered_writer_runs_stop_the_drive(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    overloaded: dict[str, object] = {
        "is_error": True,
        "return": {"outcome": "blocker", "blocker": "API Error: 529"},
    }

    assert row.run(writer=[overloaded] * 3).kind == "undelivered"
    assert row.agents() == [_WRITER] * 3
    assert row.record() == ["push"]
    assert row.narrated[-1] == "PAUSED: feat_x — fix planning (API overload)"


def test_a_paused_drive_goes_on_at_the_gates(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.run(deadline="1", writer=[_PLAN]).kind == "budget"

    # The first set of a drive goes out whatever the time left.
    assert row.run(deadline="1").kind == "handed_off"
    assert row.agents() == [_WRITER, _ARCH]


# --- The answers used ----------------------------------------------------------------------------


def test_an_answer_that_led_to_a_draft_is_consumed(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.pair(1, "fix_plan_writer")
    row.pair(2, "fix_plan_round")

    assert row.run(writer=[_PLAN]).consumed == (1, 2)
    assert "answer 1" in row.prompts(_WRITER)[0]
    assert row.head(_RECORD).endswith("- round 0: question_1.md, question_2.md\n")


def test_an_answer_whose_draft_a_stop_commits_is_consumed(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.pair(1, "fix_plan_writer")
    writes = {_INDEX: "# Fix plan\n", "state/STOP": ""}

    assert row.run(writer=[{"return": _RETURNED, "writes": writes}]) == RowOutcome("stop", (1,))


@pytest.mark.parametrize(
    "entry", [_QUESTIONS, {"return": {"outcome": "blocker", "blocker": "no access"}}]
)
def test_an_answer_whose_writer_wrote_no_draft_stays(
    tmp_path: Path, entry: dict[str, object]
) -> None:
    row = _Row(tmp_path)
    row.pair(1, "fix_plan_writer")

    assert row.run(writer=[entry]) == RowOutcome("park", ())
    assert row.prompts(_WRITER)[0].count("answer 1") == 1


def test_an_answer_whose_draft_was_not_committed_stays(tmp_path: Path) -> None:
    row = _Row(tmp_path, refuse="fix-plan-round-partial")
    row.pair(1, "fix_plan_writer")

    assert row.run(writer=[_PLAN]) == RowOutcome("park", ())


_APPLIED: Final = {_INDEX: "# Fix plan\n", _RECORD: "# Answers\n\n- round 0: question_1.md\n"}


def test_an_answer_already_in_the_record_is_consumed_and_not_sent_again(tmp_path: Path) -> None:
    row = _Row(tmp_path, committed=_APPLIED)
    row.pair(1, "fix_plan_writer")

    assert row.run() == RowOutcome("handed_off", (1,))
    assert row.agents() == [_ARCH]


def test_a_recorded_answer_is_consumed_though_no_walk_ran(tmp_path: Path) -> None:
    row = _Row(tmp_path, committed=_APPLIED, resolved=True)
    row.pair(1, "fix_plan_writer")

    assert row.run() == RowOutcome("handed_off", (1,))
    assert row.agents() == []


def test_a_calls_answer_is_consumed_only_when_a_walk_ran(tmp_path: Path) -> None:
    idle = _Row(tmp_path / "idle", resolved=True)
    idle.pair(3, "push_draft")
    assert idle.run() == RowOutcome("handed_off", ())

    walked = _Row(tmp_path / "walked")
    walked.pair(3, "push_draft")
    assert walked.run(writer=[_PLAN]) == RowOutcome("handed_off", (3,))


def test_a_standing_park_runs_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.run(writer=[_QUESTIONS]).kind == "park"
    ran = row.agents()

    assert row.run() == RowOutcome("park", ())
    assert row.agents() == ran
