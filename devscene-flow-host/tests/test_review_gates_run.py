"""The rule this file exists to enforce: `host/review_gates_run.py` → `run_review_gates_row` drives
the active user-review round's `user_review_run_gates` walk from where an earlier drive left it. An
open park of this round runs nothing; an earlier round's open park and a task run's do not hold
this round; an unanswered function park stays parked and an answered one, archived or not,
continues at its node; a saved `Call` at `flip` continues there; the answer arm's writer prompt
carries this round's pair and not another round's; `consumed` holds a this-round round-cap answer,
leaves a pair whose origin names no flow and a task-run pair, and holds the answer-mode pair only
once the plan's commit landed; a drive that has worked halts on budget before `resolve` when the
deadline has passed. With `fix_unfinished` and the record of a started fix of the round's
interactive tests, a drive that restores the run copy has cleared the record, and one held by an
open question keeps it. On the launcher's `in-session` the run copy's own suite runs the round; its
refusal parks at `gates`, and the answered park starts the round again. On the `fix` arm the drive
makes the round's fix, has it reviewed and commits it with its review file, then runs the next gate
round; a fix's implementer prompt carries this round's answered blocker and not an earlier round's
or a task run's; an answered fix park is consumed only once that fix's commit lands; an answered
review-limit park restores the run copy and starts again from `resolve`; an answered commit park
continues at `commit` with nothing dispatched again.

The graph is the real `cli/templates/scripts/flows/user_review_run_gates.graph.json` and the plugin
the real `plugin/`, both read only. The worktree is a `git init` repository under `tmp_path` with
its own `devscene.config.json`, a round's user-review file and an `RG` ledger; the main checkout's
launcher is planted through `fake_launcher.plant_launcher`, its commit wrapper a stub that commits
the `--plan` path when given one — for `--unit review_item` after ticking the finding, with every
change outside the state directory and the `--findings` folder — and refuses once when its
`refuse_once` file exists, its push script a stub printing nothing, and its restore script a stub
logging its arguments and answering `restored: none`. `PD_GATE_POLL_SECS` and
`PD_BACKOFF_SECS` are `0` in every case. Each agent is `fake_claude` behind `_SESSION`, which picks
the agent's scenario by its `--agent` value and first writes the files its `writes.json` names. The
process table is `_empty_process_table`. Every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- What each exit writes: `tests/test_review_gates_exits.py`.
- The function nodes' own outcomes: `tests/test_run_gates.py`.
- The task run's Run gates drive: `tests/test_run_gates_run.py`.
"""

import asyncio
import json
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, load_graph_file

import fake_launcher
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.open_fix import OpenFixStore
from devscene_flow_host.host.review_gates_run import run_review_gates_row
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from fake_claude import plant
from fake_launcher import LauncherStep
from round_fixtures import commit, git
from session_events import init_event, result_event, return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _ROOT / "cli/templates/scripts/flows/user_review_run_gates.graph.json"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_WRITER: Final = "test-fix-plan-writer"
_WRITER_TOOLS: Final = ("Read", "Write", "Edit", "Bash", "Glob", "Grep")
_STATE: Final = "state"
_BRANCH: Final = "feat_x"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_LANE: Final = "state/test_run_logs/feat_x"
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_LEDGER: Final = "# Flow progress\n\n- [x] C. Code review\n- [ ] RG.     Run gates passed\n"
_TICKED: Final = "# Flow progress\n\n- [x] C. Code review\n- [x] RG.     Run gates passed\n"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_INDEX_1: Final = "state/test_fix_plans/feat_x_review_1_round_1.md"
_INDEX_2: Final = "state/test_fix_plans/feat_x_review_2_round_1.md"
_NOT_FIXABLE: Final = "# Index\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
_QUESTIONS: Final = {"outcome": "questions", "questions": ["Which suite owns the flake?"]}
_TIME_LEFT: Final = "60s needed, 0s left before HARNESS_JOB_DEADLINE_EPOCH"
_TEST_ROUND_FIX: Final = "Finding 1 of round 1 of the interactive tests of user-review round 1"
# Picks the agent's scenario directory by the `--agent` value, writes its `writes.json` files under
# the session's cwd, then becomes `fake_claude` with the executor's argv.
_SESSION: Final = (
    "import json, os, pathlib, sys\n"
    "rest = sys.argv[2:]\n"
    "agent = rest[rest.index('--agent') + 1].split(':')[-1]\n"
    "base = pathlib.Path(sys.argv[1]) / agent\n"
    "writes = base / 'writes.json'\n"
    "if writes.exists():\n"
    "    for rel, text in json.loads(writes.read_text(encoding='utf-8')).items():\n"
    "        path = pathlib.Path(rel)\n"
    "        path.parent.mkdir(parents=True, exist_ok=True)\n"
    "        path.write_text(text, encoding='utf-8')\n"
    "prefix = json.loads((base / 'prefix.json').read_text(encoding='utf-8'))\n"
    "os.execv(prefix[0], [*prefix, *rest])\n"
)
_WRAPPER: Final = """import pathlib, subprocess, sys
here = pathlib.Path(sys.argv[0]).parent
args = sys.argv[1:]
refuse = here / "refuse_once"
if refuse.exists():
    refuse.unlink()
    print("error: refused once")
    sys.exit(1)
sha = "0123456789abcdef0123456789abcdef01234567"
subject = "chore: Flow progress RG for feat_x"
flipped = None
if "--plan" in args:
    repo, plan = args[args.index("--repo") + 1], args[args.index("--plan") + 1]
    git = ["git", "-C", repo, "-c", "user.name=r", "-c", "user.email=r@r"]
    git += ["-c", "commit.gpgsign=false"]
    if args[args.index("--unit") + 1] == "review_item":
        unit_id = args[args.index("--id") + 1]
        index = pathlib.Path(repo) / plan
        lines = index.read_text(encoding="utf-8").split("\\n")
        opening = f"[ ] **Finding {unit_id}** "
        at = next(n for n, line in enumerate(lines) if opening in line)
        lines[at] = lines[at].replace("[ ]", "[x]", 1)
        flipped = lines[at]
        index.write_text("\\n".join(lines), encoding="utf-8")
        subprocess.run([*git, "add", "-A", "--", ".", ":(exclude)state"], check=True)
        staged = [plan]
        if "--findings" in args:
            staged.append(args[args.index("--findings") + 1])
        subprocess.run([*git, "add", "--", *staged], check=True)
        subject = f"fix: Finding {unit_id} for feat_x"
    else:
        subprocess.run([*git, "add", "--", plan], check=True)
        subject = "chore: Test fix plan for feat_x"
    subprocess.run([*git, "commit", "-q", "-m", subject], check=True)
    sha = subprocess.run(
        [*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
print(f"commit_sha: {sha}")
print(f"subject: {subject}")
print("files_committed: 1")
if flipped is not None:
    print(f"plan_flipped: {flipped}")
"""
_IMPLEMENTER: Final = "layer-implementer"
_REVIEWER: Final = "layer-reviewer"
_REVIEWER_TOOLS: Final = ("Read", "Glob", "Grep", "Bash", "Write")
_WORK: Final = "src/fix.txt"
_FIX_INDEX: Final = (
    "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
    "1. [ ] **Finding 1** — a _(layer: general)_\n\n## Must Fix\n\n### 1. a\n"
)
_FIX_LINE: Final = "G: round 1's test fix plan has open findings; the driver fixes them"
_IMPLEMENTED: Final = {"outcome": "implemented"}
_FAILED_REVIEW: Final = "# general review — iteration {n}\n\nverdict: FAIL\n\n## Must Fix\n\n1. x\n"
_RESTORE: Final = (
    '#!/usr/bin/env bash\nprintf \'%s\\n\' "$*" >>"$(dirname "$0")/restores.log"\n'
    "echo 'restored: none'\n"
)


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_GATE_POLL_SECS", "0")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH", raising=False)


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


async def _empty_process_table(request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


class _Row:
    def __init__(
        self, tmp_path: Path, script: Sequence[LauncherStep] = (), *, number: int = 1
    ) -> None:
        self.tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.root = tmp_path / "copy"
        config = {
            "defaultBranch": "main",
            "stateDir": _STATE,
            "scriptsDir": "scripts",
            "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
        }
        _write(self.root / "devscene.config.json", json.dumps(config))
        _write(self.root / _LEDGER_REL, _LEDGER)
        for n in range(1, number + 1):
            suffix = "" if n == 1 else f"_{n}"
            _write(self.root / f"state/user_reviews/feat_x_review{suffix}.md", "# Review\n")
        git(self.root, "init", "-q", "-b", _BRANCH)
        self.record = fake_launcher.plant_launcher(self.main, self.root, _STATE, _BRANCH, script)
        scripts = self.main / fake_launcher.SCRIPTS_DIR
        _write(scripts / "wrapper.py", _WRAPPER)
        wrapper = _write(
            scripts / "commit-on-branch.sh",
            f'#!/usr/bin/env bash\nexec "{sys.executable}" "$(dirname "$0")/wrapper.py" "$@"\n',
        )
        wrapper.chmod(0o755)
        push = _write(scripts / "push-branch.sh", "#!/usr/bin/env bash\necho ''\n")
        push.chmod(0o755)
        _write(scripts / "restore-run-copy.sh", _RESTORE).chmod(0o755)

    def run(
        self, *, worked: bool = False, deadline: str | None = None, fix_unfinished: bool = False
    ) -> RowOutcome:
        self.lines: list[str] = []
        scratch = self.tmp_path / "scratch"
        scratch.mkdir(exist_ok=True)
        environ = dict(os.environ)
        if deadline is not None:
            environ["HARNESS_JOB_DEADLINE_EPOCH"] = deadline
        request = RowRequest(
            branch=_BRANCH,
            worktree=self.root,
            main_repo=self.main,
            state_dir=_STATE,
            graph=load_graph_file(_GRAPH),
            log_path=self.tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.lines.append,
            environ=environ,
            plugin_dir=_PLUGIN_DIR,
            plugin_dir_added=False,
            command=(sys.executable, "-c", _SESSION, str(self.tmp_path / "agents")),
            shared_args=(),
            venv=None,
            scratch=scratch,
        )
        return asyncio.run(
            run_review_gates_row(
                request,
                worked_in_this_drive=worked,
                fix_unfinished=fix_unfinished,
                read_process_table=_empty_process_table,
            )
        )

    def agent(
        self,
        agent: str,
        document: Mapping[str, object],
        writes: Mapping[str, str] | None = None,
        tools: Sequence[str] = _WRITER_TOOLS,
    ) -> None:
        directory = self.tmp_path / "agents" / agent
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "writes.json").unlink(missing_ok=True)
        steps = [
            {"stdout": init_event(tools)},
            {"stdout": result_event(return_block(document))},
        ]
        prefix = plant(directory, {"argv_file": str(directory / "argv.json"), "steps": steps})
        _write(directory / "prefix.json", json.dumps(list(prefix)))
        if writes is not None:
            _write(directory / "writes.json", json.dumps(dict(writes)))

    def prompt(self, agent: str) -> str:
        argv: list[str] = json.loads(
            (self.tmp_path / "agents" / agent / "argv.json").read_text(encoding="utf-8")
        )
        return argv[argv.index("-p") + 1]

    def launches(self) -> list[str]:
        return self.record.read_text(encoding="utf-8").splitlines()

    def ledger(self) -> str:
        return (self.root / _LEDGER_REL).read_text(encoding="utf-8")

    def question(self, n: int, raised_by: str, *lines: str) -> None:
        body = "".join(f"{line}\n\n" for line in lines)
        _write(
            self.root / _CLARIFICATIONS / f"question_{n}.md",
            f"# Asked\n\nRaised by: {raised_by}\n\n{body}## Q1 — Why?\n",
        )

    def answer(self, n: int) -> None:
        _write(self.root / _CLARIFICATIONS / f"answer_{n}.md", "Go on.\n")

    def questions(self) -> list[str]:
        folder = self.root / _CLARIFICATIONS
        return sorted(path.name for path in folder.glob("question_*.md"))

    def plant_fix_round(self, index: str) -> None:
        """Every planted file committed, with `index` a test fix plan holding one open finding."""
        _write(self.root / index, _FIX_INDEX)
        _write(self.root / index.removesuffix(".md") / "finding_1.md", "### 1. a\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "plant the fix round")

    def fixer(self, document: Mapping[str, object] = _IMPLEMENTED) -> None:
        writes = {_WORK: "fixed\n"} if document == _IMPLEMENTED else None
        self.agent(_IMPLEMENTER, document, writes)

    def reviewer(self, folder: str, n: int) -> None:
        review = f"{folder}review_{n}.md"
        self.agent(
            _REVIEWER,
            {"outcome": "PASS", "findings_file": review},
            {review: "verdict: PASS\n"},
            tools=_REVIEWER_TOOLS,
        )

    def dispatched(self, agent: str) -> bool:
        return (self.tmp_path / "agents" / agent / "argv.json").is_file()

    def forget_dispatches(self) -> None:
        for argv in (self.tmp_path / "agents").glob("*/argv.json"):
            argv.unlink()

    def restores(self) -> list[str]:
        log = self.main / fake_launcher.SCRIPTS_DIR / "restores.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _raiser(node: str) -> str:
    return f"user_review_run_gates {node} (script-driven planning)"


def _round_line(number: int) -> str:
    return f"Run gates: user-review round {number}"


def _launched(row: _Row, *labels: str) -> list[str]:
    return [f"{row.root} {label}" for label in labels]


# --- the entry ------------------------------------------------------------------------------------


def test_with_no_review_file_the_drive_is_a_record_error(tmp_path: Path) -> None:
    row = _Row(tmp_path, number=0)
    with pytest.raises(RecordError, match="^no user-review file exists for branch 'feat_x'$"):
        row.run()
    assert row.launches() == []


def test_an_open_park_of_this_round_runs_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    row.question(1, _raiser("write"), _round_line(1))

    assert row.run() == RowOutcome("park")
    assert row.lines == ["PARKED: feat_x — the park at write is still unanswered; no node ran"]
    assert row.launches() == []
    assert row.questions() == ["question_1.md"]
    assert row.ledger() == _LEDGER


def test_an_earlier_rounds_open_park_and_a_task_runs_do_not_hold_this_round(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")], number=2)
    row.question(1, _raiser("write"), _round_line(1))
    row.question(2, "task_run_gates write (script-driven planning)")

    assert row.run() == RowOutcome("handed_off", ())
    assert row.launches() == _launched(row, "review_2_round_1")
    assert row.ledger() == _TICKED
    assert row.lines[0] == "G: round 1 runs its gates"


def test_an_unanswered_function_park_stays_parked_and_an_answered_one_continues_there(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.refuse("not a run copy"), fake_launcher.pending("pass")])
    assert row.run() == RowOutcome("park", ())
    assert row.questions() == ["question_1.md"]

    assert row.run() == RowOutcome("park")
    assert row.lines == ["PARKED: feat_x — the park at gates is still unanswered; no node ran"]
    assert row.launches() == _launched(row, "review_1_round_1")

    row.answer(1)
    assert row.run() == RowOutcome("handed_off", (1,))
    assert "G: round 1 runs its gates" not in row.lines
    assert row.launches() == _launched(row, "review_1_round_1", "review_1_round_1")
    assert row.ledger() == _TICKED


def test_a_suite_refusal_parks_at_gates_and_the_answered_park_starts_the_round_again(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.in_session()] * 2)
    steps = [fake_launcher.refuse("no config"), fake_launcher.pending("pass")]
    suite = fake_launcher.plant_suite(row.root, _STATE, _BRANCH, steps)
    assert row.run() == RowOutcome("park", ())
    question = (row.root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert f"Raised by: {_raiser('gates')}\n" in question
    assert "\nrun-test-suite.sh: no config\n" in question
    assert row.ledger() == _LEDGER

    row.answer(1)
    assert row.run() == RowOutcome("handed_off", (1,))
    assert row.launches() == _launched(row, "review_1_round_1", "review_1_round_1")
    assert suite.read_text(encoding="utf-8").splitlines() == ["review_1_round_1"] * 2
    assert row.ledger() == _TICKED


def test_an_archived_answer_to_a_function_park_continues_at_its_node(tmp_path: Path) -> None:
    row = _Row(tmp_path, [fake_launcher.refuse("not a run copy"), fake_launcher.pending("pass")])
    row.run()
    row.answer(1)
    archive = row.root / _CLARIFICATIONS / "answered"
    archive.mkdir()
    for name in ("question_1.md", "answer_1.md"):
        (row.root / _CLARIFICATIONS / name).rename(archive / name)

    assert row.run() == RowOutcome("handed_off", ())
    assert row.launches() == _launched(row, "review_1_round_1", "review_1_round_1")


def test_a_saved_call_at_flip_continues_there(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _write(row.root / _LANE / "review_1_round_1.verdict", "pass\n")
    walker = open_walker(row.root, _BRANCH, load_graph_file(_GRAPH))
    walker.start()
    walker.next("run")
    saved = walker.next("passed")
    assert isinstance(saved, Call)
    assert saved.node == "flip"

    assert row.run() == RowOutcome("handed_off", ())
    assert row.launches() == []
    assert row.lines == [f"G: ledger entry RG ticked: {_SHA} chore: Flow progress RG for feat_x"]
    assert row.ledger() == _TICKED


def test_a_drive_that_has_worked_halts_on_budget_before_resolve(tmp_path: Path) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])

    assert row.run(worked=True, deadline="1") == RowOutcome("budget", ())
    assert row.launches() == []
    assert row.lines == ["PAUSED: feat_x — G"]
    progress = (row.root / "state/PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert progress.endswith(f"- phase: G\n- next step: call resolve; {_TIME_LEFT}\n")


# --- a fix of the interactive tests, left started -------------------------------------------------


def _started_test_round_fix(row: _Row) -> OpenFixStore:
    """Every planted file committed, and the record of a started fix of the interactive tests."""
    git(row.root, "add", "-A")
    git(row.root, "commit", "-q", "-m", "plant the round")
    store = OpenFixStore(row.root, _STATE, _BRANCH)
    store.write(_TEST_ROUND_FIX)
    return store


def test_a_drive_that_restores_a_started_fix_of_the_tests_clears_its_record(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    store = _started_test_round_fix(row)

    assert row.run(fix_unfinished=True) == RowOutcome("handed_off", ())
    assert row.restores() == [str(row.root)]
    assert store.read() is None
    assert row.launches() == _launched(row, "review_1_round_1")


def test_a_drive_held_by_an_open_question_keeps_the_record_of_a_started_fix_of_the_tests(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    store = _started_test_round_fix(row)
    row.question(1, _raiser("write"), _round_line(1))

    assert row.run(fix_unfinished=True) == RowOutcome("park")
    assert row.restores() == []
    assert store.read() == _TEST_ROUND_FIX


# --- the answers ----------------------------------------------------------------------------------


def _plant_answer_tree(row: _Row, number: int, index: str, n: int) -> None:
    """Round `number`'s not-fixable index committed, and its park answered as pair `n`."""
    commit(row.root, [_write(row.root / index, _NOT_FIXABLE)], f"plant {index}")
    row.question(n, _raiser("unfixable_push"), _round_line(number), f"Test fix plan: {index}")
    row.answer(n)


def test_the_answer_arms_writer_prompt_carries_this_rounds_pair_alone(tmp_path: Path) -> None:
    row = _Row(tmp_path, number=2)
    _plant_answer_tree(row, 2, _INDEX_2, 1)
    _plant_answer_tree(row, 1, _INDEX_1, 2)
    row.agent(_WRITER, _QUESTIONS)

    assert row.run() == RowOutcome("park", ())
    assert row.launches() == []
    prompt = row.prompt(_WRITER)
    assert (
        "state/clarifications/feat_x/question_1.md + state/clarifications/feat_x/answer_1.md"
    ) in prompt
    assert "question_2.md" not in prompt
    assert row.questions() == ["question_1.md", "question_2.md", "question_3.md"]


def test_a_round_cap_answer_is_consumed_and_engine_and_task_run_pairs_are_not(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    row.question(1, _raiser("gates"), _round_line(1))
    row.question(2, "Phase G gates")
    row.question(3, "task_run_gates gates (script-driven planning)")
    for n in (1, 2, 3):
        row.answer(n)

    assert row.run() == RowOutcome("handed_off", (1,))
    assert row.ledger() == _TICKED


def test_the_answer_mode_pair_is_consumed_once_the_plans_commit_lands(tmp_path: Path) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    _plant_answer_tree(row, 1, _INDEX_1, 1)
    answered = _NOT_FIXABLE + "\nPark answer consumed: state/clarifications/feat_x/answer_1.md\n"
    returned = {
        "outcome": "returned",
        "fix_plan_file": _INDEX_1,
        "fix_plan_dir": "state/test_fix_plans/feat_x_review_1_round_1/",
        "fixable": 0,
        "not_fixable": 1,
    }
    row.agent(_WRITER, returned, {_INDEX_1: answered})

    assert row.run() == RowOutcome("handed_off", (1,))
    assert git(row.root, "show", f"HEAD:{_INDEX_1}") == answered
    assert row.launches() == _launched(row, "review_1_round_2")
    assert row.ledger() == _TICKED


def test_the_answer_mode_pair_is_kept_when_the_plan_does_not_land(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _plant_answer_tree(row, 1, _INDEX_1, 1)
    row.agent(_WRITER, _QUESTIONS)

    assert row.run() == RowOutcome("park", ())
    assert row.launches() == []
    assert row.questions() == ["question_1.md", "question_2.md"]


# --- the fix loop ---------------------------------------------------------------------------------

_ITEM_1: Final = "state/test_fix_point_reviews/feat_x_review_1_round_1/item_1/"
_ITEM_2: Final = "state/test_fix_point_reviews/feat_x_review_2_round_1/item_1/"
_FIX_SUBJECT: Final = "fix: Finding 1 for feat_x"


def _escalation(node: str, reason: str, unit: str) -> str:
    return f"The G loop escalated at `{node}`, reason `{reason}`, on {unit}."


def _fix_unit(number: int) -> str:
    return f"Finding 1 of gate round 1 of user-review round {number}"


def _blocker_answered(row: _Row, n: int, number: int) -> None:
    """Pair `n`: an answered `implement` blocker on round `number`'s Finding 1 of gate round 1."""
    escalation = _escalation("implement", "blocker", _fix_unit(number))
    row.question(n, _raiser("implement"), _round_line(number), escalation)
    row.answer(n)


def _head_files(row: _Row) -> list[str]:
    return git(row.root, "show", "--name-only", "--format=", "HEAD").split()


def test_the_fix_arm_makes_reviews_and_commits_the_fix_then_runs_the_next_round(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    row.plant_fix_round(_INDEX_1)
    row.fixer()
    row.reviewer(_ITEM_1, 0)

    assert row.run() == RowOutcome("handed_off", ())
    assert _FIX_LINE in row.lines
    assert git(row.root, "log", "-1", "--format=%s") == f"{_FIX_SUBJECT}\n"
    assert _head_files(row) == [_WORK, _INDEX_1, f"{_ITEM_1}review_0.md"]
    assert "1. [x] **Finding 1** — a _(layer: general)_" in git(
        row.root, "show", f"HEAD:{_INDEX_1}"
    )
    assert row.launches() == _launched(row, "review_1_round_2")
    assert row.restores() == []
    assert row.ledger() == _TICKED


def test_a_fixs_implementer_prompt_carries_this_rounds_answer_and_not_an_earlier_rounds(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")], number=2)
    _blocker_answered(row, 1, 2)
    _blocker_answered(row, 2, 1)
    row.plant_fix_round(_INDEX_2)
    row.fixer()
    row.reviewer(_ITEM_2, 0)

    assert row.run() == RowOutcome("handed_off", (1,))
    prompt = row.prompt(_IMPLEMENTER)
    assert f"{_CLARIFICATIONS}/question_1.md" in prompt
    assert "question_2.md" not in prompt
    assert row.launches() == _launched(row, "review_2_round_2")


def test_a_task_run_pair_is_never_read_or_consumed(tmp_path: Path) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    row.question(
        1,
        "task_run_gates implement (script-driven planning)",
        _escalation("implement", "blocker", "Finding 1 of gate round 1"),
    )
    row.answer(1)
    row.plant_fix_round(_INDEX_1)
    row.fixer()
    row.reviewer(_ITEM_1, 0)

    assert row.run() == RowOutcome("handed_off", ())
    assert "question_1.md" not in row.prompt(_IMPLEMENTER)
    assert git(row.root, "log", "-1", "--format=%s") == f"{_FIX_SUBJECT}\n"


def test_an_answered_fix_park_is_kept_until_that_fixs_commit_lands(tmp_path: Path) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    _blocker_answered(row, 1, 1)
    row.plant_fix_round(_INDEX_1)
    row.fixer({"outcome": "blocker", "blocker": "the suite needs a fixture"})

    assert row.run() == RowOutcome("park", ())
    assert row.questions() == ["question_1.md", "question_2.md"]
    assert git(row.root, "log", "-1", "--format=%s") == "plant the fix round\n"

    row.answer(2)
    row.fixer()
    row.reviewer(_ITEM_1, 0)
    assert row.run() == RowOutcome("handed_off", (1, 2))
    assert git(row.root, "log", "-1", "--format=%s") == f"{_FIX_SUBJECT}\n"


def test_an_answered_review_limit_park_restores_and_starts_again_from_resolve(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    row.plant_fix_round(_INDEX_1)
    for n in range(5):
        _write(row.root / f"{_ITEM_1}review_{n}.md", _FAILED_REVIEW.format(n=n))
    row.fixer()
    row.reviewer(_ITEM_1, 5)

    assert row.run() == RowOutcome("park", ())
    assert row.questions() == ["question_1.md"]
    assert not row.dispatched(_IMPLEMENTER)
    assert row.restores() == []

    row.answer(1)
    assert row.run() == RowOutcome("handed_off", (1,))
    assert row.restores() == [str(row.root)]
    assert _FIX_LINE in row.lines
    assert row.dispatched(_IMPLEMENTER)
    assert f"{_ITEM_1}review_5.md" in _head_files(row)


def test_an_answered_commit_park_continues_at_commit(tmp_path: Path) -> None:
    row = _Row(tmp_path, [fake_launcher.pending("pass")])
    row.plant_fix_round(_INDEX_1)
    row.fixer()
    row.reviewer(_ITEM_1, 0)
    _write(row.main / fake_launcher.SCRIPTS_DIR / "refuse_once", "")

    assert row.run() == RowOutcome("park", ())
    assert row.questions() == ["question_1.md"]
    assert git(row.root, "log", "-1", "--format=%s") == "plant the fix round\n"

    row.answer(1)
    row.forget_dispatches()
    assert row.run() == RowOutcome("handed_off", (1,))
    assert _FIX_LINE not in row.lines
    assert not row.dispatched(_IMPLEMENTER)
    assert not row.dispatched(_REVIEWER)
    assert row.restores() == []
    assert _head_files(row) == [_WORK, _INDEX_1, f"{_ITEM_1}review_0.md"]
