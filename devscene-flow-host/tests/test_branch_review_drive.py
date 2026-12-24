"""The rule this file exists to enforce: `host/engine_run.py` → `run_engine` drives the
`task_branch_review` row end to end along each route the branch review settled, and on a `park`
holds a review-question pair still pending for the row's index.

- A meta `PASS`, whether its saved file carries advisory findings or none: `branch-reviewer` is
  dispatched once, `commit_review` commits the index, its findings folder and the meta-reviewer's
  `review_0.md` as it wrote it, with `Bg` ticked, `meta_flip` ticks `Bm`, the index's one finding
  lands in one `review_item` commit, `close` ticks `C`, and the drive hands off `done`.
- A branch review that found nothing: `returned` over an index with no entry is still
  meta-reviewed, the index and the meta file are committed with `Bg` ticked, no implementer runs,
  `Bm` and `C` tick, and the drive hands off `done`.
- A meta `FAIL`: `revise` is dispatched naming the meta findings file repo-relative, the second
  meta-review writes `review_1.md`, and the drive reaches the same hand-off.
- A question park: a return with questions commits the index with `Bg` still `[ ]`, pushes, and
  parks `Phase B review questions` naming the index; once answered, the next drive enters at
  `answer`, whose prompt ends ` Park answer: <q> + <a>.`, reaches the hand-off and consumes the
  pair. A drive that delivers the answer and then parks at `meta` before the review commit lands
  holds the pair.
- An untracked index planted before the first drive is removed before `generate`; a committed one
  is kept, and one a killed drive modified is put back to its committed text, its findings folder
  with it.

The graphs are `cli/templates/scripts/flows/task_setup.graph.json` and
`task_branch_review.graph.json`, read-only, and the `table` holds the branch review `Phase` alone.
The configuration, the ledger and the clarification pairs are planted under `tmp_path`, in a git
repository on the run branch (`drive_scripts.py` → `plant_run_branch`), the ledger recording
`drive_scripts.py` → `run_digest` of the two graphs. Every node session is
`fake_planning_agent.py`; the push and restore scripts are `drive_scripts.py`'s fakes. The commit
wrapper is a bash shim over `_COMMIT`, which logs its argv and commits as the real wrapper's
return block states. Every expected value is a literal written from the task plan's routes,
`loop_templates/` and the core's B.2 block, never taken from the code under test.

Deliberately not covered:
- The phase table's own branch review row and its narration prefix: `tests/test_engine_run.py`
  and `host/phases.py` → `PHASE_TABLES`; this suite narrates `[review-drive] `.
- The cap on meta-review iterations, and a held or failed push: `tests/test_loop_run.py` and
  `tests/test_loop_exits.py`.
"""

import asyncio
import json
import os
import shlex
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.loop_rows import BRANCH_REVIEW_FLOW
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.phases import SETUP_TABLES, Phase, table_graph_files
from drive_scripts import (
    CLEAN_REVIEW_INDEX,
    plant_drive_scripts,
    plant_run_branch,
    run_digest,
)
from fake_planning_agent import plant as plant_agent
from fake_planning_agent import read_calls
from round_fixtures import git

_ROOT: Final = Path(__file__).resolve().parents[2]
_FLOWS: Final = _ROOT / "cli" / "templates" / "scripts" / "flows"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_SETUP_FLOW: Final = "task_setup"
_BRANCH: Final = "feat_x"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_INDEX: Final = "state/code_reviews/feat_x_code_review.md"
_FINDINGS_DIR: Final = "state/code_reviews/feat_x_code_review/"
_FINDING: Final = "state/code_reviews/feat_x_code_review/finding_1.md"
_META_DIR: Final = "state/review_plan_reviews/feat_x/"
_META_FILE: Final = "state/review_plan_reviews/feat_x/review_0.md"
_PHASE: Final = Phase(BRANCH_REVIEW_FLOW, ("Bg", "Bm", "C"), "[review-drive] ")
_TABLE: Final = (_PHASE,)
_LEDGER_TEXT: Final = (
    "# Flow progress — feat_x\n"
    "\n"
    "## Run mode\n"
    "- skipped: none\n"
    "- graph-hash: {digest}\n"
    "\n"
    "## Planning\n"
    "- [x] P0. Untrusted input screened\n"
    "- [x] P1. Task plan converged\n"
    "- [x] P2. UI-test plan converged\n"
    "- [x] P3. Planning committed\n"
    "\n"
    "## Implementation\n"
    "- [x] A. Units implemented\n"
    "- [-] A1.5g. Branch parity review resolved\n"
    "- [-] A1.5f. Parity findings fixed\n"
    "- [x] A2g. Branch architecture review resolved\n"
    "- [x] A2f. Architecture findings fixed\n"
    "- [ ] Bg. Branch review generated & committed\n"
    "- [ ] Bm. Review-plan meta-review PASS (B.2)\n"
    "- [ ] C. Code-review findings fixed\n"
    "- [x] C2g. Skeptic review resolved\n"
)
_INDEX_TEXT: Final = (
    "# Code review\n"
    "\n"
    "### 1. f1\n"
    "\n"
    "## Phase 2 Readiness — Ordered Fix List\n"
    "\n"
    "1. [ ] **Finding 1** — f1 _(layer: general)_\n"
)
_WRITTEN_RETURN: Final[dict[str, object]] = {
    "outcome": "returned",
    "index_path": _INDEX,
    "findings_dir": _FINDINGS_DIR,
    "finding_count": 1,
}
_WRITTEN: Final[dict[str, object]] = {
    "return": _WRITTEN_RETURN,
    "writes": {_INDEX: _INDEX_TEXT, _FINDING: "### Finding 1 — f1\n"},
}
_FOUND_NOTHING: Final[dict[str, object]] = {
    "return": {**_WRITTEN_RETURN, "finding_count": 0},
    "writes": {_INDEX: CLEAN_REVIEW_INDEX},
}
_REVISED: Final[dict[str, object]] = {"return": _WRITTEN_RETURN}
_QUESTION: Final = "Which layer owns f1?\n\nThe finding spans two layers."
_ASKED: Final[dict[str, object]] = {
    "return": {**_WRITTEN_RETURN, "questions": [_QUESTION]},
    "writes": {_INDEX: _INDEX_TEXT, _FINDING: "### Finding 1 — f1\n"},
}
_PASS: Final[dict[str, object]] = {"return": {"outcome": "PASS"}}
_ADVISORY_META: Final = (
    "verdict: PASS\n"
    "\n"
    "## Should Fix\n"
    "1. **Finding 1 names no test**\n"
    "\n"
    "## Nice to Have\n"
    "1. **Finding 1 could quote its site**\n"
)
_EMPTY_META: Final = "verdict: PASS\n\nNo findings.\n"
_FAIL: Final[dict[str, object]] = {"return": {"outcome": "FAIL", "must_fix_count": 1}}
_IMPLEMENTED: Final[dict[str, object]] = {"return": {"outcome": "implemented"}}
_GENERATE_BLOCKER: Final[dict[str, object]] = {
    "return": {"outcome": "blocker", "blocker": "story index unreadable"}
}
_SUBJECT_TAIL: Final = ["chore: Add flow-progress ledger for feat_x", "fixture: run branch"]
_RESOLVED: Final = "[run-drive] phase task_branch_review: resolved"
_HANDOFF: Final = "[run-drive] hand-off: next done"
_PARKED: Final = "[review-drive] PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_LOOP_PASSED: Final = "[review-drive] C: the code review passed with no findings; nothing to fix"
_RESTORED: Final = (
    "[review-drive] C: restored state/code_reviews/feat_x_code_review.md and its findings folder "
    "to their committed state, before the code review's dispatch"
)
_GENERATE_HEARTBEAT: Final = "[review-drive] [B · review-plan · iter 0] → branch-reviewer"
_REVISE_PROMPT: Final = (
    "Adjust the code-review index at state/code_reviews/feat_x_code_review.md and the "
    "per-finding files in state/code_reviews/feat_x_code_review/ per findings at "
    "state/review_plan_reviews/feat_x/review_0.md."
)
_ANSWER_PROMPT: Final = (
    "Adjust the code-review index at state/code_reviews/feat_x_code_review.md and the "
    "per-finding files in state/code_reviews/feat_x_code_review/ per the answers to your "
    "questions. Park answer: state/clarifications/feat_x/question_1.md + "
    "state/clarifications/feat_x/answer_1.md."
)
_PARK_TEXT: Final = (
    "# Phase B review questions\n"
    "\n"
    "Raised by: task_branch_review questions_push (script-driven planning)\n"
    "\n"
    "Review park: state/code_reviews/feat_x_code_review.md\n"
    "\n"
    "## Q1 — Which layer owns f1?\n"
    "\n"
    "The finding spans two layers.\n"
    "\n"
)
# Logs its argv to `calls.log` beside itself and commits in `--repo` as `commit-on-branch.sh` →
# **THE RETURN** states. `--unit review_plan_file` ticks any `--flip` ledger entry and commits the
# ledger, `--plan`, its findings folder and `--extra`; `--unit review_item` ticks the `--id` entry
# in `--plan` and commits it; `--artifact` commits the ledger. Nothing staged is exit 3.
_COMMIT: Final = """\
import os
import subprocess
import sys
from pathlib import Path

LEDGER = "state/flow_progress/feat_x_progress.md"
args = sys.argv[1:]
with (Path(__file__).resolve().parent / "calls.log").open("a", encoding="utf-8") as log:
    log.write(" ".join(args) + "\\n")


def value(flag):
    return args[args.index(flag) + 1] if flag in args else None


repo = Path(value("--repo"))
env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def git(*words):
    identity = ["-c", "user.name=r", "-c", "user.email=r@r", "-c", "commit.gpgsign=false"]
    return subprocess.run(
        ["git", "-C", str(repo), *identity, *words],
        env=env, check=True, capture_output=True, text=True,
    ).stdout


def tick(relative, old, new):
    path = repo / relative
    lines = path.read_text(encoding="utf-8").split("\\n")
    for k, line in enumerate(lines):
        if old in line:
            lines[k] = line.replace(old, new, 1)
            path.write_text("\\n".join(lines), encoding="utf-8")
            return lines[k]
    return "none"


def commit(paths, subject, plan_flipped, ledger_flipped):
    git("add", "--", *[p for p in paths if (repo / p).exists()])
    staged = git("diff", "--cached", "--name-only").splitlines()
    if not staged:
        sys.exit(3)
    git("commit", "-q", "-m", subject)
    print("commit_sha: " + git("rev-parse", "HEAD").strip())
    print("subject: " + subject)
    print("files_committed: " + str(len(staged)))
    print("plan_flipped: " + plan_flipped)
    print("ledger_flipped: " + ledger_flipped)
    print("pushed: no")


unit = value("--unit")
plan = value("--plan")
if unit == "review_plan_file":
    flip = value("--flip")
    flipped = tick(LEDGER, f"- [ ] {flip}.", f"- [x] {flip}.") if flip else "none"
    paths = [LEDGER, plan, plan.removesuffix(".md")]
    if value("--extra"):
        paths.append(value("--extra"))
    commit(paths, "chore: add code review for feat_x", "none", flipped)
elif unit == "review_item":
    unit_id = value("--id")
    flipped = tick(plan, f"[ ] **Finding {unit_id}** — ", f"[x] **Finding {unit_id}** — ")
    title = flipped.split("** — ", 1)[1].split(" _(layer:", 1)[0]
    commit([plan], f"fix: Code review finding {unit_id} — {title}", flipped, "none")
else:
    kind = value("--artifact")
    subjects = {
        "ledger": "chore: Add flow-progress ledger for feat_x",
        "ledger-flip": f"chore: Flow progress {value('--entry')} for feat_x",
        "graph-hash": "chore: Record graph hash for feat_x",
    }
    if kind not in subjects:
        sys.exit(1)
    commit([LEDGER], subjects[kind], "none", "none")
"""


def _plant(tmp_path: Path) -> Path:
    """Parity off and QA on, one `general` layer, and the ledger recording the two graphs'
    digest, so the graph-change gate is `unchanged`."""
    root = tmp_path / "repo"
    root.mkdir()
    (root / "devscene.config.json").write_text(
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"parity": False, "qa": True},
                "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
            }
        ),
        encoding="utf-8",
    )
    ledger = root / _LEDGER
    ledger.parent.mkdir(parents=True)
    digest = run_digest(_FLOWS, (_SETUP_FLOW, BRANCH_REVIEW_FLOW))
    ledger.write_text(_LEDGER_TEXT.format(digest=digest), encoding="utf-8")
    bin_dir = root / "bin"
    bin_dir.mkdir()
    (bin_dir / "fake_commit.py").write_text(_COMMIT, encoding="utf-8")
    wrapper = bin_dir / "commit-on-branch.sh"
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        f'exec {shlex.quote(sys.executable)} "$(dirname "$0")/fake_commit.py" "$@"\n',
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    plant_drive_scripts(bin_dir, tmp_path / "scripts", branch=_BRANCH)
    plant_run_branch(root, _BRANCH)
    return root


def _agents(tmp_path: Path, returns: dict[str, list[dict[str, object]]]) -> tuple[str, ...]:
    agent_dir = tmp_path / "agent"
    agent_dir.mkdir()
    return plant_agent(agent_dir, {"calls_log": str(agent_dir / "calls.jsonl"), "returns": returns})


def _calls(tmp_path: Path) -> list[dict[str, object]]:
    return read_calls(tmp_path / "agent" / "calls.jsonl")


def _agents_called(tmp_path: Path) -> list[object]:
    return [call["agent"] for call in _calls(tmp_path)]


def _prompts(tmp_path: Path, agent: str) -> list[str]:
    return [str(call["prompt"]) for call in _calls(tmp_path) if call["agent"] == agent]


def _narrator(log: list[str]) -> Callable[[str], Callable[[str], None]]:
    def narrator(prefix: str) -> Callable[[str], None]:
        return lambda line: log.append(prefix + line)

    return narrator


def _request(tmp_path: Path, root: Path, log: list[str], command: tuple[str, ...]) -> EngineRequest:
    scratch = tmp_path / "scratch"
    scratch.mkdir(exist_ok=True)
    setup = SETUP_TABLES["task"]
    return EngineRequest(
        branch=_BRANCH,
        worktree=root,
        main_repo=root,
        plugin_dir=_PLUGIN_DIR,
        log_path=tmp_path / "planning.log",
        formatter="true",
        plugin_dir_added=False,
        command=command,
        shared_args=(),
        environ={"PATH": os.environ.get("PATH", "")},
        venv=None,
        scratch=scratch,
        observations=Observations(),
        engine="task",
        table=_TABLE,
        setup=setup,
        graphs={
            flow: load_graph_file(_FLOWS / (flow + ".graph.json"))
            for flow in (_SETUP_FLOW, BRANCH_REVIEW_FLOW)
        },
        graph_files=table_graph_files(_FLOWS, setup + _TABLE),
        narrator=_narrator(log),
    )


def _run(tmp_path: Path, root: Path, log: list[str], command: tuple[str, ...]) -> EngineOutcome:
    return asyncio.run(run_engine(_request(tmp_path, root, log, command)))


def _wrapper_calls(root: Path) -> list[str]:
    log = root / "bin" / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _ledger_lines(root: Path) -> list[str]:
    return (root / _LEDGER).read_text(encoding="utf-8").split("\n")


def _subjects(root: Path) -> list[str]:
    return git(root, "log", "--format=%s").splitlines()


def _setup_calls(root: Path) -> list[str]:
    return [f"--repo {root} --artifact ledger", f"--repo {root} --artifact ledger-flip --entry P0"]


def _review_tail_calls(root: Path) -> list[str]:
    return [
        f"--repo {root} --unit review_plan_file --plan {_INDEX} --extra {_META_DIR} --flip Bg",
        f"--repo {root} --artifact ledger-flip --entry Bm",
        f"--repo {root} --unit review_item --plan {_INDEX} --id 1 --require-work",
        f"--repo {root} --artifact ledger-flip --entry C",
    ]


def _review_tail_subjects() -> list[str]:
    return [
        "chore: Flow progress C for feat_x",
        "fix: Code review finding 1 — f1",
        "chore: Flow progress Bm for feat_x",
        "chore: add code review for feat_x",
    ]


def _assert_ticked(root: Path) -> None:
    ledger = _ledger_lines(root)
    assert "- [x] Bg. Branch review generated & committed" in ledger
    assert "- [x] Bm. Review-plan meta-review PASS (B.2)" in ledger
    assert "- [x] C. Code-review findings fixed" in ledger
    assert "- [x] C2g. Skeptic review resolved" in ledger
    index = (root / _INDEX).read_text(encoding="utf-8").split("\n")
    assert "1. [x] **Finding 1** — f1 _(layer: general)_" in index


def _assert_review_commit(root: Path, commit: str, paths: list[str]) -> None:
    committed = git(root, "show", "--name-only", "--format=", commit).splitlines()
    assert sorted(committed) == sorted(paths)
    ledger_then = git(root, "show", f"{commit}:{_LEDGER}").split("\n")
    assert "- [x] Bg. Branch review generated & committed" in ledger_then
    assert "- [ ] Bm. Review-plan meta-review PASS (B.2)" in ledger_then


@pytest.mark.parametrize("meta_text", [_ADVISORY_META, _EMPTY_META], ids=["advisory", "nothing"])
def test_a_meta_pass_commits_its_file_beside_the_index_and_the_finding_is_fixed(
    tmp_path: Path, meta_text: str
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "branch-reviewer": [_WRITTEN],
            "review-plan-reviewer": [{**_PASS, "review_text": meta_text}],
            "layer-implementer": [_IMPLEMENTED],
        },
    )
    log: list[str] = []

    outcome = _run(tmp_path, root, log, command)

    assert (outcome.kind, outcome.next_entry, outcome.consumed, outcome.held) == (
        "handed_off",
        "done",
        (),
        (),
    )
    assert _agents_called(tmp_path) == [
        "branch-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    assert _GENERATE_HEARTBEAT in log
    assert "[review-drive] [B · meta-review · iter 0] → review-plan-reviewer" in log
    assert "[review-drive] [C · Item 1 · general · iter 0] → layer-implementer" in log
    assert log[-2:] == [_RESOLVED, _HANDOFF]
    _assert_ticked(root)
    assert _wrapper_calls(root) == [*_setup_calls(root), *_review_tail_calls(root)]
    assert _subjects(root) == [*_review_tail_subjects(), *_SUBJECT_TAIL]
    _assert_review_commit(root, "HEAD~3", [_INDEX, _FINDING, _META_FILE, _LEDGER])
    assert git(root, "show", f"HEAD~3:{_META_FILE}") == meta_text


def test_a_branch_review_that_found_nothing_is_meta_reviewed_and_no_implementer_runs(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "branch-reviewer": [_FOUND_NOTHING],
            "review-plan-reviewer": [{**_PASS, "review_text": _EMPTY_META}],
        },
    )
    log: list[str] = []

    outcome = _run(tmp_path, root, log, command)

    assert (outcome.kind, outcome.next_entry, outcome.consumed, outcome.held) == (
        "handed_off",
        "done",
        (),
        (),
    )
    assert _agents_called(tmp_path) == ["branch-reviewer", "review-plan-reviewer"]
    assert log[-3:] == [_LOOP_PASSED, _RESOLVED, _HANDOFF]
    ledger = _ledger_lines(root)
    assert "- [x] Bg. Branch review generated & committed" in ledger
    assert "- [x] Bm. Review-plan meta-review PASS (B.2)" in ledger
    assert "- [x] C. Code-review findings fixed" in ledger
    assert "- [x] C2g. Skeptic review resolved" in ledger
    assert _wrapper_calls(root) == [
        *_setup_calls(root),
        f"--repo {root} --unit review_plan_file --plan {_INDEX} --extra {_META_DIR} --flip Bg",
        f"--repo {root} --artifact ledger-flip --entry Bm",
        f"--repo {root} --artifact ledger-flip --entry C",
    ]
    assert _subjects(root) == [
        "chore: Flow progress C for feat_x",
        "chore: Flow progress Bm for feat_x",
        "chore: add code review for feat_x",
        *_SUBJECT_TAIL,
    ]
    _assert_review_commit(root, "HEAD~2", [_INDEX, _META_FILE, _LEDGER])
    assert git(root, "show", f"HEAD~2:{_INDEX}") == CLEAN_REVIEW_INDEX
    assert git(root, "show", f"HEAD~2:{_META_FILE}") == _EMPTY_META


def test_a_meta_fail_revises_per_its_findings_file_and_the_second_meta_writes_review_1(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "branch-reviewer": [_WRITTEN, _REVISED],
            "review-plan-reviewer": [_FAIL, _PASS],
            "layer-implementer": [_IMPLEMENTED],
        },
    )
    log: list[str] = []

    outcome = _run(tmp_path, root, log, command)

    assert (outcome.kind, outcome.next_entry) == ("handed_off", "done")
    assert _agents_called(tmp_path) == [
        "branch-reviewer",
        "review-plan-reviewer",
        "branch-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    assert _prompts(tmp_path, "branch-reviewer")[1] == _REVISE_PROMPT
    meta_prompts = [prompt.split("\n") for prompt in _prompts(tmp_path, "review-plan-reviewer")]
    assert "iteration: 0" in meta_prompts[0]
    assert "iteration: 1" in meta_prompts[1]
    assert "[review-drive] [B · review-plan · iter 1] → branch-reviewer" in log
    assert "[review-drive] [B · meta-review · iter 1] → review-plan-reviewer" in log
    assert "[review-drive] [C · Item 1 · general · iter 0] → layer-implementer" in log
    meta_dir = root / _META_DIR
    assert (meta_dir / "review_0.md").read_text(encoding="utf-8").startswith("verdict: FAIL\n")
    assert (meta_dir / "review_1.md").read_text(encoding="utf-8") == "verdict: PASS\n"
    assert log[-2:] == [_RESOLVED, _HANDOFF]
    _assert_ticked(root)
    assert _wrapper_calls(root) == [*_setup_calls(root), *_review_tail_calls(root)]


def _park_on_questions(tmp_path: Path, root: Path, command: tuple[str, ...]) -> EngineOutcome:
    log: list[str] = []
    first = _run(tmp_path, root, log, command)
    assert (first.kind, first.next_entry, first.consumed, first.held) == ("park", None, (), ())
    assert log[-1] == _PARKED
    return first


def test_a_question_park_commits_the_index_unticked_and_its_answer_resumes_at_answer(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "branch-reviewer": [_ASKED, _REVISED],
            "review-plan-reviewer": [_PASS],
            "layer-implementer": [_IMPLEMENTED],
        },
    )

    _park_on_questions(tmp_path, root, command)

    pairs = root / _CLARIFICATIONS
    assert sorted(path.name for path in pairs.iterdir()) == ["question_1.md"]
    assert (pairs / "question_1.md").read_text(encoding="utf-8") == _PARK_TEXT
    assert "- [ ] Bg. Branch review generated & committed" in _ledger_lines(root)
    assert _wrapper_calls(root) == [
        *_setup_calls(root),
        f"--repo {root} --unit review_plan_file --plan {_INDEX} --extra {_META_DIR}",
    ]
    assert _subjects(root) == ["chore: add code review for feat_x", *_SUBJECT_TAIL]
    head_ledger = git(root, "show", f"HEAD:{_LEDGER}").split("\n")
    assert "- [ ] Bg. Branch review generated & committed" in head_ledger
    assert git(root, "ls-files", "--", _INDEX).splitlines() == [_INDEX]
    assert _agents_called(tmp_path) == ["branch-reviewer"]

    (pairs / "answer_1.md").write_text("Layer general.\n", encoding="utf-8")
    log: list[str] = []
    second = _run(tmp_path, root, log, command)

    assert (second.kind, second.next_entry, second.consumed, second.held) == (
        "handed_off",
        "done",
        (1,),
        (),
    )
    assert _agents_called(tmp_path) == [
        "branch-reviewer",
        "branch-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    answer_prompt = _prompts(tmp_path, "branch-reviewer")[1]
    assert answer_prompt == _ANSWER_PROMPT
    assert answer_prompt.endswith(
        " Park answer: state/clarifications/feat_x/question_1.md + "
        "state/clarifications/feat_x/answer_1.md."
    )
    assert "[review-drive] [B · review-plan · answers · iter 0] → branch-reviewer" in log
    assert _GENERATE_HEARTBEAT not in log
    assert log[-2:] == [_RESOLVED, _HANDOFF]
    _assert_ticked(root)


def test_a_park_after_the_answer_is_delivered_but_before_the_review_lands_holds_the_pair(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    meta_blocker: dict[str, object] = {
        "return": {"outcome": "blocker", "blocker": "review index unreadable"}
    }
    command = _agents(
        tmp_path,
        {"branch-reviewer": [_ASKED, _REVISED], "review-plan-reviewer": [meta_blocker]},
    )
    _park_on_questions(tmp_path, root, command)
    pairs = root / _CLARIFICATIONS
    (pairs / "answer_1.md").write_text("Layer general.\n", encoding="utf-8")

    second = _run(tmp_path, root, [], command)

    assert (second.kind, second.next_entry, second.consumed, second.held) == (
        "park",
        None,
        (),
        (1,),
    )
    assert _agents_called(tmp_path) == [
        "branch-reviewer",
        "branch-reviewer",
        "review-plan-reviewer",
    ]
    assert _prompts(tmp_path, "branch-reviewer")[1] == _ANSWER_PROMPT
    assert sorted(path.name for path in pairs.iterdir()) == [
        "answer_1.md",
        "question_1.md",
        "question_2.md",
    ]
    lines = (pairs / "question_2.md").read_text(encoding="utf-8").split("\n")
    assert lines[0] == "# C loop escalated at meta (blocker)"
    assert lines[2] == "Raised by: task_branch_review meta (script-driven planning)"
    assert "- [ ] Bg. Branch review generated & committed" in _ledger_lines(root)


def test_an_untracked_index_is_removed_before_generate(tmp_path: Path) -> None:
    root = _plant(tmp_path)
    (root / _FINDING).parent.mkdir(parents=True)
    (root / _INDEX).write_text(_INDEX_TEXT, encoding="utf-8")
    (root / _FINDING).write_text("### Finding 1 — stale\n", encoding="utf-8")
    command = _agents(tmp_path, {"branch-reviewer": [_GENERATE_BLOCKER]})
    log: list[str] = []

    outcome = _run(tmp_path, root, log, command)

    assert outcome.kind == "park"
    removed_index = (
        "[review-drive] C: removed state/code_reviews/feat_x_code_review.md, which git does not "
        "track, before the code review's dispatch"
    )
    removed_folder = (
        "[review-drive] C: removed state/code_reviews/feat_x_code_review/, which git does not "
        "track, before the code review's dispatch"
    )
    heartbeat = log.index(_GENERATE_HEARTBEAT)
    assert log.index(removed_index) < log.index(removed_folder) < heartbeat
    assert not (root / _INDEX).exists()
    assert not (root / _FINDINGS_DIR).exists()
    assert _agents_called(tmp_path) == ["branch-reviewer"]


def _commit_review(root: Path) -> None:
    (root / _FINDING).parent.mkdir(parents=True)
    (root / _INDEX).write_text(_INDEX_TEXT, encoding="utf-8")
    (root / _FINDING).write_text("### Finding 1 — kept\n", encoding="utf-8")
    git(root, "add", "--", _INDEX, _FINDING)
    git(root, "commit", "-q", "-m", "fixture: committed review")


def test_a_committed_index_a_killed_drive_modified_is_put_back_before_generate(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    _commit_review(root)
    stray = root / _FINDINGS_DIR / "finding_2.md"
    (root / _INDEX).write_text(CLEAN_REVIEW_INDEX, encoding="utf-8")
    (root / _FINDING).write_text("### Finding 1 — half-written\n", encoding="utf-8")
    stray.write_text("### Finding 2 — half-written\n", encoding="utf-8")
    command = _agents(tmp_path, {"branch-reviewer": [_GENERATE_BLOCKER]})
    log: list[str] = []

    outcome = _run(tmp_path, root, log, command)

    assert outcome.kind == "park"
    assert log.count(_RESTORED) == 1
    assert log.index(_RESTORED) < log.index(_GENERATE_HEARTBEAT)
    assert (root / _INDEX).read_text(encoding="utf-8") == _INDEX_TEXT
    assert (root / _FINDING).read_text(encoding="utf-8") == "### Finding 1 — kept\n"
    assert not stray.exists()
    assert _agents_called(tmp_path) == ["branch-reviewer"]


def test_a_committed_index_is_kept_before_generate(tmp_path: Path) -> None:
    root = _plant(tmp_path)
    _commit_review(root)
    command = _agents(tmp_path, {"branch-reviewer": [_GENERATE_BLOCKER]})
    log: list[str] = []

    outcome = _run(tmp_path, root, log, command)

    assert outcome.kind == "park"
    assert _GENERATE_HEARTBEAT in log
    assert not any(" which git does not track, " in line for line in log)
    assert _RESTORED not in log
    assert (root / _INDEX).read_text(encoding="utf-8") == _INDEX_TEXT
    assert (root / _FINDING).read_text(encoding="utf-8") == "### Finding 1 — kept\n"
    assert _agents_called(tmp_path) == ["branch-reviewer"]
