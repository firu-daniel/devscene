"""The rule this file exists to enforce: with a `TerminalDrive`, `run_fix_planning_row` stops at the
fix plan's writer and at a round's gates, and a later call with a new drive goes on with what they
returned. An answered pair reaches the writer it is for and is consumed once `HEAD`'s answers record
lists it. A file the user changed is never put back and never committed: one question names it, and
the run goes on once the user committed it. No agent goes out over a review file that was not
screened, after the returns that were owed are taken, and a newer round takes none of them.

The graph is the real `user_review_fix_planning.graph.json` and the plugin the real `plugin/`, both
read only. A run copy, a git repository, and a main checkout are planted under `tmp_path`. The test
plays the session, its agents, the user and the caller that archives the used pairs. The commit
wrapper is a stub that really commits the paths, under the subject, `unit-commit-lib.sh` →
`ucl_artifact` gives the kind. Every expected value is a literal written from the task plan's rules,
the graph, the fix-plan core's prompt blocks and that library.

Deliberately not covered:
- The setup row, the screening of a changed file and the hand-off: the engine's suite.
- Which files are the user's, case by case: `test_fix_plan_files.py`.
- A headless drive of the row: `test_fix_plan_run.py`.
- Attempts and overloads over a drive: `test_terminal_drive.py`.
"""

import asyncio
import hashlib
import json
import os
import shlex
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.fix_plan_run import run_fix_planning_row
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_exits import StopKind
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import AgentsNeeded, TerminalDrive
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from drive_scripts import drive_record, plant_drive_scripts
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_SCRIPTS: Final = _ROOT / "cli" / "templates" / "scripts"
_GRAPH: Final = _SCRIPTS / "flows" / "user_review_fix_planning.graph.json"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_FINDING: Final = "state/user_reviews/feat_x_fix_plan/finding_1.md"
_NOTE: Final = "state/plan_revisions/feat_x/fix_plan_1_revision_{n}.md"
_ANSWERS: Final = "state/plan_revisions/feat_x/fix_plan_1_answers.md"
_LESSONS: Final = "state/lessons.md"
_PAIRS: Final = "state/clarifications/feat_x"
_WALK: Final = "state/.flow_walker_state/user_review_fix_planning/feat_x.json"
_RECORD: Final = "state/.flow_walker_state/terminal_runs/feat_x.json"
_WRITER: Final = "fix_plan_writer"
_PARITY: Final = "business_parity_review"
_ARCHITECTURE: Final = "architecture_review"
_FOLDERS: Final = {
    _PARITY: "state/business_parity_user_review_reviews/feat_x/user_review_1",
    _ARCHITECTURE: "state/architecture_user_review_reviews/feat_x/user_review_1",
}
_WRITE_PROMPT: Final = (
    "Write the user-review fix plan. Branch: feat_x. "
    "User review: state/user_reviews/feat_x_review.md. "
    "Output: state/user_reviews/feat_x_fix_plan.md."
)
_PLANT: Final = "chore: Plant"
_LESSONS_COMMIT: Final = "chore: Record lessons for feat_x"
_DRAFT: Final = "chore: Fix plan 1 round {k} partial for feat_x"
_ROUND: Final = "chore: Fix plan 1 round {k} for feat_x"
_PLAN: Final = "chore: Add user-review fix plan for feat_x"
_IGNORED: Final = (
    "state/.flow_walker_state/\nstate/scratch/\nstate/.dispatch_counter*\nstate/clarifications/\n"
)
_ASKED: Final = (
    "# The fix plan's writer would discard your uncommitted changes\n"
    "\n"
    "Raised by: user_review_fix_planning commit_lessons (script-driven planning)\n"
    "\n"
    "Fix plan: state/user_reviews/feat_x_fix_plan.md\n"
    "\n"
    "The fix plan's writer starts from the last commit, and that would discard your uncommitted "
    "changes in these files:\n"
    "\n"
    "- `{path}`\n"
    "\n"
    "No writer was started, and the files are as you left them.\n"
    "\n"
    "## Q1 — Are your changes in these files committed?\n"
    "\n"
    "Commit them, then answer. A file that no commit holds yet can be moved away instead. Fix "
    "planning looks at the files again before it goes on.\n"
)

# Called as `--repo <copy> --artifact <kind> [<flag> <value>]…`.
_WRAPPER: Final = (
    "#!/usr/bin/env bash\n"
    f". {shlex.quote(str(_SCRIPTS / 'lib' / 'unit-commit-lib.sh'))}\n"
    'repo="$2"; kind="$4"; shift 4\n'
    'round=""; iteration=""; flip=""; push=no\n'
    'while [ "$#" -gt 0 ]; do\n'
    '  case "$1" in\n'
    "    --push) push=yes; shift; continue ;;\n"
    "    --hold-workflows) shift; continue ;;\n"
    '    --round) round="$2" ;;\n'
    '    --iteration) iteration="$2" ;;\n'
    '    --flip) flip="$2" ;;\n'
    '    *) echo "error: unexpected argument $1"; exit 1 ;;\n'
    "  esac\n"
    "  shift 2\n"
    "done\n"
    'cd "$repo" || exit 1\n'
    'ucl_artifact "$kind" state feat_x "$round" "$iteration" "" || exit 1\n'
    'paths=("${UCL_PATHS[@]}"); flipped=none\n'
    'if [ -n "$flip" ]; then\n'
    f'  sed "s/^- \\[ \\] $flip\\./- [x] $flip./" {_LEDGER} >ledger.tmp\n'
    f"  mv ledger.tmp {_LEDGER}\n"
    f'  flipped="$(grep -m 1 "^- \\[x\\] $flip\\." {_LEDGER})"; paths+=({_LEDGER})\n'
    "fi\n"
    'for path in "${paths[@]}"; do\n'
    '  if [ -e "$path" ] || [ -n "$(git ls-files -- "$path")" ]; then git add -A -- "$path"; fi\n'
    "done\n"
    'if git diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi\n'
    'git -c user.name=r -c user.email=r@r commit -q -m "$UCL_SUBJECT" >&2 || exit 1\n'
    'printf \'commit_sha: %s\\nsubject: %s\\n\' "$(git rev-parse HEAD)" "$UCL_SUBJECT"\n'
    "printf 'files_committed: 1\\nplan_flipped: none\\n'\n"
    'printf \'ledger_flipped: %s\\npushed: %s\\n\' "$flipped" "$push"\n'
)


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Run:
    """A run copy on `feat_x` whose first review file is screened, and its main checkout. Each call
    builds a new drive, as a process would, archives the pairs it used, and forgets the hand-out
    once the walk ended."""

    def __init__(self, home: Path, *, parity: bool = False) -> None:
        self._home = home
        self.main = home / "main"
        self.copy = home / "copy"
        self.records = home / "records"
        self.narrated: list[str] = []
        (home / "scratch").mkdir()
        config = json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": parity},
            }
        )
        plant_drive_scripts(self.main / "bin", self.records, branch="feat_x")
        (self.main / "devscene.config.json").write_text(config, encoding="utf-8")
        wrapper = self.main / "bin" / "commit-on-branch.sh"
        wrapper.write_text(_WRAPPER, encoding="utf-8")
        wrapper.chmod(0o755)
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "feat_x")
        self.write(".gitignore", _IGNORED)
        self.write("devscene.config.json", config)
        self.write(_REVIEW, "1. The button is off centre\n")
        self.write(_LESSONS, "# Lessons\n")
        self.opens_round(1, _REVIEW)
        self.commit(".gitignore", "devscene.config.json", _REVIEW, _LESSONS, _LEDGER)
        self.drive = self._new_drive()

    # --- the run copy ---------------------------------------------------------------------------

    def write(self, rel: str, text: str) -> None:
        path = self.copy / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, rel: str) -> str:
        return (self.copy / rel).read_text(encoding="utf-8")

    def commit(self, *rels: str) -> None:
        commit(self.copy, [self.copy / rel for rel in rels], _PLANT)

    def head(self, rel: str) -> str:
        return git(self.copy, "show", f"HEAD:{rel}")

    def subjects(self) -> list[str]:
        """The subject of every commit after the planted one, the first made first."""
        return git(self.copy, "log", "--reverse", "--format=%s").splitlines()[1:]

    def opens_round(self, number: int, *screened: str) -> None:
        self.write(
            _LEDGER,
            f"# Flow progress — feat_x   (engine: user_review, round {number})\n\n"
            "## Fix planning\n"
            "- [x] R0. Untrusted input screened\n"
            "- [ ] R1. Fix plan written & converged\n"
            "- [ ] R2. Fix plan + source review committed\n",
        )
        self.screens(*screened)

    def screens(self, *rels: str) -> None:
        lines = "".join(
            f"  - screened: {rel} sha256="
            f"{hashlib.sha256((self.copy / rel).read_bytes()).hexdigest()}\n"
            for rel in rels
        )
        self.write(_LEDGER, self.read(_LEDGER) + lines)

    # --- the session ----------------------------------------------------------------------------

    def _new_drive(self) -> TerminalDrive:
        return TerminalDrive(self.copy, "state", "feat_x", narrate=self.narrated.append)

    def call(self) -> RowOutcome | dict[str, str]:
        """The outcome, or the prompt of each agent that goes out, by node."""
        self.drive = self._new_drive()
        request = RowRequest(
            branch="feat_x",
            worktree=self.copy,
            main_repo=self.main,
            state_dir="state",
            graph=load_graph_file(_GRAPH),
            log_path=self._home / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.drive.narrate,
            environ={"PATH": os.environ.get("PATH", "")},
            plugin_dir=_ROOT / "plugin",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            venv=None,
            scratch=self._home / "scratch",
            terminal=self.drive,
        )
        try:
            outcome = asyncio.run(run_fix_planning_row(request))
        except AgentsNeeded:
            self._archive(self.drive.consumed())
            return {agent.node: agent.prompt for agent in self.drive.pending()}
        except PromptEdited:
            self._archive(self.drive.consumed())
            self._forget()
            raise
        self._archive(outcome.consumed)
        self._forget()
        return outcome

    def _forget(self) -> None:
        TerminalRecordStore(self.copy, "state", "feat_x").clear()

    def _archive(self, used: tuple[int, ...]) -> None:
        folder = self.copy / _PAIRS
        for number in used:
            (folder / "answered").mkdir(exist_ok=True)
            for name in (f"question_{number}.md", f"answer_{number}.md"):
                (folder / name).rename(folder / "answered" / name)

    def asks_for(self, *nodes: str) -> dict[str, str]:
        answer = self.call()
        assert isinstance(answer, dict), (answer, self.narrated)
        assert list(answer) == list(nodes)
        return answer

    def ends(self, kind: StopKind, consumed: tuple[int, ...] = ()) -> None:
        assert self.call() == RowOutcome(kind, consumed)

    def question(self, number: int) -> str:
        return self.read(f"{_PAIRS}/question_{number}.md")

    def answers(self, number: int, text: str = "Done.\n") -> None:
        self.write(f"{_PAIRS}/answer_{number}.md", text)

    def questions(self) -> list[str]:
        """The questions no caller archived yet."""
        return sorted(path.name for path in (self.copy / _PAIRS).glob("question_*.md"))

    def row_state(self) -> dict[str, object]:
        state = json.loads(self.read(_RECORD))["row_state"]
        assert isinstance(state, dict)
        return state

    # --- its agents -----------------------------------------------------------------------------

    def returns(self, node: str, document: dict[str, object]) -> None:
        self.write(f"state/scratch/flow-walker-feat_x/{node}.md", return_block(document))

    def writer_returns(
        self, text: str = "# Fix plan\n", *, revision: int | None = None, must_fix: int = 2
    ) -> None:
        self.write(_INDEX, text)
        self.write(_FINDING, "### 1. The button\n")
        if revision is not None:
            self.write(_NOTE.format(n=revision), "note\n")
        self.returns(
            _WRITER,
            {
                "outcome": "returned",
                "fix_plan_file": _INDEX,
                "fix_plan_dir": "state/user_reviews/feat_x_fix_plan/",
                "valid_must_fix": must_fix,
                "valid_should_fix": 0,
                "valid_nice_to_have": 0,
                "invalid": 1,
            },
        )

    def gate_returns(self, node: str, n: int = 0, *, fails: bool = False) -> str:
        """The gate's round file, full path, as its return names it."""
        rel = f"{_FOLDERS[node]}/review_{n}.md"
        self.write(rel, FAIL_BODY if fails else PASS_BODY)
        path = str(self.copy / rel)
        document: dict[str, object] = {"outcome": "PASS", "findings_file": path}
        if fails:
            document = {"outcome": "FAIL", "findings_file": path, "must_fix_count": 1}
        self.returns(node, document)
        return path

    def at_the_gates(self, *gates: str) -> dict[str, str]:
        self.asks_for(_WRITER)
        self.writer_returns()
        return self.asks_for(*(gates or (_ARCHITECTURE,)))


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


def _revise_prompt(files: str, n: int) -> str:
    return (
        f"Revise the fix plan at {_INDEX} per review findings: {files}.\n"
        f"Revision note: {_NOTE.format(n=n)}"
    )


# --- a round, step by step ------------------------------------------------------------------------


def test_the_writer_then_the_gates_then_the_finished_plan(run: _Run) -> None:
    assert run.asks_for(_WRITER) == {_WRITER: _WRITE_PROMPT}
    assert drive_record(run.records) == [f"push-branch.sh --hold-workflows {run.copy}"]
    run.writer_returns()
    prompt = run.asks_for(_ARCHITECTURE)[_ARCHITECTURE]
    assert f"findings_folder: {_FOLDERS[_ARCHITECTURE]}/\niteration: 0\n" in prompt
    assert run.subjects() == [_DRAFT.format(k=0)]
    assert run.head(_INDEX) == "# Fix plan\n"

    run.gate_returns(_ARCHITECTURE)
    run.ends("handed_off")
    assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0), _PLAN]
    ledger = run.head(_LEDGER)
    assert "- [x] R1." in ledger
    assert "- [x] R2." in ledger
    assert run.read("state/.dispatch_counter") == "2\n"
    # The writer answered two calls ago.
    assert "valid_must_fix: 2" in run.narrated
    assert run.questions() == []


def test_with_parity_on_both_gates_go_out_together(tmp_path: Path) -> None:
    run = _Run(tmp_path, parity=True)
    run.at_the_gates(_PARITY, _ARCHITECTURE)
    run.gate_returns(_PARITY)
    run.gate_returns(_ARCHITECTURE)
    run.ends("handed_off")
    assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0), _PLAN]
    assert run.read("state/.dispatch_counter") == "3\n"


def test_a_gate_whose_round_file_is_refused_goes_out_again_alone(tmp_path: Path) -> None:
    run = _Run(tmp_path, parity=True)
    prompts = run.at_the_gates(_PARITY, _ARCHITECTURE)
    run.gate_returns(_PARITY)
    run.gate_returns(_ARCHITECTURE)
    run.write(f"{_FOLDERS[_ARCHITECTURE]}/review_0.md", "no verdict here\n")
    assert run.asks_for(_ARCHITECTURE) == {_ARCHITECTURE: prompts[_ARCHITECTURE]}
    assert run.subjects() == [_DRAFT.format(k=0)]
    run.gate_returns(_ARCHITECTURE)
    run.ends("handed_off")
    assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0), _PLAN]


def test_a_failed_round_is_committed_and_the_plan_revised(tmp_path: Path) -> None:
    run = _Run(tmp_path, parity=True)
    run.at_the_gates(_PARITY, _ARCHITECTURE)
    files = [run.gate_returns(_PARITY), run.gate_returns(_ARCHITECTURE, fails=True)]
    assert run.asks_for(_WRITER) == {_WRITER: _revise_prompt(", ".join(files), 1)}
    assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0)]

    run.writer_returns("# Revised\n", revision=1, must_fix=5)
    prompts = run.asks_for(_PARITY, _ARCHITECTURE)
    assert all("\niteration: 1\n" in prompt for prompt in prompts.values())
    run.gate_returns(_PARITY, 1)
    run.gate_returns(_ARCHITECTURE, 1)
    run.ends("handed_off")
    assert run.subjects() == [
        _DRAFT.format(k=0),
        _ROUND.format(k=0),
        _DRAFT.format(k=1),
        _ROUND.format(k=1),
        _PLAN,
    ]
    assert run.head(_INDEX) == "# Revised\n"
    assert "valid_must_fix: 5" in run.narrated


def test_a_plan_with_no_findings_is_reviewed_and_committed(run: _Run) -> None:
    run.asks_for(_WRITER)
    run.writer_returns("# No findings\n", must_fix=0)
    run.asks_for(_ARCHITECTURE)
    run.gate_returns(_ARCHITECTURE)
    run.ends("handed_off")
    assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0), _PLAN]
    assert "valid_must_fix: 0" in run.narrated


def test_a_writer_that_wrote_no_plan_goes_out_again_from_the_last_commit(run: _Run) -> None:
    run.asks_for(_WRITER)
    run.writer_returns()
    run.write(_LESSONS, "# Lessons\nthe writer's\n")
    (run.copy / _INDEX).unlink()
    assert run.asks_for(_WRITER) == {_WRITER: _WRITE_PROMPT}
    assert run.read(_LESSONS) == "# Lessons\n"
    assert not (run.copy / _FINDING).exists()
    assert run.subjects() == []


# --- questions and answers ------------------------------------------------------------------------


def test_the_writers_next_prompt_carries_the_answer_to_its_question(run: _Run) -> None:
    run.asks_for(_WRITER)
    run.returns(_WRITER, {"outcome": "questions", "questions": ["Which screen?"]})
    run.ends("park")
    assert "## Q1 — Which screen?\n" in run.question(1)

    run.answers(1, "The start screen.\n")
    prompt = run.asks_for(_WRITER)[_WRITER]
    assert prompt.startswith(_WRITE_PROMPT)
    assert "\nThe start screen.\n" in prompt
    assert run.row_state()["appended"] == [1]
    assert run.questions() == ["question_1.md"]

    run.writer_returns()
    run.asks_for(_ARCHITECTURE)
    # The draft that carries the answer is committed.
    assert run.drive.consumed() == (1,)
    assert run.head(_ANSWERS).endswith("- round 0: question_1.md\n")
    run.gate_returns(_ARCHITECTURE)
    run.ends("handed_off")
    assert run.head(_ANSWERS).count("question_1.md") == 1


def test_an_answered_round_limit_goes_on_with_a_revision_by_the_answer(run: _Run) -> None:
    run.at_the_gates()
    for n in range(1, 5):
        run.gate_returns(_ARCHITECTURE, n - 1, fails=True)
        run.asks_for(_WRITER)
        run.writer_returns(f"# Revision {n}\n", revision=n)
        run.asks_for(_ARCHITECTURE)
    run.gate_returns(_ARCHITECTURE, 4, fails=True)
    run.ends("park")
    assert "\n5 review rounds of the fix plan " in run.question(1)
    assert run.subjects()[-1] == _ROUND.format(k=4)

    run.answers(1, "Drop the second finding.\n")
    prompt = run.asks_for(_WRITER)[_WRITER]
    assert prompt.startswith(
        f"Revise the fix plan at {_INDEX} per user feedback: the answered questions below.\n"
        f"Revision note: {_NOTE.format(n=5)}\n"
    )
    assert "\nDrop the second finding.\n" in prompt
    run.writer_returns("# Revision 5\n", revision=5)
    run.asks_for(_ARCHITECTURE)
    assert run.drive.consumed() == (1,)
    run.gate_returns(_ARCHITECTURE, 5)
    run.ends("handed_off")


# --- the user's files -----------------------------------------------------------------------------


def test_the_users_line_in_the_lessons_is_asked_about_before_the_writer_goes_out(
    run: _Run,
) -> None:
    run.write(_LESSONS, "# Lessons\nmine\n")
    run.ends("park")
    assert run.question(1) == _ASKED.format(path=_LESSONS)
    # Unanswered, nothing runs and nothing is asked again.
    run.ends("park")
    assert run.questions() == ["question_1.md"]

    # Answered with the line still there, the files are looked at again.
    run.answers(1)
    run.ends("park", (1,))
    assert run.question(2) == _ASKED.format(path=_LESSONS)
    assert run.read(_LESSONS) == "# Lessons\nmine\n"

    run.commit(_LESSONS)
    run.answers(2)
    # No answer of this question is a ruling for the writer.
    assert run.asks_for(_WRITER) == {_WRITER: _WRITE_PROMPT}
    assert run.drive.consumed() == (2,)
    run.write(_LESSONS, "# Lessons\nmine\nthe writer's\n")
    run.writer_returns()
    run.asks_for(_ARCHITECTURE)
    assert run.subjects() == [_PLANT, _LESSONS_COMMIT, _DRAFT.format(k=0)]
    assert run.head(_LESSONS) == "# Lessons\nmine\nthe writer's\n"


def test_the_users_line_made_while_a_failing_gate_is_out_is_asked_about_once(run: _Run) -> None:
    run.at_the_gates()
    run.write(_LESSONS, "# Lessons\nmine\n")
    file = run.gate_returns(_ARCHITECTURE, fails=True)
    run.ends("park")
    assert run.question(1) == _ASKED.format(path=_LESSONS)
    assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0)]
    assert run.read(_LESSONS) == "# Lessons\nmine\n"

    run.commit(_LESSONS)
    run.answers(1)
    assert run.asks_for(_WRITER) == {_WRITER: _revise_prompt(file, 1)}
    assert run.drive.consumed() == (1,)
    assert run.questions() == []


def test_a_plan_the_user_edited_is_asked_about_before_a_start_at_the_round(run: _Run) -> None:
    run.write(_INDEX, "# Fix plan\n")
    run.commit(_INDEX)
    run.write(_INDEX, "# Fix plan, edited by hand\n")
    run.ends("park")
    assert run.question(1) == _ASKED.format(path=_INDEX)
    assert run.read(_INDEX) == "# Fix plan, edited by hand\n"

    run.commit(_INDEX)
    run.answers(1)
    run.asks_for(_ARCHITECTURE)
    assert run.head(_INDEX) == "# Fix plan, edited by hand\n"


def test_a_stop_commits_no_file_of_the_users(run: _Run) -> None:
    run.at_the_gates()
    run.write(_INDEX, "# Fix plan, edited by hand\n")
    run.gate_returns(_ARCHITECTURE)
    run.write("state/STOP", "")
    run.ends("stop")
    assert run.subjects() == [_DRAFT.format(k=0)]
    assert run.head(_INDEX) == "# Fix plan\n"
    assert run.read(_INDEX) == "# Fix plan, edited by hand\n"

    # The gate's return was taken, so the round is asked about with no agent handed out again.
    (run.copy / "state" / "STOP").unlink()
    run.ends("park")
    assert f"files this run would commit: {_INDEX}. " in run.question(1)
    run.commit(_INDEX)
    run.answers(1)
    run.ends("handed_off", (1,))


# --- the review files -----------------------------------------------------------------------------


@pytest.mark.parametrize("fails", [False, True], ids=["passed", "failed"])
def test_a_review_file_edited_while_the_gates_are_out_hands_no_agent_out(
    run: _Run, fails: bool
) -> None:
    run.at_the_gates()
    file = run.gate_returns(_ARCHITECTURE, fails=fails)
    run.write(_REVIEW, "1. The button is off centre, edited\n")
    with pytest.raises(PromptEdited) as raised:
        run.call()
    assert str(raised.value) == f"the review file {_REVIEW} was not screened as it is now"
    assert run.drive.pending() == ()
    assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0)]

    # Screened again, the walk goes on where it stood and repeats nothing.
    run.screens(_REVIEW)
    if fails:
        assert run.asks_for(_WRITER) == {_WRITER: _revise_prompt(file, 1)}
        assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0)]
    else:
        run.ends("handed_off")
        assert run.subjects() == [_DRAFT.format(k=0), _ROUND.format(k=0), _PLAN]


def test_a_newer_review_file_leaves_the_older_rounds_return_untaken(run: _Run) -> None:
    run.asks_for(_WRITER)
    run.writer_returns()
    run.write(_REVIEW_2, "1. The colour is wrong\n")
    with pytest.raises(PromptEdited) as raised:
        run.call()
    assert str(raised.value) == (
        f"the review file {_REVIEW_2} is of a round the ledger was not written for"
    )
    assert run.drive.pending() == ()
    assert run.subjects() == []

    # A line added now is the user's, though the older round's writer never answered.
    (run.copy / _WALK).unlink()
    run.opens_round(2, _REVIEW, _REVIEW_2)
    run.write(_LESSONS, "# Lessons\nmine\n")
    run.ends("park")
    assert f"- `{_LESSONS}`\n" in run.question(1)
    assert run.read(_LESSONS) == "# Lessons\nmine\n"


# --- a state that does not decode -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("state", "cause"),
    [
        ({"returns": {}}, "its keys are not the row's"),
        ({"returns": {_WRITER: 1}, "appended": []}, "returns is not an object of objects"),
        ({"returns": {}, "appended": None}, "appended is not a list of numbers"),
        ({"returns": {}, "appended": [True]}, "appended is not a list of numbers"),
    ],
)
def test_a_state_that_does_not_decode_is_refused_naming_the_flow(
    run: _Run, state: dict[str, object], cause: str
) -> None:
    run.asks_for(_WRITER)
    run.write(_RECORD, json.dumps({**json.loads(run.read(_RECORD)), "row_state": state}))
    run.writer_returns()
    with pytest.raises(ValueError) as raised:
        run.call()
    assert str(raised.value) == (
        f"the terminal record's state of 'user_review_fix_planning' does not decode: {cause}"
    )
