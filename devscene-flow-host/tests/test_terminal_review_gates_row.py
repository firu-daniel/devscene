"""The rule this file exists to enforce: with a `TerminalDrive`, `run_review_gates_row` stops when
it needs an agent or while a gate round runs, and a later call with a new drive goes on from there:
- a pass ends in one call, and a round that outlasts its calls is started once and asks no launcher;
- the plan's writer and reviewer and each layer's implementer and reviewer go out one per call, and
  the plan and the fix are each committed once, without the user's files;
- a failed review counts across calls and sessions: the next call hands the implementer that
  review's file, the fifth asks the limit question, and its answer reaches that fix alone and is
  used by that fix's commit;
- each function's failure is asked about and, once answered, gone on from, at `limit` and `advance`
  by making the fix again whole;
- an answer of the task run's gates or of another round is in no prompt and is not used;
- the round is the number the row is given, also beside a newer review file, and a missing number is
  refused;
- what an interrupted agent left is put back before the walk starts again, also when a call was
  killed right after it started the walk, and a file of both is asked about at `resolve` with no
  walk moved and no answer used;
- a call that resumes the row over any other saved step than an agent or a call is refused.

The graph, the plugin's prompts and the commit wrapper are the real ones, read only. One checkout,
the main one, is planted under `tmp_path`, its push script the suite's fake and its
`run-test-suite.sh` `fake_launcher`'s. It holds no launcher, so a call that asked one would fail.
The test plays the session, its agents and the user. Every expected value is a literal written from
the task plan's rules, the graph, the plugin's prompt blocks and the loop's templates.

Deliberately not covered:
- The drive without a terminal: `test_review_gates_run.py`.
- The guards one by one: `test_terminal_gates.py`. The questions' texts:
  `test_review_gates_exits.py`.
- The halts, the row states that do not decode and the plan's own parks, which run through the code
  `test_terminal_gates_row.py` covers.
"""

import asyncio
import hashlib
import json
import os
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Failed, NodeResult, load_graph_file

import fake_launcher
from devscene_flow_host.host.entry_loop import EntryLoopFunctions
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_gates_run import run_review_gates_row
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    PendingAgent,
    TerminalDrive,
    WaitNeeded,
)
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from devscene_flow_host.host.walking import open_walker
from drive_scripts import drive_record, plant_drive_scripts, pushed, set_push_stdout
from fake_launcher import LauncherStep, pending, refuse
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _ROOT / "cli" / "templates" / "scripts"
_GRAPH: Final = _SCRIPTS / "flows" / "user_review_run_gates.graph.json"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_LANE: Final = "state/test_run_logs/feat_x/"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_IGNORED: Final = (
    "scripts/\nstate/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\n"
    "state/scratch/\nstate/test_run_logs/\nstate/STOP\nstate/PAUSE*\nstate/AUTONOMOUS_STOP\n"
)
_NOT_FIXABLE: Final = (
    "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n## Not fixable on this branch\n\n- a\n"
)
_HELD: Final = (
    "push-branch.sh: holding the push: a workflow file changed\n"
    "push-branch.sh: held workflow path: .github/workflows/ci.yml\n"
)


def _index(number: int) -> str:
    return f"state/test_fix_plans/feat_x_review_{number}_round_1.md"


def _finding(number: int, k: int = 1) -> str:
    return f"state/test_fix_plans/feat_x_review_{number}_round_1/finding_{k}.md"


def _plan_reviews(number: int) -> str:
    return f"state/test_fix_plan_reviews/feat_x_review_{number}_round_1/"


def _fix_reviews(number: int, item: int = 1) -> str:
    return f"state/test_fix_point_reviews/feat_x_review_{number}_round_1/item_{item}/"


def _index_text(*marks: str, layers: str = "cli") -> str:
    entries = "".join(
        f"{k}. [{mark}] **Finding {k}** — a _(layer: {layers})_\n"
        for k, mark in enumerate(marks, 1)
    )
    headings = "".join(f"### {k}. a\n" for k in range(1, len(marks) + 1))
    return (
        f"# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n{entries}\n## Must Fix\n\n{headings}"
    )


def _write_prompt(number: int) -> str:
    return (
        f"Write the test fix plan. Branch: feat_x. Test log: {_LANE}review_{number}_round_1.log. "
        f"Earlier logs: none. Output: {_index(number)}."
    )


def _layer_lines(layer: str) -> str:
    path, conventions = {"cli": ("cli", "c.md"), "general": (".", "g.md")}[layer]
    return f"layer: {layer}\nlayers[].path: {path}\nlayers[].conventions: {conventions}"


def _implement_prompt(layer: str) -> str:
    return f"Implement 1. a from {_finding(1)}.\n{_layer_lines(layer)}"


def _review_prompt(layer: str, iteration: int) -> str:
    return (
        f"Review the in-progress review item.\ntask_file: {_finding(1)}\ntask_heading: 1. a\n"
        f"findings_folder: {_fix_reviews(1)}\niteration: {iteration}\n{_layer_lines(layer)}"
    )


def _raiser(node: str) -> str:
    return f"Raised by: user_review_run_gates {node} (script-driven planning)\n"


async def _empty_process_table(_request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


class _Run:
    """A main checkout on `feat_x` whose user-review round `number` has its gates open. Each call
    builds a new drive, as a process would, and forgets the hand-out once the walk ended, as the
    command does."""

    def __init__(self, home: Path, number: int = 1) -> None:
        self._home = home
        self.number = number
        self.root = home / "repo"
        self.records = home / "records"
        self.said: list[str] = []
        (home / "scratch").mkdir()
        scripts = self.root / "scripts"
        plant_drive_scripts(scripts, self.records, branch="feat_x")
        shutil.copytree(_SCRIPTS / "lib", scripts / "lib")
        shutil.copy(_SCRIPTS / "commit-on-branch.sh", scripts)
        git(self.root, "init", "-q", "-b", "feat_x")
        git(self.root, "config", "user.name", "r")
        git(self.root, "config", "user.email", "r@r")
        config = {
            "defaultBranch": "main",
            "stateDir": "state",
            "scriptsDir": "scripts",
            "layers": [
                {"name": "cli", "path": "cli", "conventions": "c.md"},
                {"name": "general", "path": ".", "conventions": "g.md"},
            ],
        }
        reviews = [
            "state/user_reviews/feat_x_review" + ("" if n == 1 else f"_{n}") + ".md"
            for n in range(1, number + 1)
        ]
        sha = hashlib.sha256(b"# Review\n").hexdigest()
        screened = "".join(f"  - screened: {rel} sha256={sha}\n" for rel in reviews)
        self.plants(
            {
                ".gitignore": _IGNORED,
                "devscene.config.json": json.dumps(config),
                **dict.fromkeys(reviews, "# Review\n"),
                _LEDGER: (
                    f"# Flow progress\n\n## Planning\n{screened}"
                    "- [x] R4. Interactive tests\n- [ ] RG. Run gates passed\n"
                ),
                "a.txt": "a\n",
                "b.txt": "b\n",
            }
        )
        self.suite()
        self.drive = self._new_drive()

    # --- the checkout -----------------------------------------------------------------------------

    def suite(self, *steps: LauncherStep) -> None:
        # The fake counts the steps it played beside its record.
        shutil.rmtree(self.root / "scripts" / ".fake_suite", ignore_errors=True)
        self._starts = fake_launcher.plant_suite(self.root, "state", "feat_x", steps)

    def fails_once(self) -> None:
        """Gate round 1 fails, and a later one passes."""
        self.suite(pending(f"fail {_LANE}review_{self.number}_round_1.log"), pending("pass"))

    def starts(self) -> list[str]:
        """The label of every start of the gate script since `suite` planted it."""
        return self._starts.read_text(encoding="utf-8").splitlines()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def plants(self, texts: dict[str, str]) -> None:
        for rel, text in texts.items():
            self.write(rel, text)
        commit(self.root, [self.root / rel for rel in texts], "chore: Plant")

    def plants_plan(self, *marks: str) -> None:
        findings = {_finding(self.number, k): f"### {k}. a\n" for k in range(1, len(marks) + 1)}
        self.plants({_index(self.number): _index_text(*marks), **findings})

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def files_of(self, revision: str) -> list[str]:
        return git(self.root, "show", "--format=", "--name-only", revision).splitlines()

    def commits(self) -> int:
        return int(git(self.root, "rev-list", "--count", "HEAD"))

    def status(self) -> list[str]:
        return git(self.root, "status", "--porcelain", "--untracked-files=all").splitlines()

    def saved_walk(self) -> bytes:
        [walk] = (self.root / "state/.flow_walker_state").glob("user_review_run_gates/*.json")
        return walk.read_bytes()

    # --- the session, its agents and the user -----------------------------------------------------

    def _new_drive(self) -> TerminalDrive:
        return TerminalDrive(self.root, "state", "feat_x", narrate=self.said.append)

    def drives(self, round_number: int | None) -> RowOutcome:
        self.drive = self._new_drive()
        self.said.clear()
        request = RowRequest(
            branch="feat_x",
            worktree=self.root,
            main_repo=self.root,
            state_dir="state",
            graph=load_graph_file(_GRAPH),
            log_path=self._home / "gates.log",
            formatter="true",
            observations=Observations(),
            narrate=self.drive.narrate,
            environ={"PATH": os.environ.get("PATH", ""), "PD_GATE_POLL_SECS": "0"},
            plugin_dir=_ROOT / "plugin",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            venv=None,
            scratch=self._home / "scratch",
            terminal=self.drive,
        )
        return asyncio.run(
            run_review_gates_row(
                request,
                worked_in_this_drive=False,
                round_number=round_number,
                call_ends=lambda: True,
                read_process_table=_empty_process_table,
            )
        )

    def call(self) -> RowOutcome | PendingAgent | str:
        """An outcome, the agent that goes out, or what the call waits for."""
        try:
            outcome = self.drives(self.number)
        except AgentsNeeded:
            [agent] = self.drive.pending()
            return agent
        except WaitNeeded as waiting:
            return str(waiting)
        self.forget()
        assert self.drive.consumed() == outcome.consumed
        return outcome

    def forget(self) -> None:
        """What the command does when the walk ended, and when it is typed again after a cut."""
        TerminalRecordStore(self.root, "state", "feat_x").clear()

    def hands_out(self, node: str) -> PendingAgent:
        agent = self.call()
        assert isinstance(agent, PendingAgent), (agent, self.said, self.questions())
        assert agent.node == node
        return agent

    def ends(self, kind: str) -> tuple[int, ...]:
        """The pairs the call used."""
        outcome = self.call()
        assert isinstance(outcome, RowOutcome), outcome
        assert outcome.kind == kind, (self.said, self.questions())
        return outcome.consumed

    def returns(self, node: str, **fields: object) -> None:
        self.write(f"state/scratch/flow-walker-feat_x/{node}.md", return_block(fields))

    def plans(self, text: str, *, fixable: int = 1) -> None:
        """The writer writes the index and its finding, and returns."""
        self.write(_index(self.number), text)
        if fixable:
            self.write(_finding(self.number), "### 1. a\n")
        self.returns(
            "write",
            outcome="returned",
            fix_plan_file=_index(self.number),
            fix_plan_dir=_index(self.number).removesuffix(".md") + "/",
            fixable=fixable,
            not_fixable=0 if fixable else 1,
        )

    def passes_plan(self) -> None:
        rel = f"{_plan_reviews(self.number)}review_0.md"
        self.write(rel, "# Review\n")
        self.returns("arch", outcome="PASS", findings_file=rel)

    def implements(self, rel: str = "cli/fix.txt", text: str = "fixed\n") -> None:
        self.write(rel, text)
        self.returns("implement", outcome="implemented")

    def reviews(self, n: int, *, passes: bool, layer: str = "cli", item: int = 1) -> str:
        """The layer reviewer writes review `n` of the fix, and returns."""
        rel = f"{_fix_reviews(self.number, item)}review_{n}.md"
        verdict = "PASS\n" if passes else "FAIL\n\n## Must Fix\n\n1. x\n"
        self.write(rel, f"# {layer} review — iteration {n}\n\nverdict: {verdict}")
        if passes:
            self.returns("review", outcome="PASS", findings_file=rel)
        else:
            self.returns("review", outcome="FAIL", findings_file=rel, must_fix_count=1)
        return rel

    def questions(self) -> list[str]:
        folder = self.root / _CLARIFICATIONS
        return [path.read_text(encoding="utf-8") for path in sorted(folder.glob("question_*.md"))]

    def asks(self, number: int, raiser: str, body: str) -> None:
        """A question an earlier run asked."""
        self.write(
            f"{_CLARIFICATIONS}/question_{number}.md",
            f"# Asked\n\nRaised by: {raiser} (script-driven planning)\n\n{body}\n",
        )

    def answers(self, number: int = 1, text: str = "Done.\n") -> None:
        self.write(f"{_CLARIFICATIONS}/answer_{number}.md", text)


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


# --- the round ------------------------------------------------------------------------------------


def test_a_pass_ends_in_one_call(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.suite(pending("pass"))
    assert run.ends("handed_off") == ()
    assert run.starts() == ["review_1_round_1"]
    assert "- [x] RG. Run gates passed\n" in git(run.root, "show", f"HEAD:{_LEDGER}")
    assert run.files_of("HEAD") == [_LEDGER]
    assert run.status() == [" M a.txt"]


def test_a_round_over_three_calls_is_started_once(run: _Run) -> None:
    run.suite(pending())
    assert run.call() == "review_1_round_1 is still running"
    record = TerminalRecordStore(run.root, "state", "feat_x").read()
    assert record is not None
    assert record.row_state["wait"] == {"label": "review_1_round_1", "relaunched": False}
    assert run.call() == "review_1_round_1 is still running"

    run.write(f"{_LANE}review_1_round_1.verdict", "pass\n")
    (run.root / f"{_LANE}review_1_round_1.running").unlink()
    assert run.ends("handed_off") == ()
    assert run.starts() == ["review_1_round_1"]


def test_a_fail_is_planned_fixed_reviewed_and_gated_again_one_agent_a_call(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.write("mine.txt", "mine\n")
    run.fails_once()
    before = run.commits()

    assert run.call() == PendingAgent(
        "write",
        "test-fix-plan-writer",
        _write_prompt(1),
        0,
        "[G · test-fix-plan · iter 0] → test-fix-plan-writer",
    )
    run.plans(_index_text(" ", layers="cli, general"))
    run.hands_out("arch")
    assert run.commits() == before

    run.passes_plan()
    assert run.call() == PendingAgent(
        "implement",
        "layer-implementer",
        _implement_prompt("cli"),
        0,
        "[G · Item 1 · cli · iter 0] → layer-implementer",
    )
    assert run.files_of("HEAD") == [
        f"{_plan_reviews(1)}review_0.md",
        _index(1),
        _finding(1),
    ]
    run.implements("cli/fix.txt")
    assert run.call() == PendingAgent(
        "review",
        "layer-reviewer",
        _review_prompt("cli", 0),
        0,
        "[G · Item 1 · cli · iter 0] → layer-reviewer",
    )
    run.reviews(0, passes=True)
    assert run.hands_out("implement").prompt == _implement_prompt("general")
    run.implements("b.txt")
    assert run.hands_out("review").prompt == _review_prompt("general", 1)
    assert run.commits() == before + 1

    run.reviews(1, passes=True, layer="general")
    assert run.ends("handed_off") == ()
    assert run.commits() == before + 3
    assert run.files_of("HEAD~1") == [
        "b.txt",
        "cli/fix.txt",
        _index(1),
        f"{_fix_reviews(1)}review_0.md",
        f"{_fix_reviews(1)}review_1.md",
    ]
    assert run.read(_index(1)) == _index_text("x", layers="cli, general")
    assert run.starts() == ["review_1_round_1", "review_1_round_2"]
    assert run.status() == [" M a.txt", "?? mine.txt"]
    assert run.read("a.txt") == "mine\n"
    assert not any(line.startswith("restore-run-copy.sh") for line in drive_record(run.records))


def test_no_agent_goes_out_over_an_edited_review_file(run: _Run) -> None:
    run.fails_once()
    run.write("state/user_reviews/feat_x_review.md", "# Another review\n")
    with pytest.raises(PromptEdited):
        run.call()
    assert run.drive.pending() == ()


# --- the reviews of a fix -------------------------------------------------------------------------


def test_five_failed_reviews_ask_and_the_answer_reaches_that_fix_alone(run: _Run) -> None:
    run.plants_plan(" ", " ")
    assert run.hands_out("implement").prompt == _implement_prompt("cli")
    for n in range(3):
        run.implements(text=f"try {n}\n")
        run.hands_out("review")
        failed = run.reviews(n, passes=False)
        assert run.hands_out("implement").prompt == (
            f"Fix 1. a per {failed} from {_finding(1)}.\n{_layer_lines('cli')}"
        )
    # The session ends with the implementer out. The three reviews still count.
    run.forget()
    earlier = (
        "An earlier review of this layer failed, and all of this layer's edits have since been "
        f"undone: {_fix_reviews(1)}review_2.md. Implement the whole fix, and resolve that review's "
        "Must Fix items."
    )
    assert run.hands_out("implement").prompt == (
        f"Implement 1. a from {_finding(1)}.\n{earlier}\n{_layer_lines('cli')}"
    )
    assert not (run.root / "cli/fix.txt").exists()
    run.implements()
    run.hands_out("review")
    run.reviews(3, passes=False)
    run.hands_out("implement")
    run.implements()
    run.hands_out("review")
    run.reviews(4, passes=False)
    assert run.ends("park") == ()
    [question] = run.questions()
    assert _raiser("limit") in question
    assert "on Finding 1 of gate round 1 of user-review round 1." in question
    assert f"\nReview limit: cli — {_fix_reviews(1)}review_4.md\n" in question

    run.answers(text="Try the other way.\n")
    prompt = run.hands_out("implement").prompt
    assert f"undone: {_fix_reviews(1)}review_4.md." in prompt
    assert "\nTry the other way.\n" in prompt
    assert not (run.root / "cli/fix.txt").exists()
    assert run.drive.consumed() == ()
    run.implements()
    assert run.hands_out("review").prompt == _review_prompt("cli", 5)
    assert run.drive.consumed() == ()
    run.reviews(5, passes=True)
    second = run.hands_out("implement").prompt
    assert second == f"Implement 2. a from {_finding(1, 2)}.\n{_layer_lines('cli')}"
    assert run.drive.consumed() == (1,)
    assert run.files_of("HEAD") == [
        "cli/fix.txt",
        _index(1),
        *(f"{_fix_reviews(1)}review_{n}.md" for n in range(6)),
    ]


# --- a function that fails ------------------------------------------------------------------------


def _breaks(run: _Run) -> None:
    script = run.root / "scripts/commit-on-branch.sh"
    script.write_text("#!/usr/bin/env bash\necho 'error: refused'\nexit 1\n", encoding="utf-8")


def _loop_fails(monkeypatch: pytest.MonkeyPatch, function: str) -> None:
    """The next call of `function`, for which no file makes a failure the executor lets through."""
    real = EntryLoopFunctions.run

    async def run(self: EntryLoopFunctions, call: Call) -> NodeResult:
        if call.function == function:
            monkeypatch.setattr(EntryLoopFunctions, "run", real)
            return Failed("agent", "planted")
        return await real(self, call)

    monkeypatch.setattr(EntryLoopFunctions, "run", run)


def _plan_reviewed(run: _Run) -> None:
    run.fails_once()
    run.hands_out("write")
    run.plans(_index_text(" "))
    run.hands_out("arch")
    run.passes_plan()


def _fix_reviewed(run: _Run) -> None:
    run.suite(pending("pass"))
    run.plants_plan(" ")
    run.hands_out("implement")
    run.implements()
    run.hands_out("review")
    run.reviews(0, passes=True)


def _at_resolve(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    run.suite(pending("pass"))
    run.write(_finding(1, 9), "mine\n")


def _at_gates(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    run.suite(refuse("no config"))


def _at_commit_plan(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    _plan_reviewed(run)
    _breaks(run)


def _at_plan_push(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    _plan_reviewed(run)
    set_push_stdout(run.records, _HELD)


def _at_unfixable_push(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    run.fails_once()
    run.hands_out("write")
    run.plans(_NOT_FIXABLE, fixable=0)
    set_push_stdout(run.records, _HELD)


def _at_pick(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    run.plants_plan(" ")
    run.write(_index(1), _index_text(" ") + "\nmine\n")


def _at_limit(run: _Run, patch: pytest.MonkeyPatch) -> None:
    run.plants_plan(" ")
    _loop_fails(patch, "check_review_limit")


def _at_advance(run: _Run, patch: pytest.MonkeyPatch) -> None:
    _fix_reviewed(run)
    _loop_fails(patch, "advance_layer")


def _at_commit(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    _fix_reviewed(run)
    _breaks(run)


def _at_fix_push(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    _fix_reviewed(run)
    set_push_stdout(run.records, _HELD)


def _at_flip(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    run.suite(pending("pass"))
    _breaks(run)


def _at_push(run: _Run, _patch: pytest.MonkeyPatch) -> None:
    run.suite(pending("pass"))
    set_push_stdout(run.records, _HELD)


def _heals(run: _Run) -> None:
    """Every cause above is gone."""
    (run.root / _finding(1, 9)).unlink(missing_ok=True)
    shutil.copy(_SCRIPTS / "commit-on-branch.sh", run.root / "scripts")
    set_push_stdout(run.records, pushed("feat_x"))
    if (run.root / _index(1)).is_file():
        run.write(_index(1), run.read(_index(1)).removesuffix("\nmine\n"))


@pytest.mark.parametrize(
    ("fails", "node", "goes_on_to"),
    [
        (_at_resolve, "resolve", "handed_off"),
        (_at_gates, "gates", "handed_off"),
        (_at_commit_plan, "commit_plan", "implement"),
        (_at_plan_push, "plan_push", "implement"),
        # Nothing on the plan is the branch's to fix, which is asked about next.
        (_at_unfixable_push, "unfixable_push", "park"),
        (_at_pick, "pick", "implement"),
        (_at_limit, "limit", "implement"),
        (_at_advance, "advance", "implement"),
        (_at_commit, "commit", "handed_off"),
        (_at_fix_push, "fix_push", "handed_off"),
        (_at_flip, "flip", "handed_off"),
        (_at_push, "push", "handed_off"),
    ],
)
def test_a_functions_failure_is_asked_answered_and_gone_on_from(
    run: _Run,
    monkeypatch: pytest.MonkeyPatch,
    fails: Callable[[_Run, pytest.MonkeyPatch], None],
    node: str,
    goes_on_to: str,
) -> None:
    fails(run, monkeypatch)
    assert run.ends("park") == ()
    [question] = run.questions()
    assert _raiser(node) + "\nRun gates: user-review round 1\n" in question
    assert run.ends("park") == ()
    assert run.said == [f"PARKED: feat_x — the park at {node} is still unanswered; no node ran"]

    _heals(run)
    if node == "gates":
        run.suite(pending("pass"))
    run.answers()
    if goes_on_to == "implement":
        run.hands_out("implement")
        assert run.drive.consumed() == (1,)
    else:
        assert run.ends(goes_on_to) == (1,)


def test_a_fix_answered_at_advance_is_made_again_whole(
    run: _Run, monkeypatch: pytest.MonkeyPatch
) -> None:
    run.write("a.txt", "mine\n")
    _at_advance(run, monkeypatch)
    run.ends("park")
    assert run.read("cli/fix.txt") == "fixed\n"
    run.answers()
    assert run.hands_out("implement").prompt == _implement_prompt("cli")
    assert run.status() == [" M a.txt", f"?? {_fix_reviews(1)}review_0.md"]


# --- whose answers and whose round ----------------------------------------------------------------


def test_an_answer_of_the_task_run_or_of_round_1_is_in_no_prompt_of_round_2(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, number=2)
    escalated = (
        "The G loop escalated at `implement`, reason `blocker`, on Finding 1 of gate round 1"
    )
    run.asks(1, "task_run_gates implement", f"{escalated}.")
    run.asks(2, "task_run_gates gates", "A call failed.")
    run.asks(
        3,
        "user_review_run_gates implement",
        f"Run gates: user-review round 1\n\n{escalated} of user-review round 1.",
    )
    run.asks(4, "user_review_run_gates gates", "Run gates: user-review round 1\n\nA call failed.")
    for number in range(1, 5):
        run.answers(number)
    run.fails_once()

    prompts = [run.hands_out("write").prompt]
    assert prompts == [_write_prompt(2)]
    run.plans(_index_text(" "))
    prompts.append(run.hands_out("arch").prompt)
    run.passes_plan()
    prompts.append(run.hands_out("implement").prompt)
    run.implements()
    prompts.append(run.hands_out("review").prompt)
    run.reviews(0, passes=True)
    assert run.ends("handed_off") == ()
    assert not any("clarifications" in prompt for prompt in prompts)


def test_the_given_round_is_worked_on_beside_a_newer_review_file(run: _Run) -> None:
    run.write("state/user_reviews/feat_x_review_2.md", "# A newer review\n")
    run.asks(1, "user_review_run_gates gates", "Run gates: user-review round 2\n\nA call failed.")
    run.asks(2, "user_review_run_gates gates", "Run gates: user-review round 1\n\nA call failed.")
    run.answers(2)
    run.fails_once()

    assert run.hands_out("write").prompt == _write_prompt(1)
    assert run.drive.consumed() == (2,)
    run.plans(_index_text(" "))
    run.hands_out("arch")
    run.passes_plan()
    assert run.hands_out("implement").prompt == _implement_prompt("cli")
    run.implements()
    assert run.hands_out("review").prompt == _review_prompt("cli", 0)
    run.reviews(0, passes=True)
    run.call()
    assert run.starts() == ["review_1_round_1", "review_1_round_2"]
    assert "- [x] RG. Run gates passed\n" in run.read(_LEDGER)
    assert run.status() == ["?? state/user_reviews/feat_x_review_2.md"]


def test_a_round_without_its_number_is_refused(run: _Run) -> None:
    with pytest.raises(ValueError) as raised:
        run.drives(None)
    assert str(raised.value) == (
        "the Run gates row of a round in a terminal needs the round's number"
    )
    assert run.starts() == []


# --- interruptions --------------------------------------------------------------------------------


@pytest.mark.parametrize("killed", [False, True], ids=["session ended", "call killed at resolve"])
def test_an_interrupted_writer_is_put_back_before_the_walk_starts_again(
    run: _Run, killed: bool
) -> None:
    run.write("a.txt", "mine\n")
    run.fails_once()
    run.hands_out("write")
    run.write(_index(1), "half\n")
    run.forget()
    if killed:
        open_walker(run.root, "feat_x", load_graph_file(_GRAPH)).start()
    assert run.hands_out("write").prompt == _write_prompt(1)
    assert run.said[0].startswith(
        "the test fix plan of gate round 1 of user-review round 1 is done again from the start: "
        f"put back {_index(1)}; "
    )
    assert run.status() == [" M a.txt"]


def test_a_file_of_both_is_asked_about_at_resolve_with_no_walk_moved(run: _Run) -> None:
    run.plants_plan(" ")
    run.write("a.txt", "mine\n")
    run.hands_out("implement")
    run.returns("implement", outcome="blocker", blocker="which owner?")
    assert run.ends("park") == ()
    run.answers(text="The cli team.\n")
    run.hands_out("implement")
    run.write("a.txt", "both\n")
    run.forget()

    saved = run.saved_walk()
    assert run.ends("park") == ()
    assert run.saved_walk() == saved
    question = run.questions()[1]
    assert question.startswith(
        "# Phase G: a check for your changes held the gates back\n\n"
        f"{_raiser('resolve')}\nRun gates: user-review round 1\n"
    )
    assert "Finding 1 of gate round 1 of user-review round 1 is done again" in question

    run.answers(2)
    assert "\nThe cli team.\n" in run.hands_out("implement").prompt
    assert run.drive.consumed() == (2,)
    assert run.read("a.txt") == "both\n"


def test_a_resumed_row_over_another_saved_step_is_refused(run: _Run) -> None:
    run.fails_once()
    run.hands_out("write")
    walker = open_walker(run.root, "feat_x", load_graph_file(_GRAPH))
    walker.next("blocker")
    with pytest.raises(ValueError, match="user_review_run_gates"):
        run.call()
    assert run.questions() == []
