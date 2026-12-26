"""The rule this file exists to enforce: with a `TerminalDrive`, `run_gates_row` stops when it needs
an agent or while a gate round runs, and a later call with a new drive goes on from there:
- a pass ends in one call, and a round that outlasts its calls is started once, asks no launcher and
  is collected by the call that finds it finished; one that died is started once more, then asked
  about;
- the writer, the reviewer, the reviser and each layer of a fix go out one per call, with the
  headless drive's prompts, and the plan and the fix are each committed once, without the user's
  files;
- every kind of park is written once, with its raiser and its title, and an answered pair is used by
  the call whose commit it waited for, or by the one that moves the walk;
- STOP, the kill switch and PAUSE between two calls of a running round reach the round first;
- no agent goes out over a task prompt that was not screened;
- the questions that say how to run a round again name its `.verdict` file: over an uncommitted file
  of the user's an answer alone starts no round, and one after that file is deleted does;
- what an interrupted agent left is put back before the walk starts again, and a file of both is
  asked about at `resolve` with no walk moved;
- a row state that does not decode is refused.

The graph, the plugin's prompts and the commit wrapper are the real ones, read only. One checkout,
the main one, is planted under `tmp_path`, its push script the suite's fake and its
`run-test-suite.sh` `fake_launcher`'s. It holds no launcher, so a call that asked one would fail.
The test plays the session, its agents and the user. Every expected value is a literal written from
the task plan's rules, the graph and the plugin's prompt blocks.

Deliberately not covered:
- The drive without a terminal: `test_run_gates_run.py` and `test_run_gates_drive.py`.
- The guards one by one: `test_terminal_gates.py`. The round's own wait: `test_gate_round.py`.
- The command, its printed actions and its time limit for a call.
"""

import asyncio
import hashlib
import json
import os
import shutil
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

import fake_launcher
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_gates_run import (
    RunGatesOutcome,
    RunGatesRequest,
    run_gates_row,
)
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    PendingAgent,
    TerminalDrive,
    WaitNeeded,
)
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from drive_scripts import drive_record, plant_drive_scripts
from fake_launcher import LauncherStep, pending, refuse
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _ROOT / "cli" / "templates" / "scripts"
_GRAPH: Final = _SCRIPTS / "flows" / "task_run_gates.graph.json"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_PLANS: Final = "state/test_fix_plans/feat_x_task_round_"
_INDEX: Final = f"{_PLANS}1.md"
_FINDING: Final = f"{_PLANS}1/finding_1.md"
_REVIEWS: Final = "state/test_fix_plan_reviews/feat_x_task_round_1/"
_LANE: Final = "state/test_run_logs/feat_x/"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_FAIL: Final = f"fail {_LANE}task_round_1.log"
_FAIL_5: Final = f"fail {_LANE}task_round_5.log"
_IGNORED: Final = (
    "scripts/\nstate/.flow_walker_state/\nstate/.dispatch_counter*\nstate/clarifications/\n"
    "state/scratch/\nstate/test_run_logs/\nstate/STOP\nstate/PAUSE*\nstate/AUTONOMOUS_STOP\n"
)
_NOT_FIXABLE: Final = (
    "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n## Not fixable on this branch\n\n- a\n"
)
_WRITE_PROMPT: Final = (
    f"Write the test fix plan. Branch: feat_x. Test log: {_LANE}task_round_1.log. "
    f"Earlier logs: none. Output: {_INDEX}."
)
_ROUND_1: Final = [
    "G: round 1 runs its gates",
    "[G · gates · round 1] → run-test-suite.sh",
    "G: the run is typed in a terminal; task_round_1 runs unsandboxed",
]


def _index_text(mark: str = " ", layers: str = "cli") -> str:
    return (
        "# Plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{mark}] **Finding 1** — a _(layer: {layers})_\n\n## Must Fix\n\n### 1. a\n"
    )


def _review_prompt(iteration: int) -> str:
    return (
        f"story_path: {_INDEX}\ntask_files_dir: {_PLANS}1/\n"
        f"prompt_path: {_LANE}task_round_1.log\nfindings_folder: {_REVIEWS}\niteration: {iteration}"
    )


def _fix_prompt(layer: str, path: str, conventions: str) -> str:
    return (
        f"Implement 1. a from {_FINDING}.\nlayer: {layer}\nlayers[].path: {path}\n"
        f"layers[].conventions: {conventions}"
    )


async def _empty_process_table(_request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


class _Run:
    """A main checkout on `feat_x` whose reviews are done. Each call builds a new drive, as a
    process would, and forgets the hand-out once the walk ended, as the command does."""

    def __init__(self, home: Path) -> None:
        self._home = home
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
        sha = hashlib.sha256(b"# Task\n").hexdigest()
        self.plants(
            {
                ".gitignore": _IGNORED,
                "devscene.config.json": json.dumps(config),
                _PROMPT: "# Task\n",
                _LEDGER: (
                    f"# Flow progress\n\n## Planning\n  - screened: {_PROMPT} sha256={sha}\n"
                    "- [x] C. Code review\n- [ ] G. Run gates passed\n"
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

    def starts(self) -> list[str]:
        """The label of every start of the gate script since `suite` planted it."""
        return self._starts.read_text(encoding="utf-8").splitlines()

    def finishes(self, line: str) -> None:
        """Round 1, left running, ends."""
        self.write(f"{_LANE}task_round_1.verdict", f"{line}\n")
        (self.root / f"{_LANE}task_round_1.running").unlink()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def plants(self, texts: dict[str, str]) -> None:
        for rel, text in texts.items():
            self.write(rel, text)
        commit(self.root, [self.root / rel for rel in texts], "chore: Plant")

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def files_of(self, revision: str) -> list[str]:
        return git(self.root, "show", "--format=", "--name-only", revision).splitlines()

    def commits(self) -> int:
        return int(git(self.root, "rev-list", "--count", "HEAD"))

    def status(self) -> list[str]:
        return git(self.root, "status", "--porcelain", "--untracked-files=all").splitlines()

    # --- the session, its agents and the user -----------------------------------------------------

    def _new_drive(self) -> TerminalDrive:
        return TerminalDrive(self.root, "state", "feat_x", narrate=self.said.append)

    def call(self, *, ends: bool = True) -> RunGatesOutcome | PendingAgent | str:
        """An outcome, the agent that goes out, or what the call waits for. With `ends`, its time is
        up as soon as a round is found running."""
        self.drive = self._new_drive()
        self.said.clear()
        request = RunGatesRequest(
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
            read_process_table=_empty_process_table,
            plugin_dir=_ROOT / "plugin",
            command=("false",),
            scratch=self._home / "scratch",
            terminal=self.drive,
            call_ends=lambda: ends,
        )
        try:
            outcome = asyncio.run(run_gates_row(request))
        except AgentsNeeded:
            [agent] = self.drive.pending()
            return agent
        except WaitNeeded as waiting:
            return str(waiting)
        except PromptEdited:
            self.forget()
            raise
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
        assert isinstance(outcome, RunGatesOutcome), outcome
        assert outcome.kind == kind, self.questions()
        return outcome.consumed

    def returns(self, node: str, **fields: object) -> None:
        self.write(f"state/scratch/flow-walker-feat_x/{node}.md", return_block(fields))

    def plans(self, text: str, node: str = "write", *, fixable: int = 1) -> None:
        """The writer writes the index and its finding, and returns."""
        self.write(_INDEX, text)
        if fixable:
            self.write(_FINDING, f"### 1. a\n\nby {node}\n")
        self.returns(
            node,
            outcome="returned",
            fix_plan_file=_INDEX,
            fix_plan_dir=f"{_PLANS}1/",
            fixable=fixable,
            not_fixable=0 if fixable else 1,
        )

    def reviews(self, number: int, *, passes: bool) -> None:
        rel = f"{_REVIEWS}review_{number}.md"
        self.write(rel, "# Review\n")
        if passes:
            self.returns("arch", outcome="PASS", findings_file=rel)
        else:
            self.returns("arch", outcome="FAIL", findings_file=rel, must_fix_count=1)

    def implements(self, rel: str, text: str = "fixed\n") -> None:
        self.write(rel, text)
        self.returns("implement", outcome="implemented")

    def questions(self) -> list[str]:
        folder = self.root / _CLARIFICATIONS
        return [path.read_text(encoding="utf-8") for path in sorted(folder.glob("question_*.md"))]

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
    assert run.starts() == ["task_round_1"]
    assert run.said[:4] == [*_ROUND_1, "[G · gates · round 1] pass"]
    [ticked] = run.said[4:]
    assert ticked.startswith("G: ledger entry G ticked: ")
    assert "- [x] G. Run gates passed\n" in git(run.root, "show", f"HEAD:{_LEDGER}")
    assert run.files_of("HEAD") == [_LEDGER]
    assert run.status() == [" M a.txt"]


def test_a_round_that_outlasts_two_calls_is_started_once(run: _Run) -> None:
    run.suite(pending())
    assert run.call() == "task_round_1 is still running"
    assert run.said == _ROUND_1
    record = TerminalRecordStore(run.root, "state", "feat_x").read()
    assert record is not None
    assert record.handed_out == ()
    assert set(record.row_state) == {"memory", "prompt", "fix", "answers", "wait"}
    assert record.row_state["wait"] == {"label": "task_round_1", "relaunched": False}

    assert run.call() == "task_round_1 is still running"
    assert run.said == []

    run.finishes("pass")
    assert run.ends("handed_off") == ()
    assert run.said[0] == "[G · gates · round 1] pass"
    assert run.starts() == ["task_round_1"]


def test_a_round_that_died_between_calls_is_started_once_more_then_asked_about(run: _Run) -> None:
    run.suite(pending(), pending())
    running = run.root / f"{_LANE}task_round_1.running"
    assert run.call() == "task_round_1 is still running"
    running.unlink()
    assert run.call() == "task_round_1 is still running"
    record = TerminalRecordStore(run.root, "state", "feat_x").read()
    assert record is not None
    assert record.row_state["wait"] == {"label": "task_round_1", "relaunched": True}
    running.unlink()
    assert run.ends("park") == ()
    assert run.starts() == ["task_round_1", "task_round_1"]
    [question] = run.questions()
    assert "no run in flight for task_round_1" in question


@pytest.mark.parametrize(
    ("signal", "kind"),
    [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill_switch"), ("PAUSE", "pause")],
)
def test_a_halt_between_two_calls_reaches_the_running_round_first(
    run: _Run, signal: str, kind: str
) -> None:
    run.suite(pending())
    assert run.call() == "task_round_1 is still running"
    run.write(f"state/{signal}", "")
    assert run.ends(kind) == ()
    assert run.said[0] == f"G: {signal} during task_round_1: no round in flight to end"
    assert run.starts() == ["task_round_1"]
    if signal == "PAUSE":
        assert "- next step: call resolve\n" in run.read("state/PAUSE_PROGRESS.md")


# --- the plan and its fixes -----------------------------------------------------------------------


def test_a_fail_is_planned_revised_fixed_and_gated_again_one_agent_a_call(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    run.write("mine.txt", "mine\n")
    run.suite(pending(), pending("pass"))
    assert run.call() == "task_round_1 is still running"
    run.finishes(_FAIL)
    before = run.commits()

    beat = "[G · test-fix-plan · iter {}] → test-fix-plan-writer"
    assert run.call() == PendingAgent(
        "write", "test-fix-plan-writer", _WRITE_PROMPT, 0, beat.format(0)
    )
    assert run.said == [f"[G · gates · round 1] {_FAIL}"]
    run.plans(_index_text())
    arch = run.hands_out("arch")
    assert arch.prompt == _review_prompt(0)
    assert arch.heartbeat == "[G · test-fix-plan · arch · iter 0] → architecture-reviewer"
    run.reviews(0, passes=False)
    assert run.call() == PendingAgent(
        "revise",
        "test-fix-plan-writer",
        f"Revise the test fix plan at {_INDEX} per architecture findings: {_REVIEWS}review_0.md.",
        1,
        beat.format(1),
    )
    run.plans(_index_text(layers="cli, general"), "revise")
    assert run.hands_out("arch").prompt == _review_prompt(1)
    assert run.commits() == before

    run.reviews(1, passes=True)
    first = run.hands_out("implement")
    assert first.prompt == _fix_prompt("cli", "cli", "c.md")
    assert first.heartbeat == "[G · Item 1 · cli · iter 0] → layer-implementer"
    assert run.commits() == before + 1
    plan = [f"{_REVIEWS}review_0.md", f"{_REVIEWS}review_1.md", _INDEX, _FINDING]
    assert run.files_of("HEAD") == plan
    assert run.said[0].startswith("G: round 1's test fix plan committed: ")

    run.implements("cli/fix.txt")
    assert run.hands_out("implement").prompt == _fix_prompt("general", ".", "g.md")
    assert run.commits() == before + 1
    run.implements("b.txt")
    assert run.ends("handed_off") == ()
    assert run.commits() == before + 3
    assert run.files_of("HEAD~1") == ["b.txt", "cli/fix.txt", _INDEX]
    assert run.read(_INDEX) == _index_text("x", "cli, general")
    assert run.starts() == ["task_round_1", "task_round_2"]
    assert run.status() == [" M a.txt", "?? mine.txt"]
    assert run.read("a.txt") == "mine\n"
    assert run.read("state/.dispatch_counter") == "6\n"
    assert not any(line.startswith("restore-run-copy.sh") for line in drive_record(run.records))


def test_an_unusable_return_is_asked_for_again_with_the_same_prompt(run: _Run) -> None:
    run.suite(pending(_FAIL))
    run.hands_out("write")
    run.plans(_index_text())
    first = run.hands_out("arch")
    # The reviewer wrote its file and then failed: the next one is not sent the next free index.
    run.write(f"{_REVIEWS}review_0.md", "# Review\n")
    run.write("state/scratch/flow-walker-feat_x/arch.md", "I could not finish.")
    assert run.hands_out("arch").prompt == first.prompt


def test_no_writer_goes_out_over_an_edited_prompt(run: _Run) -> None:
    run.suite(pending())
    assert run.call() == "task_round_1 is still running"
    run.finishes(_FAIL)
    run.write(_PROMPT, "# Another task\n")
    with pytest.raises(PromptEdited):
        run.call()
    assert run.drive.pending() == ()
    assert run.starts() == ["task_round_1"]


# --- the parks ------------------------------------------------------------------------------------


def _writer_out(run: _Run) -> None:
    run.suite(pending(_FAIL))
    run.hands_out("write")


def _reviewer_out(run: _Run) -> None:
    _writer_out(run)
    run.plans(_index_text())
    run.hands_out("arch")


def _refused_start(run: _Run) -> None:
    run.suite(refuse("no config"))


def _writers_questions(run: _Run) -> None:
    _writer_out(run)
    run.returns("write", outcome="questions", questions=["Which suite owns the flake?"])


def _writers_blocker(run: _Run) -> None:
    _writer_out(run)
    run.returns("write", outcome="blocker", blocker="the log is unreadable")


def _no_plan_written(run: _Run) -> None:
    _writer_out(run)
    run.plans(_index_text())
    (run.root / _INDEX).unlink()


def _nothing_fixable(run: _Run) -> None:
    _writer_out(run)
    run.plans(_NOT_FIXABLE, fixable=0)


def _reviewers_blocker(run: _Run) -> None:
    _reviewer_out(run)
    run.returns("arch", outcome="blocker", blocker="the index is unreadable")


def _five_failed_reviews(run: _Run) -> None:
    _reviewer_out(run)
    for number in range(4):
        run.reviews(number, passes=False)
        run.hands_out("revise")
        run.plans(_index_text(), "revise")
        run.hands_out("arch")
    run.reviews(4, passes=False)


def _implementers_blocker(run: _Run) -> None:
    run.plants({_INDEX: _index_text(), _FINDING: "### 1. a\n"})
    run.hands_out("implement")
    run.returns("implement", outcome="blocker", blocker="which owner?")


def _failed_at_the_cap(run: _Run) -> None:
    run.plants({f"{_PLANS}{j}.md": _index_text("x") for j in range(1, 5)})
    run.write(f"{_LANE}task_round_5.log", "failed\n")
    run.suite(pending(_FAIL_5))


@pytest.mark.parametrize(
    ("leads_to", "raiser", "title", "quoted"),
    [
        (
            _refused_start,
            "gates",
            "A call failed at gates (run_gate_round)",
            "run-test-suite.sh: no config",
        ),
        (
            _writers_questions,
            "write",
            "Phase G round 1: test-fix-plan-writer escalated (questions)",
            "## Q1 — Which suite owns the flake?",
        ),
        (
            _writers_blocker,
            "write",
            "Phase G round 1: test-fix-plan-writer escalated (blocker)",
            "> the log is unreadable",
        ),
        (
            _no_plan_written,
            "write",
            "Phase G round 1: test-fix-plan-writer escalated (error)",
            f"> test-fix-plan-writer returned and wrote no {_INDEX}",
        ),
        (
            _nothing_fixable,
            "unfixable_push",
            "Phase G round 1: nothing on the test fix plan is the branch's to fix",
            f"Test fix plan: {_INDEX}",
        ),
        (
            _reviewers_blocker,
            "arch",
            "Phase G round 1: the architecture gate escalated (blocker)",
            "> the index is unreadable",
        ),
        (
            _five_failed_reviews,
            "arch",
            "Phase G round 1: the architecture gate escalated (cap)",
            f"Latest findings file: `{_REVIEWS}review_4.md`",
        ),
        (
            _implementers_blocker,
            "implement",
            "G loop escalated at implement (blocker)",
            "on Finding 1 of gate round 1.",
        ),
        (
            _failed_at_the_cap,
            "gates",
            "Phase G round 5: the gates failed at the round cap of 5",
            f"- `{_LANE}task_round_5.log`",
        ),
    ],
)
def test_each_park_is_written_once_with_its_raiser_and_title(
    run: _Run, leads_to: Callable[[_Run], None], raiser: str, title: str, quoted: str
) -> None:
    leads_to(run)
    assert run.ends("park") == ()
    [question] = run.questions()
    assert question.startswith(
        f"# {title}\n\nRaised by: task_run_gates {raiser} (script-driven planning)\n"
    )
    assert quoted in question

    starts = run.starts()
    assert run.ends("park") == ()
    assert run.said == [f"PARKED: feat_x — the park at {raiser} is still unanswered; no node ran"]
    assert len(run.questions()) == 1
    assert run.starts() == starts


def test_a_plans_answer_reaches_the_writer_and_is_used_by_the_plans_commit(run: _Run) -> None:
    _nothing_fixable(run)
    assert run.ends("park") == ()
    run.answers()
    pair = f"{_CLARIFICATIONS}/question_1.md + {_CLARIFICATIONS}/answer_1.md"
    assert run.hands_out("write").prompt == f"{_WRITE_PROMPT} Park answer: {pair}."
    assert run.drive.consumed() == ()
    run.plans(f"{_index_text()}\nPark answer consumed: {pair}\n")
    run.hands_out("arch")
    assert run.drive.consumed() == ()
    run.reviews(0, passes=True)
    run.hands_out("implement")
    assert run.drive.consumed() == (1,)


def test_a_findings_answer_reaches_its_implementer_and_is_used_by_its_commit(run: _Run) -> None:
    _implementers_blocker(run)
    run.write("b.txt", "half\n")
    assert run.ends("park") == ()
    run.answers(text="The cli team.\n")
    prompt = run.hands_out("implement").prompt
    assert prompt.startswith(_fix_prompt("cli", "cli", "c.md") + "\ncontext_notes: ")
    assert "\nThe cli team.\n" in prompt
    assert run.drive.consumed() == ()
    # What the stopped agent left is not the next one's.
    assert run.read("b.txt") == "b\n"
    run.implements("cli/fix.txt")
    run.suite(pending("pass"))
    assert run.ends("handed_off") == (1,)
    assert run.files_of("HEAD~1") == ["cli/fix.txt", _INDEX]


def test_an_answered_failed_call_runs_again_and_its_pair_is_used(run: _Run) -> None:
    _refused_start(run)
    run.ends("park")
    run.answers()
    run.suite(pending())
    assert run.call() == "task_round_1 is still running"
    assert run.drive.consumed() == (1,)


# --- a round run again ----------------------------------------------------------------------------


def _cap_goes_on(run: _Run) -> None:
    assert run.ends("park") == (1,)


def _writer_goes_on(run: _Run) -> None:
    run.hands_out("write")
    assert run.drive.consumed() == (1,)


@pytest.mark.parametrize(
    ("leads_to", "label", "kept"),
    [
        (_writers_questions, "task_round_1", _writer_goes_on),
        (_failed_at_the_cap, "task_round_5", _cap_goes_on),
    ],
    ids=["questions", "round cap"],
)
@pytest.mark.parametrize("deleted", [False, True], ids=["answer alone", "file deleted"])
def test_only_deleting_the_named_file_starts_the_round_again(
    run: _Run,
    leads_to: Callable[[_Run], None],
    label: str,
    kept: Callable[[_Run], None],
    deleted: bool,
) -> None:
    run.write("a.txt", "mine\n")
    leads_to(run)
    assert run.ends("park") == ()
    verdict = run.root / f"{_LANE}{label}.verdict"
    [question] = run.questions()
    assert f"delete `{verdict}`." in question
    assert ".commit`" not in question
    assert not (run.root / f"{_LANE}{label}.commit").exists()
    run.suite(pending("pass"))
    if deleted:
        verdict.unlink()
    run.answers()
    if deleted:
        assert run.ends("handed_off") == (1,)
        assert run.starts() == [label]
    else:
        kept(run)
        assert run.starts() == []


# --- interruptions --------------------------------------------------------------------------------


def test_an_interrupted_writer_is_put_back_before_the_walk_starts_again(run: _Run) -> None:
    run.write("a.txt", "mine\n")
    _writer_out(run)
    run.write(_INDEX, "half\n")
    run.forget()
    assert run.hands_out("write").prompt == _WRITE_PROMPT
    assert run.said[0].startswith(
        f"the test fix plan of gate round 1 is done again from the start: put back {_INDEX}; "
    )
    assert run.status() == [" M a.txt"]


def test_a_file_of_both_is_asked_about_at_resolve_with_no_walk_moved(run: _Run) -> None:
    run.plants({_INDEX: _index_text(), _FINDING: "### 1. a\n"})
    run.write("a.txt", "mine\n")
    run.hands_out("implement")
    run.write("a.txt", "both\n")
    run.forget()
    [walk] = (run.root / "state/.flow_walker_state").glob("task_run_gates/*.json")
    saved = walk.read_bytes()
    assert run.ends("park") == ()
    [question] = run.questions()
    assert question.startswith(
        "# Phase G: a check for your changes held the gates back\n\n"
        "Raised by: task_run_gates resolve (script-driven planning)\n"
    )
    assert "Finding 1 of gate round 1 is done again from the start" in question
    assert "go through a git filter: a.txt. Take that part out" in question
    assert walk.read_bytes() == saved

    run.answers()
    run.hands_out("implement")
    assert run.drive.consumed() == (1,)
    assert run.read("a.txt") == "both\n"


# --- the row's state ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("change", "cause"),
    [
        ({"more": 1}, "its keys are not the row's"),
        ({"memory": 1}, "the gates memory's findings file is neither a path nor null"),
        ({"prompt": 1}, "the last prompt's keys are not node, counters, round, arm and text"),
        ({"fix": 1}, "the fix loop's keys are not round, picked, notes and clauses"),
        ({"answers": 1}, "the review answers' delivered pairs are not a list"),
        (
            {"wait": {"label": "task_round_1"}},
            "the wait is not a label and whether its round was relaunched",
        ),
    ],
    ids=lambda value: next(iter(value)) if isinstance(value, dict) else "",
)
def test_a_row_state_that_does_not_decode_is_refused(
    run: _Run, change: dict[str, object], cause: str
) -> None:
    run.suite(pending())
    run.call()
    store = TerminalRecordStore(run.root, "state", "feat_x")
    record = store.read()
    assert record is not None
    store.write(replace(record, row_state={**record.row_state, **change}))
    with pytest.raises(ValueError) as raised:
        run.call()
    assert str(raised.value) == (
        f"the terminal record's state of 'task_run_gates' does not decode: {cause}"
    )
    assert run.said == []
