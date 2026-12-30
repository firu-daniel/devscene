"""The rule this file exists to enforce: `act_on_fix_plan_exit` acts on each way a fix-planning
drive stops. Every park names the fix plan, is raised by the node its answer is for, asks in
`## Q<k>` sections and is written once; the limit and a held gate commit their round first; a halt
saves its pending step before it is recorded, and a refused save stops neither the halt nor the
park; a round's save that would hold a file `users_files` names is left out and narrated, and the
halt or the park goes on; the hand-off narrates the plan, the writer's counts and each skipped gate;
and every return field read is declared by its agent's schema under `plugin/schemas/`.

Every record is planted under `tmp_path` in a git repository of its own. The graph is the real one,
read only, bound to the user-review round, and every step and exit but a `Halt` and a `Refused` is
one the real `Walker` emitted. The commit wrapper and the push script are fakes that log their
arguments. Every expected value is a literal written from the task plan and the templates, never
taken from the code under test.

Deliberately not covered:
- Running a drive and filling its outcome: the fix-planning row's suite.
- What each function commits: `tests/test_fix_plan_functions.py`.
"""

import asyncio
import json
import os
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import (
    Call,
    CallRun,
    Completed,
    Dispatch,
    DispatchNode,
    DispatchSet,
    End,
    Failed,
    FlowGraph,
    FunctionHost,
    Halt,
    Interrupt,
    Launch,
    NodeResult,
    Refused,
    RoundResume,
    RunExit,
    Step,
    Stop,
    Walker,
    load_graph_file,
)

from devscene_flow_host.host.claude_executor import SessionUsage
from devscene_flow_host.host.fix_plan_exits import (
    RETURN_FIELD_READS,
    FixPlanKind,
    FixPlanOutcome,
    act_on_fix_plan_exit,
)
from devscene_flow_host.host.fix_plan_functions import FixPlanFunctions
from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.host.walking import open_walker
from round_fixtures import FAIL_BODY, PASS_BODY, commit, init_repo, plant_review

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _CHECKOUT / "cli/templates/scripts/flows/user_review_fix_planning.graph.json"
_SCHEMAS: Final = _CHECKOUT / "plugin" / "schemas"
_NOW: Final = datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC)
_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_PARITY: Final = "state/business_parity_user_review_reviews/feat_x/user_review_1"
_ARCH: Final = "state/architecture_user_review_reviews/feat_x/user_review_1"
_PARKED_LINE: Final = "PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_NOT_SAVED: Final = "A commit or push was refused while fix planning was stopping"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _RecordingObservations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self.added.append((category, problem, evidence, cost))


class _Run:
    def __init__(
        self, tmp_path: Path, *, number: int = 1, parity: bool = True, refuse: bool = False
    ) -> None:
        self.root = tmp_path / "worktree"
        self.bin = tmp_path / "bin"
        self.number = number
        self.graph: FlowGraph = bind_review_round(load_graph_file(_GRAPH), number)
        self.observations = _RecordingObservations()
        self.narrated: list[str] = []
        init_repo(self.root)
        config = {"defaultBranch": "main", "stateDir": "state", "phases": {"parity": parity}}
        self.commit({"devscene.config.json": json.dumps(config)})
        self.bin.mkdir()
        self.wrapper = self._script(
            "commit-on-branch.sh",
            'printf \'%s\\n\' "${*:3}" >>"$here/calls.log"\n'
            + ("echo 'error: refused'\nexit 1\n" if refuse else "")
            + "flipped=none\n"
            'case "$*" in *"--flip R1"*) flipped="- [x] R1. a" ;;'
            ' *"--flip R2"*) flipped="- [x] R2. b" ;; esac\n'
            "printf 'commit_sha: abc\\nfiles_committed: 1\\nledger_flipped: %s\\n' \"$flipped\"\n",
        )
        push_line = (
            "push-branch.sh: refusing to push: could not scan the commits to send"
            if refuse
            else "push-branch.sh: pushed feat_x to origin"
        )
        self.push = self._script(
            "push-branch.sh", f"echo push >>\"$here/calls.log\"\necho '{push_line}'\n"
        )
        self.sessions = NodeSessions(
            log_path=tmp_path / "planning.log",
            formatter="true",
            observations=Observations(),
            narrate=lambda _line: None,
            backoff_seconds=0,
            undelivered_limit=3,
        )

    def _script(self, name: str, body: str) -> Path:
        path = self.bin / name
        path.write_text(
            '#!/usr/bin/env bash\nhere="$(cd "$(dirname "$0")" && pwd -P)"\n' + body,
            encoding="utf-8",
        )
        return path

    def write(self, rel: str, body: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return path

    def commit(self, files: Mapping[str, str]) -> None:
        commit(self.root, [self.write(rel, body) for rel, body in files.items()], "files")

    def review(self, folder: str, n: int, body: str) -> None:
        plant_review(self.root / folder, n, body)

    def walker(self) -> Walker:
        return open_walker(self.root, "feat_x", self.graph)

    def walk(self, entry: str, *outcomes: str) -> Step:
        walker = self.walker()
        step = walker.start(entry)
        for outcome in outcomes:
            step = walker.next(outcome)
        return step

    def round(
        self, parity: str, architecture: str, *after: str, n: int = 0, resume: bool = False
    ) -> Step:
        """Round `n`'s set, each gate recorded, its file absolute as the executor records it."""
        walker = self.walker()
        counters = {"iteration": n}
        walker.start(
            "fix_plan_round",
            resume=RoundResume("fix_plan_round", n, counters=counters) if resume else None,
        )
        walker.next(parity, "business_parity_review", str(self.root / _PARITY / f"review_{n}.md"))
        step = walker.next(
            architecture, "architecture_review", str(self.root / _ARCH / f"review_{n}.md")
        )
        for outcome in after:
            step = walker.next(outcome)
        return step

    def session(
        self,
        node: str,
        result: NodeResult,
        document: dict[str, object] | None = None,
        *,
        attempt: int = 1,
    ) -> None:
        usage = SessionUsage(
            node=node,
            agent=f"{node}-agent",
            agent_prompt="",
            session_id=None,
            started_at=_NOW,
            duration_seconds=1.0,
            stalled=False,
            total_cost_usd=None,
            cache_creation_input_tokens=None,
            cache_read_input_tokens=None,
            model_usage={},
            permission_denials=0,
            withheld_tools=(),
            stream="",
            stderr_tail="",
            returncode=0,
            return_document=document,
            result=result,
        )
        self.sessions.record(usage)
        self.sessions.record(Launch(1, node, f"{node}-agent", attempt, 3, result))

    def act(
        self,
        exit_: RunExit | Step | None,
        *,
        kind: FixPlanKind = "run",
        pending: Step | None = None,
        time_stop: str | None = None,
        writer_counts: Mapping[str, object] | None = None,
        users_files: Callable[[str], tuple[str, ...]] | None = None,
        functions: FunctionHost | None = None,
    ) -> StopKind:
        assert exit_ is None or isinstance(exit_, (End, Halt, Interrupt, Refused, Stop)), exit_
        functions = functions or FixPlanFunctions(
            self.graph,
            repo_root=self.root,
            state_dir="state",
            branch="feat_x",
            review_round=self.number,
            commit_wrapper=self.wrapper,
            push_script=self.push,
            observations=self.observations,
        )
        outcome = FixPlanOutcome(
            kind,
            exit=exit_,
            sessions=self.sessions,
            pending=pending,
            time_stop=time_stop,
            writer_counts=writer_counts,
        )
        return asyncio.run(
            act_on_fix_plan_exit(
                outcome,
                graph=self.graph,
                functions=functions,
                repo_root=self.root,
                main_repo=self.root,
                state_dir="state",
                branch="feat_x",
                review_round=self.number,
                wrapper=self.wrapper,
                observations=self.observations,
                narrate=self.narrated.append,
                now=_NOW,
                users_files=users_files,
            )
        )

    def calls(self) -> list[str]:
        log = self.bin / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    def question(self, n: int = 1) -> str:
        path = self.root / "state/clarifications/feat_x" / f"question_{n}.md"
        return path.read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        folder = self.root / "state/clarifications/feat_x"
        return sorted(path.name for path in folder.iterdir()) if folder.is_dir() else []

    def state_file(self, name: str) -> str | None:
        path = self.root / "state" / name
        return path.read_text(encoding="utf-8") if path.exists() else None


# --- The return fields ---------------------------------------------------------------------------


def test_the_return_fields_read_are_the_writers_and_the_three_blockers() -> None:
    assert RETURN_FIELD_READS == (
        ("fix_plan_writer", "questions"),
        ("fix_plan_writer", "valid_must_fix"),
        ("fix_plan_writer", "valid_should_fix"),
        ("fix_plan_writer", "valid_nice_to_have"),
        ("fix_plan_writer", "invalid"),
        ("fix_plan_writer", "blocker"),
        ("business_parity_review", "blocker"),
        ("architecture_review", "blocker"),
    )


@pytest.mark.parametrize(("node", "field"), RETURN_FIELD_READS)
def test_every_field_read_is_declared_by_its_agents_schema(node: str, field: str) -> None:
    dispatched = load_graph_file(_GRAPH).nodes[node]
    assert isinstance(dispatched, DispatchNode)
    schema = json.loads((_SCHEMAS / f"{dispatched.agent}.return.json").read_text(encoding="utf-8"))
    assert any(field in variant["properties"] for variant in schema["oneOf"])


# --- The writer's questions ----------------------------------------------------------------------

_QUESTIONS_HEAD: Final = (
    "# Questions from user-review-fix-plan-writer\n"
    "\n"
    "Raised by: user_review_fix_planning fix_plan_writer (script-driven planning)\n"
    "\n"
    "Fix plan: state/user_reviews/feat_x_fix_plan.md\n"
    "\n"
    "`user-review-fix-plan-writer` needs the answers below to go on with the fix plan. "
    "Its next run reads them.\n"
    "\n"
)
_FAILED_ROUND_0: Final = (
    "Review round 0 failed, and the plan has not been revised since. "
    "These reviews failed it:\n"
    "\n"
    "- `architecture_review`: "
    "`state/architecture_user_review_reviews/feat_x/user_review_1/review_0.md`\n"
    "\n"
)


def _ask(run: _Run) -> StopKind:
    items = ["Which screen?\n\nTwo match:\n\n- A\n- B\n", "Drop the old key?"]
    run.session(
        "fix_plan_writer",
        Completed("questions"),
        {"outcome": "questions", "questions": items},
    )
    return run.act(run.walk("fix_plan_writer", "questions", "committed", "pushed"))


def test_the_writers_questions_are_asked_word_for_word_and_raised_by_the_writer(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path)

    assert _ask(run) == "park"
    assert run.question() == _QUESTIONS_HEAD + (
        "## Q1 — Which screen?\n\nTwo match:\n\n- A\n- B\n\n## Q2 — Drop the old key?\n"
    )
    assert run.calls() == []
    assert run.narrated == [_PARKED_LINE]
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A writer's questions parked script-driven planning",
            "user-review-fix-plan-writer at fix_plan_writer",
            "planning parked",
        )
    ]


def test_questions_that_were_not_captured_still_ask_one(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(run.walk("fix_plan_writer", "questions", "committed", "pushed")) == "park"
    assert run.question() == _QUESTIONS_HEAD + (
        "## Q1 — Questions from user-review-fix-plan-writer\n"
        "\n"
        "The writer `user-review-fix-plan-writer` returned questions, but its return text was not "
        "captured in this session.\n"
    )


def test_a_second_call_over_a_standing_park_writes_no_second_question(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    _ask(run)
    first = run.question()

    assert _ask(run) == "park"
    assert run.questions() == ["question_1.md"]
    assert run.question() == first
    assert run.narrated == [
        _PARKED_LINE,
        "PARKED: feat_x — the park at fix_plan_writer is still unanswered; no node ran",
    ]


def test_the_questions_name_the_reviews_that_failed_an_unrevised_plan(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.review(_PARITY, 0, PASS_BODY)
    run.review(_ARCH, 0, FAIL_BODY)
    run.write("state/plan_revisions/feat_x/fix_plan_1_revision_1.md", "an unfinished note\n")

    _ask(run)

    assert run.question().startswith(_QUESTIONS_HEAD + _FAILED_ROUND_0 + "## Q1 — Which screen?\n")


def test_a_gate_the_phase_switch_skips_is_not_waited_for(tmp_path: Path) -> None:
    run = _Run(tmp_path, parity=False)
    run.review(_ARCH, 0, FAIL_BODY)

    _ask(run)

    assert _FAILED_ROUND_0 in run.question()


@pytest.mark.parametrize("case", ["revised", "incomplete", "passed"])
def test_the_questions_name_no_review_otherwise(tmp_path: Path, case: str) -> None:
    run = _Run(tmp_path)
    run.review(_ARCH, 0, PASS_BODY if case == "passed" else FAIL_BODY)
    if case != "incomplete":
        run.review(_PARITY, 0, PASS_BODY)
    if case == "revised":
        run.commit({"state/plan_revisions/feat_x/fix_plan_1_revision_1.md": "note\n"})

    _ask(run)

    assert run.question().startswith(_QUESTIONS_HEAD + "## Q1 — Which screen?\n")


# --- The limit -----------------------------------------------------------------------------------

_PARITY_FAILED: Final = (
    "- `business_parity_review`: "
    "`state/business_parity_user_review_reviews/feat_x/user_review_1/review_4.md`\n"
)
_ARCH_FAILED: Final = (
    "- `architecture_review`: "
    "`state/architecture_user_review_reviews/feat_x/user_review_1/review_4.md`\n"
)
_REJECTED: Final = (
    "\n"
    "Open entries of the plan's `## Rejected findings` section:\n"
    "\n"
    "- **Finding 2** (rejected round 1) — out of scope\n"
    "- **Finding 5** (rejected round 3) — the user asked for it\n"
)
_PLAN_WITH_REJECTIONS: Final = (
    "# Fix plan\n"
    "\n"
    "## Rejected findings\n"
    "\n"
    "- **Finding 2** (rejected round 1) — out of scope\n"
    "- **Finding 3** (rejected round 1; rebutted round 2 — call stands) — settled\n"
    "- **Finding 5** (rejected round 3) — the user asked for it\n"
)


@pytest.mark.parametrize(
    ("parity", "failed"), [("PASS", _ARCH_FAILED), ("FAIL", _PARITY_FAILED + _ARCH_FAILED)]
)
@pytest.mark.parametrize(
    ("plan", "rejected"), [("# Fix plan\n", ""), (_PLAN_WITH_REJECTIONS, _REJECTED)]
)
def test_the_limit_commits_its_round_and_names_its_failed_reviews(
    tmp_path: Path, parity: str, failed: str, plan: str, rejected: str
) -> None:
    run = _Run(tmp_path)
    run.commit({_INDEX: plan})

    assert run.act(run.round(parity, "FAIL", n=4, resume=True)) == "park"
    assert run.calls() == ["--artifact fix-plan-round --round 1 --iteration 4 --push"]
    assert run.question() == (
        "# Fix planning stopped at fix_plan_round (cap)\n"
        "\n"
        "Raised by: user_review_fix_planning fix_plan_round (script-driven planning)\n"
        "\n"
        "Fix plan: state/user_reviews/feat_x_fix_plan.md\n"
        "\n"
        "5 review rounds of the fix plan `state/user_reviews/feat_x_fix_plan.md` failed, which is "
        "the limit. These reviews failed the last one, round 4:\n"
        "\n" + failed + rejected + "\n"
        "## Q1 — How should fix planning continue?\n"
        "\n"
        "The writer's next run reads your answer and revises the plan by it. "
        "The count of failed rounds then starts again.\n"
    )
    assert run.observations.added == [
        (
            "flow-efficiency",
            "A walker escalation parked script-driven planning",
            "binding <escalate> at fix_plan_round, reason cap",
            "planning parked",
        )
    ]


def test_a_refused_commit_of_the_last_round_still_asks(tmp_path: Path) -> None:
    run = _Run(tmp_path, refuse=True)
    run.commit({_INDEX: "# Fix plan\n"})

    assert run.act(run.round("PASS", "FAIL", n=4, resume=True)) == "park"
    assert run.questions() == ["question_1.md"]
    line = (
        "review round 4: not saved — "
        "commit-on-branch.sh --artifact fix-plan-round exited 1: refused"
    )
    assert run.narrated == [line, _PARKED_LINE]
    assert run.observations.added[0] == (
        "silent-failure",
        _NOT_SAVED,
        line,
        "the work stays unsaved until the next launch",
    )


# --- An agent that cannot do its work ------------------------------------------------------------

_NOT_DONE_HEAD: Final = (
    "# Fix planning stopped at {node} ({reason})\n"
    "\n"
    "Raised by: user_review_fix_planning {node} (script-driven planning)\n"
    "\n"
    "Fix plan: state/user_reviews/feat_x_fix_plan.md\n"
    "\n"
    "Fix planning stopped because an agent could not do its work.\n"
    "\n"
)
_NOT_DONE_TAIL: Final = (
    "## Q1 — How should fix planning continue?\n"
    "\n"
    "Remove the cause, then answer. The writer's next run reads your answer.\n"
    "\n"
    "Commit any edit you make to the fix plan or to `lessons.md` before you answer: "
    "an uncommitted one is dropped.\n"
)


def test_a_writer_that_is_blocked_is_quoted_and_nothing_is_saved(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.review(_PARITY, 0, PASS_BODY)
    run.review(_ARCH, 0, FAIL_BODY)
    run.session(
        "fix_plan_writer",
        Completed("blocker"),
        {"outcome": "blocker", "blocker": "state/lessons.md: permission denied"},
    )

    assert run.act(run.walk("fix_plan_writer", "blocker")) == "park"
    assert run.calls() == []
    assert run.question() == (
        _NOT_DONE_HEAD.format(node="fix_plan_writer", reason="blocker")
        + "### `fix_plan_writer` — blocker\n"
        "\n"
        "- agent: `user-review-fix-plan-writer`\n"
        "- blocker: state/lessons.md: permission denied\n"
        "\n" + _FAILED_ROUND_0 + _NOT_DONE_TAIL
    )


def test_a_writer_whose_every_attempt_failed_lists_them(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    for attempt in (1, 2, 3):
        run.session("fix_plan_writer", Failed("infra", f"stall {attempt}"), attempt=attempt)

    assert run.act(run.walk("fix_plan_writer", "error")) == "park"
    assert run.calls() == []
    assert run.question() == (
        _NOT_DONE_HEAD.format(node="fix_plan_writer", reason="error")
        + "### `fix_plan_writer` — error\n"
        "\n"
        "- agent: `user-review-fix-plan-writer`\n"
        "- reason: stall 3\n"
        "- attempts: all 3 ended for an infrastructure reason, each re-dispatched alone while "
        "attempts remained:\n"
        "  - attempt 1 of 3 (#1): stall 1\n"
        "  - attempt 2 of 3 (#2): stall 2\n"
        "  - attempt 3 of 3 (#3): stall 3\n"
        "\n" + _NOT_DONE_TAIL
    )


def test_two_held_gates_get_one_part_each_and_their_round_is_saved(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.session(
        "business_parity_review",
        Completed("blocker"),
        {"outcome": "blocker", "blocker": "the parity phase is off"},
    )
    run.session("architecture_review", Failed("agent", "no return"))

    assert run.act(run.round("blocker", "error")) == "park"
    assert run.calls() == ["--artifact fix-plan-round-partial --round 1 --iteration 0 --push"]
    assert run.question() == (
        _NOT_DONE_HEAD.format(node="business_parity_review", reason="blocker")
        + "### `business_parity_review` — blocker\n"
        "\n"
        "- agent: `business-parity-reviewer`\n"
        "- blocker: the parity phase is off\n"
        "\n"
        "### `architecture_review` — error\n"
        "\n"
        "- agent: `architecture-reviewer`\n"
        "- reason: no return\n"
        "\n" + _NOT_DONE_TAIL
    )


@pytest.mark.parametrize(
    ("sibling_wrote", "note", "expected"), [(True, True, 1), (False, True, 1), (False, False, 0)]
)
def test_a_held_gates_round_is_numbered_by_its_files(
    tmp_path: Path, sibling_wrote: bool, note: bool, expected: int
) -> None:
    run = _Run(tmp_path)
    run.review(_PARITY, 0, PASS_BODY)
    run.review(_ARCH, 0, FAIL_BODY)
    if sibling_wrote:
        run.review(_PARITY, 1, PASS_BODY)
    if note:
        run.commit({"state/plan_revisions/feat_x/fix_plan_1_revision_1.md": "note\n"})

    run.act(run.round("PASS", "error"))

    assert run.calls() == [
        f"--artifact fix-plan-round-partial --round 1 --iteration {expected} --push"
    ]


# --- A failed call, a gone branch and a refused step ---------------------------------------------


def test_a_failed_call_parks_at_its_node_and_names_the_plan(tmp_path: Path) -> None:
    run = _Run(tmp_path, number=2)
    failure = Failed("agent", "commit-on-branch.sh --artifact lessons exited 1: refused")
    run.sessions.record_call(CallRun("commit_lessons", "commit_lessons", 1, 3, failure))

    assert run.act(run.walk("fix_plan_writer", "returned", "error")) == "park"
    assert run.calls() == []
    assert run.question() == (
        "# A call failed at commit_lessons (commit_lessons)\n"
        "\n"
        "Raised by: user_review_fix_planning commit_lessons (script-driven planning)\n"
        "\n"
        "Fix plan: state/user_reviews/feat_x_fix_plan_2.md\n"
        "\n"
        "The function `commit_lessons` at `commit_lessons` failed:\n"
        "\n"
        "```text\n"
        "commit-on-branch.sh --artifact lessons exited 1: refused\n"
        "```\n"
        "\n"
        "## Q1 — Re-run `commit_lessons`?\n"
        "\n"
        "Answering re-runs `commit_lessons` once its cause is fixed; "
        "the function checks before it acts.\n"
    )


@pytest.mark.parametrize(
    ("node", "function", "outcomes", "result", "problem"),
    [
        (
            "commit_question_lessons",
            "commit_lessons",
            ("questions", "error"),
            Failed("agent", "refused"),
            "A failed function call parked script-driven planning",
        ),
        (
            "push_question_lessons",
            "push_branch",
            ("questions", "committed", "push_held"),
            Completed("push_held", ".github/workflows/ci.yml"),
            "A held push parked script-driven planning",
        ),
        (
            "commit_draft",
            "commit_fix_plan_draft",
            ("returned", "committed", "landed_wrong"),
            Completed("landed_wrong", "commit_sha: abc"),
            "A commit that landed wrong parked script-driven planning",
        ),
    ],
)
def test_a_failed_call_is_observed_by_what_failed(
    tmp_path: Path,
    node: str,
    function: str,
    outcomes: tuple[str, ...],
    result: NodeResult,
    problem: str,
) -> None:
    run = _Run(tmp_path)
    run.sessions.record_call(CallRun(node, function, 1, 3, result))

    assert run.act(run.walk("fix_plan_writer", *outcomes)) == "park"
    assert f"Raised by: user_review_fix_planning {node} (script-driven planning)\n" in (
        run.question()
    )
    assert run.observations.added == [
        ("flow-efficiency", problem, f"{function} at {node}", "planning parked")
    ]


def test_a_gone_branch_parks_at_its_push(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    line = "push-branch.sh: origin no longer has feat_x"
    gone = Completed("branch_gone", line)
    run.sessions.record_call(CallRun("push_draft", "push_branch", 1, 3, gone))

    exit_ = run.walk("fix_plan_writer", "returned", "committed", "committed", "branch_gone")
    assert run.act(exit_) == "park"
    assert run.question() == (
        "# Fix planning stopped at push_draft (branch_gone)\n"
        "\n"
        "Raised by: user_review_fix_planning push_draft (script-driven planning)\n"
        "\n"
        "Fix plan: state/user_reviews/feat_x_fix_plan.md\n"
        "\n"
        "The push at `push_draft` found the branch gone from the remote:\n"
        "\n"
        "```text\n"
        "push-branch.sh: origin no longer has feat_x\n"
        "```\n"
        "\n"
        "## Q1 — How should fix planning continue?\n"
        "\n"
        "Answer once the cause is gone. Fix planning then goes on from its last commits.\n"
    )


def test_a_refused_step_parks_at_the_round(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(Refused("the host cannot answer predicate 'phase_parity_off'")) == "park"
    assert run.question() == (
        "# Fix planning refused a step\n"
        "\n"
        "Raised by: user_review_fix_planning fix_plan_round (script-driven planning)\n"
        "\n"
        "Fix plan: state/user_reviews/feat_x_fix_plan.md\n"
        "\n"
        "The fix-planning walk refused a step:\n"
        "\n"
        "```text\n"
        "the host cannot answer predicate 'phase_parity_off'\n"
        "```\n"
        "\n"
        "## Q1 — How should fix planning continue?\n"
        "\n"
        "Answer once the cause is gone. Fix planning then goes on from its last commits.\n"
    )
    assert run.observations.added == [
        (
            "silent-failure",
            "The planning walk refused a step during script-driven planning",
            "the host cannot answer predicate 'phase_parity_off'",
            "the walk stopped; parked",
        )
    ]


# --- The halts -----------------------------------------------------------------------------------

_LESSONS: Final = "--artifact lessons"
_DRAFT: Final = "--artifact fix-plan-round-partial --round 1 --iteration 0"
_ROUND: Final = "--artifact fix-plan-round --round 1 --iteration 0"
_PLAN: Final = "--artifact fix-plan --round 1 --flip R2"
_GATES: Final = "business_parity_review architecture_review"
# The pending step's nodes, and the calls that save it.
_PENDING: Final[dict[str, tuple[str, list[str]]]] = {
    "writer": ("fix_plan_writer", []),
    "set": (_GATES, [_DRAFT + " --push"]),
    "commit_lessons": ("commit_lessons", [_LESSONS, _DRAFT, "push"]),
    "commit_draft": ("commit_draft", [_DRAFT, "push"]),
    "push_draft": ("push_draft", ["push"]),
    "commit_question_lessons": ("commit_question_lessons", [_LESSONS, "push"]),
    "push_question_lessons": ("push_question_lessons", ["push"]),
    "commit_round_pass": ("commit_round_pass", [_ROUND + " --flip R1", "push"]),
    "push_round_pass": ("push_round_pass", ["push"]),
    "commit_round_fail": ("commit_round_fail", [_ROUND, "push"]),
    "push_round_fail": ("push_round_fail", ["push"]),
    "commit_fix_plan": ("commit_fix_plan", [_PLAN, "push"]),
    "push_fix_plan": ("push_fix_plan", ["push"]),
}


def _pending_step(run: _Run, name: str) -> Step:
    step = {
        "writer": lambda: run.walk("fix_plan_writer"),
        "set": lambda: run.walk("fix_plan_round"),
        "commit_lessons": lambda: run.walk("fix_plan_writer", "returned"),
        "commit_draft": lambda: run.walk("fix_plan_writer", "returned", "committed"),
        "push_draft": lambda: run.walk("fix_plan_writer", "returned", "committed", "committed"),
        "commit_question_lessons": lambda: run.walk("fix_plan_writer", "questions"),
        "push_question_lessons": lambda: run.walk("fix_plan_writer", "questions", "committed"),
        "commit_round_pass": lambda: run.round("PASS", "PASS"),
        "push_round_pass": lambda: run.round("PASS", "PASS", "committed"),
        "commit_round_fail": lambda: run.round("PASS", "FAIL"),
        "push_round_fail": lambda: run.round("PASS", "FAIL", "committed"),
        "commit_fix_plan": lambda: run.walk("commit_fix_plan"),
        "push_fix_plan": lambda: run.walk("commit_fix_plan", "committed"),
    }[name]()
    assert isinstance(step, (Call, Dispatch, DispatchSet)), step
    return step


@pytest.mark.parametrize("name", list(_PENDING))
@pytest.mark.parametrize(
    ("halt", "time_stop", "kind", "phase", "next_step"),
    [
        (Halt("pause", "paused"), None, "pause", "fix planning", "dispatch {nodes}"),
        (
            Halt("pause", "paused"),
            "60s left",
            "budget",
            "fix planning (job time limit)",
            "dispatch {nodes}; 60s left",
        ),
        (
            Halt("undelivered", "3 strikes"),
            None,
            "undelivered",
            "fix planning (API overload)",
            "re-dispatch {nodes}; three consecutive dispatches undelivered: 3 strikes",
        ),
    ],
)
def test_a_pausing_halt_saves_its_pending_step_then_writes_the_pause(
    tmp_path: Path,
    name: str,
    halt: Halt,
    time_stop: str | None,
    kind: StopKind,
    phase: str,
    next_step: str,
) -> None:
    run = _Run(tmp_path)
    nodes, calls = _PENDING[name]

    assert run.act(halt, pending=_pending_step(run, name), time_stop=time_stop) == kind
    assert run.calls() == calls
    assert run.state_file("PAUSE_PROGRESS.md") == (
        "\n"
        "## 2026-11-27T10:00:00Z — feat_x paused (script-driven planning)\n"
        f"- phase: {phase}\n"
        f"- next step: {next_step.format(nodes=nodes)}\n"
    )
    assert run.state_file("PAUSE_ACK") == "2026-11-27T10:00:00Z\n"
    assert run.narrated == [f"PAUSED: feat_x — {phase}"]
    assert [added[0] for added in run.observations.added] == ["flow-efficiency"]


@pytest.mark.parametrize("name", list(_PENDING))
@pytest.mark.parametrize("killed", [False, True])
def test_a_stop_saves_its_pending_step_and_writes_no_pause(
    tmp_path: Path, name: str, killed: bool
) -> None:
    run = _Run(tmp_path)
    pending = _pending_step(run, name)
    if killed:
        run.write("state/AUTONOMOUS_STOP", "")

    assert run.act(Halt("stop", "stopped"), pending=pending) == (
        "kill_switch" if killed else "stop"
    )
    assert run.calls() == _PENDING[name][1]
    assert run.state_file("PAUSE_PROGRESS.md") is None
    assert run.state_file("PAUSE_ACK") is None
    if not killed:
        assert run.narrated == [
            "Halted by STOP file at state/STOP. Delete the file and re-run "
            "/devscene:branch-start-user-review-fix-autonomous to continue."
        ]


def test_a_refused_round_commit_still_pauses(tmp_path: Path) -> None:
    run = _Run(tmp_path, refuse=True)
    line = (
        "review round 0: not saved — "
        "commit-on-branch.sh --artifact fix-plan-round-partial exited 1: refused"
    )

    assert run.act(Halt("pause", "paused"), pending=_pending_step(run, "set")) == "pause"
    assert run.state_file("PAUSE_ACK") == "2026-11-27T10:00:00Z\n"
    assert run.narrated == [line, "PAUSED: feat_x — fix planning"]
    assert run.observations.added == [
        ("silent-failure", _NOT_SAVED, line, "the work stays unsaved until the next launch"),
        (
            "flow-efficiency",
            "A PAUSE request paused script-driven planning",
            "before dispatching business_parity_review architecture_review",
            "planning paused",
        ),
    ]


def test_refused_calls_are_each_reported_and_the_halt_goes_on(tmp_path: Path) -> None:
    run = _Run(tmp_path, refuse=True)

    assert run.act(Halt("stop", "x"), pending=_pending_step(run, "commit_lessons")) == "stop"
    assert run.calls() == [_LESSONS, _DRAFT, "push"]
    assert run.narrated[:3] == [
        "commit_lessons: not saved — commit-on-branch.sh --artifact lessons exited 1: refused",
        "commit_draft: not saved — "
        "commit-on-branch.sh --artifact fix-plan-round-partial exited 1: refused",
        "push_draft: not saved — push: refused: "
        "push-branch.sh: refusing to push: could not scan the commits to send",
    ]
    assert [added[0] for added in run.observations.added] == ["silent-failure"] * 3 + [
        "flow-efficiency"
    ]


# --- A file of the user's ------------------------------------------------------------------------

_USERS_REVIEW: Final = _ARCH + "/review_0.md"
_NOT_COMMITTED: Final = (
    "not committed: you have uncommitted changes in "
    "state/user_reviews/feat_x_fix_plan.md, "
    "state/architecture_user_review_reviews/feat_x/user_review_1/review_0.md"
)
# Each stop that saves a round: its stop kind, the kind asked about, the commit, the last line, and
# the raiser of its park, `None` for a pause.
_SAVING_STOPS: Final[dict[str, tuple[StopKind, str, str, str, str | None]]] = {
    "pause": (
        "pause",
        "fix-plan-round-partial",
        "--artifact fix-plan-round-partial --round 1 --iteration 0 --push",
        "PAUSED: feat_x — fix planning",
        None,
    ),
    "limit": (
        "park",
        "fix-plan-round",
        "--artifact fix-plan-round --round 1 --iteration 4 --push",
        _PARKED_LINE,
        "fix_plan_round",
    ),
    "blocker": (
        "park",
        "fix-plan-round-partial",
        "--artifact fix-plan-round-partial --round 1 --iteration 0 --push",
        _PARKED_LINE,
        "architecture_review",
    ),
}


class _UsersFiles:
    def __init__(self, *paths: str) -> None:
        self.paths = paths
        self.kinds: list[str] = []

    def __call__(self, kind: str) -> tuple[str, ...]:
        self.kinds.append(kind)
        return self.paths


class _RefusingFunctions:
    def __init__(self) -> None:
        self.ran: list[str] = []

    def provides(self, function: str) -> bool:
        return True

    async def run(self, call: Call) -> NodeResult:
        self.ran.append(call.function)
        return Failed("agent", "a file of yours")


def _run_in(folder: Path) -> _Run:
    folder.mkdir()
    return _Run(folder)


def _saving_stop(
    run: _Run, name: str, users_files: Callable[[str], tuple[str, ...]] | None
) -> StopKind:
    run.commit({_INDEX: "# Fix plan\n"})
    run.write(_INDEX, "# Fix plan\n\nan edit of the user's\n")
    run.write(_USERS_REVIEW, FAIL_BODY)
    if name == "pause":
        pending = _pending_step(run, "set")
        return run.act(Halt("pause", "paused"), pending=pending, users_files=users_files)
    if name == "limit":
        exit_ = run.round("PASS", "FAIL", n=4, resume=True)
    else:
        exit_ = run.round("PASS", "blocker")
    return run.act(exit_, users_files=users_files)


@pytest.mark.parametrize("name", list(_SAVING_STOPS))
def test_a_round_holding_a_users_file_is_not_saved_and_the_stop_goes_on(
    tmp_path: Path, name: str
) -> None:
    kind, asked, saved, last_line, raiser = _SAVING_STOPS[name]
    held, free, unasked = (_run_in(tmp_path / part) for part in ("held", "free", "unasked"))
    users, none = _UsersFiles(_INDEX, _USERS_REVIEW), _UsersFiles()

    assert _saving_stop(held, name, users) == kind
    assert _saving_stop(free, name, none) == kind
    assert _saving_stop(unasked, name, None) == kind

    assert (users.kinds, none.kinds) == ([asked], [asked])
    assert (held.calls(), free.calls(), unasked.calls()) == ([], [saved], [saved])
    assert held.narrated == [_NOT_COMMITTED, last_line]
    assert free.narrated == unasked.narrated == [last_line]
    edited = (held.root / _INDEX).read_text(encoding="utf-8")
    assert edited == "# Fix plan\n\nan edit of the user's\n"
    for run in (held, free, unasked):
        assert [added[0] for added in run.observations.added] == ["flow-efficiency"]
        if raiser is None:
            assert run.questions() == []
            assert run.state_file("PAUSE_ACK") == "2026-11-27T10:00:00Z\n"
        else:
            assert f"Raised by: user_review_fix_planning {raiser} (" in run.question()
            assert run.question() == free.question()


def test_what_the_users_files_check_raises_propagates(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    def fails(_kind: str) -> tuple[str, ...]:
        raise OSError("the record cannot be read")

    pending = _pending_step(run, "set")
    with pytest.raises(OSError, match="the record cannot be read"):
        run.act(Halt("pause", "paused"), pending=pending, users_files=fails)
    assert run.calls() == []


def test_a_pending_call_goes_through_the_functions_given(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    functions = _RefusingFunctions()
    users = _UsersFiles(_INDEX)
    pending = _pending_step(run, "commit_round_fail")

    kind = run.act(Halt("pause", "paused"), pending=pending, users_files=users, functions=functions)

    assert kind == "pause"
    assert functions.ran == ["commit_fix_plan_round", "push_branch"]
    assert (users.kinds, run.calls()) == ([], [])
    assert run.narrated == [
        "commit_round_fail: not saved — a file of yours",
        "push_round_fail: not saved — a file of yours",
        "PAUSED: feat_x — fix planning",
    ]


# --- What ran nothing, and the hand-off ----------------------------------------------------------


def test_a_stop_found_before_the_walk_saves_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(None, kind="stop_file") == "stop"
    assert run.act(None, kind="kill_switch") == "kill_switch"
    assert run.calls() == []


def test_a_standing_park_is_named_and_writes_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    _ask(run)
    run.narrated.clear()

    assert run.act(None, kind="parked") == "park"
    assert run.narrated == [
        "PARKED: feat_x — the park at fix_plan_writer is still unanswered; no node ran"
    ]
    assert run.questions() == ["question_1.md"]


def test_done_is_handed_off_in_silence(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(None, kind="done") == "handed_off"
    assert (run.narrated, run.calls(), run.observations.added) == ([], [], [])


def test_the_hand_off_narrates_the_plan_its_counts_and_the_skipped_gate(tmp_path: Path) -> None:
    run = _Run(tmp_path, number=2, parity=False)
    exit_ = _converged(run)
    counts = {
        "outcome": "returned",
        "valid_must_fix": 2,
        "valid_should_fix": 1,
        "valid_nice_to_have": 0,
        "invalid": 3,
    }

    assert run.act(exit_, writer_counts=counts) == "handed_off"
    assert run.narrated == [
        "CONVERGED: feat_x — the fix plan converged",
        "fix plan index: state/user_reviews/feat_x_fix_plan_2.md",
        "per-finding files: state/user_reviews/feat_x_fix_plan_2/",
        "valid_must_fix: 2",
        "valid_should_fix: 1",
        "valid_nice_to_have: 0",
        "invalid: 3",
        "passed without dispatch: business_parity_review skipped;",
        "📌 Dispatch additions: none",
    ]
    assert run.calls() == []


def _converged(run: _Run) -> Step:
    walker = run.walker()
    walker.start("fix_plan_round")
    walker.next("PASS", "architecture_review", "state/arch/review_0.md")
    for outcome in ("committed", "pushed", "committed"):
        walker.next(outcome)
    return walker.next("pushed")


def test_the_hand_off_says_which_counts_this_drive_did_not_see(tmp_path: Path) -> None:
    run = _Run(tmp_path)

    assert run.act(run.walk("commit_fix_plan", "committed", "pushed")) == "handed_off"
    assert run.narrated == [
        "CONVERGED: feat_x — the fix plan converged",
        "fix plan index: state/user_reviews/feat_x_fix_plan.md",
        "per-finding files: state/user_reviews/feat_x_fix_plan/",
        "valid_must_fix: not reported in this session",
        "valid_should_fix: not reported in this session",
        "valid_nice_to_have: not reported in this session",
        "invalid: not reported in this session",
        "📌 Dispatch additions: none",
    ]


def test_an_exit_the_row_never_takes_is_a_value_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="the fix-planning row does not act on Halt"):
        _Run(tmp_path).act(Halt("cap", "a dispatch cap"))
