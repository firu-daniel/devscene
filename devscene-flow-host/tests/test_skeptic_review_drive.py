"""The rule this file exists to enforce: `host/engine_run.py` → `run_engine` drives the
`task_skeptic_review` row end to end along each route Phase C2 settled.

- A clean review: `generate` returns a question-free `PASS` over an index listing no finding;
  `commit_review` commits that index with `C2g` ticked, no meta-review or implementer runs, `C2m`
  then `C2f` each tick in a ledger-flip commit of its own, the drive narrates that there is
  nothing to fix, and hands off `done`. A second drive runs no session. A drive stopped once the
  review's commit landed resumes at `C2m`, with no reviewer call.
- A `FAIL`: `meta` passes, `commit_review` commits the index with `C2g` ticked and the
  meta-review folder as `--extra`, `meta_flip` ticks `C2m`, the one finding lands in one
  `review_item` commit, `close` ticks `C2f`, and the drive hands off `done`. A `FAIL` with no Must
  Fix and one Should Fix takes the same route. A meta `FAIL` dispatches `revise` with C2.2's
  revision sentence naming the meta findings file repo-relative, and the second meta-review is
  told `iteration: 1`.
- Questions on either verdict: the index is committed with no `--flip`, pushed, and the drive
  parks `Phase C2 review questions` naming the index, raised at `questions_push`, `C2g` still
  `[ ]`. Answered, the next drive enters at `answer`, whose prompt ends ` Park answer: <q> +
  <a>.`. A question-free `PASS` over an index listing no finding is committed with `C2g` ticked,
  with no meta-review and no implementer; a `FAIL` reaches `meta`. Either way the review's commit
  consumes the pair.
- A killed answer drive: the index it left modified, naming the answer as consumed, and the
  finding file it left uncommitted are back to the committed review before `answer` is dispatched
  again with the same pair, and only that dispatch's result is committed.
- A `PASS` over a committed index that lists a finding: question-free, it is read as `FAIL`, and
  narrated so, so `meta` runs over that index with `C2g` unticked until `commit_review` ticks it,
  and that commit consumes the pair. With questions, the same `PASS` parks again, `C2g` still
  `[ ]`.

The graphs are `cli/templates/scripts/flows/task_setup.graph.json` and
`task_skeptic_review.graph.json`, read-only, and the `table` holds the skeptic review `Phase`
alone, so the suite runs without the row in `host/phases.py` → `PHASE_TABLES`. The configuration,
the ledger and the clarification pairs are planted under `tmp_path`, in a git repository on the
run branch (`drive_scripts.py` → `plant_run_branch`), the ledger recording `drive_scripts.py` →
`run_digest` of the two graphs. Every node session is `fake_planning_agent.py`; the push and
restore scripts are `drive_scripts.py`'s fakes. The commit wrapper is a bash shim over `_COMMIT`,
which logs its argv and commits as the real wrapper's return block states. A STOP that lands
mid-row is planted by the narrator. Every expected value is a literal written from the task
plan's routes, `loop_templates/` and the core's C2.1 / C2.2 blocks, never taken from the code
under test.

Deliberately not covered:
- The phase table's skeptic review row, its narration prefix and the hand-off past it:
  `tests/test_engine_run.py`; this suite narrates `[skeptic-drive] `.
- The cap on meta-review iterations, and a held or failed push: `tests/test_loop_run.py` and
  `tests/test_loop_exits.py`.
"""

import asyncio
import json
import os
import shlex
import sys
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Final

from graphscene import load_graph_file

from devscene_flow_host.host.engine_run import EngineOutcome, EngineRequest, run_engine
from devscene_flow_host.host.loop_rows import SKEPTIC_REVIEW_FLOW
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.phases import SETUP_TABLES, Phase, table_graph_files
from drive_scripts import (
    CLEAN_REVIEW_INDEX,
    drive_record,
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
_INDEX: Final = "state/skeptic_reviews/feat_x_skeptic_review.md"
_FINDING: Final = "state/skeptic_reviews/feat_x_skeptic_review/finding_1.md"
_META_DIR: Final = "state/skeptic_review_plan_reviews/feat_x/"
_META_FILE: Final = "state/skeptic_review_plan_reviews/feat_x/review_0.md"
_PHASE: Final = Phase(SKEPTIC_REVIEW_FLOW, ("C2g", "C2m", "C2f"), "[skeptic-drive] ")
_TABLE: Final = (_PHASE,)
_C2G_OPEN: Final = (
    "- [ ] C2g.    Skeptic review resolved (index committed, with or without findings)"
)
_C2M_OPEN: Final = (
    "- [ ] C2m.    Skeptic meta-review PASS — or not owed (C2.1 returned PASS, so C2.2 never ran)"
)
_C2F_OPEN: Final = "- [ ] C2f.    Skeptic findings fixed (findings index all [x], or listing none)"
_E_SKIPPED: Final = (
    "- [-] E.      QA passed (UI-test index all [x], or only blocked tests left / no_ui)"
)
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
    "- [x] Bg. Branch review generated & committed\n"
    "- [x] Bm. Review-plan meta-review PASS (B.2)\n"
    "- [x] C. Code-review findings fixed\n"
    f"{_C2G_OPEN}\n"
    f"{_C2M_OPEN}\n"
    f"{_C2F_OPEN}\n"
    f"{_E_SKIPPED}\n"
    "- [x] G.      Run gates passed\n"
    "- [x] D.      Branch statistics committed & pushed\n"
)
_INDEX_TEXT: Final = (
    "# Skeptic review\n"
    "\n"
    "### 1. f1\n"
    "\n"
    "## Phase 2 Readiness — Ordered Fix List\n"
    "\n"
    "1. [ ] **Finding 1** — f1 _(layer: general)_\n"
)
_CONSUMED_LINE: Final = "Park answer consumed: state/clarifications/feat_x/answer_1.md\n"
_INDEX_CONSUMED: Final = (
    "# Skeptic review\n"
    "\n"
    "## Context\n"
    "\n"
    "The answer added a finding.\n"
    f"{_CONSUMED_LINE}"
    "\n"
    "### 1. f1\n"
    "\n"
    "## Phase 2 Readiness — Ordered Fix List\n"
    "\n"
    "1. [ ] **Finding 1** — f1 _(layer: general)_\n"
)
_CLEAN_CONSUMED: Final = (
    "# Skeptic review\n"
    "\n"
    "## Context\n"
    "\n"
    "The review found nothing to fix.\n"
    f"{_CONSUMED_LINE}"
    "\n"
    "## Phase 2 Readiness — Ordered Fix List\n"
    "\n"
    "No findings.\n"
)
_ADVISORY_INDEX: Final = (
    "# Skeptic review\n"
    "\n"
    "## Should Fix\n"
    "\n"
    "### 1. guard\n"
    "\n"
    "## Phase 2 Readiness — Ordered Fix List\n"
    "\n"
    "1. [ ] **Finding 1** — guard _(layer: general)_\n"
)
_FAIL_RETURN: Final[dict[str, object]] = {
    "outcome": "FAIL",
    "index_path": _INDEX,
    "must_fix_count": 1,
}
_WRITES: Final[dict[str, str]] = {_INDEX: _INDEX_TEXT, _FINDING: "### Finding 1 — f1\n"}
_FAILED: Final[dict[str, object]] = {"return": _FAIL_RETURN, "writes": _WRITES}
_REVISED: Final[dict[str, object]] = {"return": _FAIL_RETURN}
_QUESTION: Final = "Which layer owns f1?\n\nThe finding spans two layers."
_FAIL_ASKED: Final[dict[str, object]] = {
    "return": {**_FAIL_RETURN, "questions": [_QUESTION]},
    "writes": _WRITES,
}
_PASS_ASKED: Final[dict[str, object]] = {"return": {"outcome": "PASS", "questions": [_QUESTION]}}
_PASS: Final[dict[str, object]] = {"return": {"outcome": "PASS"}}
# An `answer` prompt carries no `index_path:` line, so its script names the index itself.
_PASS_SAVED: Final[dict[str, object]] = {"outcome": "PASS", "index_path": _INDEX}
_ANSWERED_PASS: Final[dict[str, object]] = {"return": _PASS_SAVED}
_ANSWERED_PASS_ASKED: Final[dict[str, object]] = {
    "return": {**_PASS_SAVED, "questions": [_QUESTION]}
}
_ANSWERED_CLEAN: Final[dict[str, object]] = {
    "return": _PASS_SAVED,
    "writes": {_INDEX: _CLEAN_CONSUMED},
}
_ANSWERED_FAIL: Final[dict[str, object]] = {
    "return": _FAIL_RETURN,
    "writes": {_INDEX: _INDEX_CONSUMED, _FINDING: "### Finding 1 — f1\n"},
}
_ADVISORY: Final[dict[str, object]] = {
    "return": {**_FAIL_RETURN, "must_fix_count": 0},
    "writes": {_INDEX: _ADVISORY_INDEX, _FINDING: "### Finding 1 — guard\n"},
}
_META_FAIL: Final[dict[str, object]] = {"return": {"outcome": "FAIL", "must_fix_count": 1}}
_IMPLEMENTED: Final[dict[str, object]] = {"return": {"outcome": "implemented"}}
_SUBJECT_TAIL: Final = ["chore: Add flow-progress ledger for feat_x", "fixture: run branch"]
_RESOLVED: Final = "[run-drive] phase task_skeptic_review: resolved"
_HANDOFF: Final = "[run-drive] hand-off: next done"
_PARKED: Final = "[skeptic-drive] PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
_GENERATE_HEARTBEAT: Final = "[skeptic-drive] [C2 · skeptic-review · iter 0] → skeptic-reviewer"
_ANSWER_HEARTBEAT: Final = (
    "[skeptic-drive] [C2 · skeptic-review · answers · iter 0] → skeptic-reviewer"
)
_META_HEARTBEAT: Final = "[skeptic-drive] [C2 · meta-review · iter 0] → review-plan-reviewer"
_IMPLEMENT_HEARTBEAT: Final = "[skeptic-drive] [C2 · Item 1 · general · iter 0] → layer-implementer"
_LOOP_PASSED: Final = (
    "[skeptic-drive] C2: the skeptic review passed with no findings; nothing to fix"
)
_REVIEW_COMMITTED: Final = "[skeptic-drive] C2: the skeptic review committed with C2g ticked: "
_READ_AS_FAIL: Final = (
    "[skeptic-drive] C2: skeptic-reviewer returned PASS over "
    "state/skeptic_reviews/feat_x_skeptic_review.md, which lists a finding; read as FAIL"
)
_RESTORED: Final = (
    "[skeptic-drive] C2: restored state/skeptic_reviews/feat_x_skeptic_review.md and its findings "
    "folder to their committed state, before the skeptic review's dispatch"
)
_REVISE_PROMPT: Final = (
    "Adjust the skeptic-review index at state/skeptic_reviews/feat_x_skeptic_review.md and the "
    "per-finding files in state/skeptic_reviews/feat_x_skeptic_review/ per findings at "
    "state/skeptic_review_plan_reviews/feat_x/review_0.md."
)
_PARK_PAIR: Final = (
    " Park answer: state/clarifications/feat_x/question_1.md + "
    "state/clarifications/feat_x/answer_1.md."
)
_ANSWER_PROMPT: Final = (
    "Adjust the skeptic-review index at state/skeptic_reviews/feat_x_skeptic_review.md and the "
    "per-finding files in state/skeptic_reviews/feat_x_skeptic_review/ per the answers to your "
    "questions." + _PARK_PAIR
)


def _park_text() -> str:
    return (
        "# Phase C2 review questions\n"
        "\n"
        "Raised by: task_skeptic_review questions_push (script-driven planning)\n"
        "\n"
        "Review park: state/skeptic_reviews/feat_x_skeptic_review.md\n"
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
    commit(paths, "chore: add skeptic review for feat_x", "none", flipped)
elif unit == "review_item":
    unit_id = value("--id")
    flipped = tick(plan, f"[ ] **Finding {unit_id}** — ", f"[x] **Finding {unit_id}** — ")
    title = flipped.split("** — ", 1)[1].split(" _(layer:", 1)[0]
    commit([plan], f"fix: Skeptic review finding {unit_id} — {title}", flipped, "none")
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
    digest = run_digest(_FLOWS, (_SETUP_FLOW, SKEPTIC_REVIEW_FLOW))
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


def _hooked_narrator(
    log: list[str], start: str, act: Callable[[], None]
) -> Callable[[str], Callable[[str], None]]:
    """`_narrator`, calling `act` when a line begins with `start`."""

    def narrator(prefix: str) -> Callable[[str], None]:
        def narrate(line: str) -> None:
            log.append(prefix + line)
            if (prefix + line).startswith(start):
                act()

        return narrate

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
            for flow in (_SETUP_FLOW, SKEPTIC_REVIEW_FLOW)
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


def _review_call(root: Path) -> str:
    return f"--repo {root} --unit review_plan_file --plan {_INDEX} --extra {_META_DIR} --flip C2g"


def _fix_flip_calls(root: Path) -> list[str]:
    return [
        f"--repo {root} --artifact ledger-flip --entry C2m",
        f"--repo {root} --artifact ledger-flip --entry C2f",
    ]


def _clean_calls(root: Path) -> list[str]:
    return [_review_call(root), *_fix_flip_calls(root)]


def _questions_commit_call(root: Path) -> str:
    return f"--repo {root} --unit review_plan_file --plan {_INDEX} --extra {_META_DIR}"


def _review_tail_calls(root: Path) -> list[str]:
    return [
        _review_call(root),
        f"--repo {root} --artifact ledger-flip --entry C2m",
        f"--repo {root} --unit review_item --plan {_INDEX} --id 1 --require-work",
        f"--repo {root} --artifact ledger-flip --entry C2f",
    ]


def _clean_subjects() -> list[str]:
    return [
        "chore: Flow progress C2f for feat_x",
        "chore: Flow progress C2m for feat_x",
        "chore: add skeptic review for feat_x",
    ]


def _review_tail_subjects(title: str = "f1") -> list[str]:
    return [
        "chore: Flow progress C2f for feat_x",
        f"fix: Skeptic review finding 1 — {title}",
        "chore: Flow progress C2m for feat_x",
        "chore: add skeptic review for feat_x",
    ]


def _ticked(entry: str) -> str:
    opened = {"C2g": _C2G_OPEN, "C2m": _C2M_OPEN, "C2f": _C2F_OPEN}[entry]
    return opened.replace("- [ ] ", "- [x] ", 1)


def _assert_all_ticked(root: Path) -> None:
    ledger = _ledger_lines(root)
    for entry in ("C2g", "C2m", "C2f"):
        assert _ticked(entry) in ledger
    assert _E_SKIPPED in ledger


def _assert_review_commit(root: Path, ref: str, files: list[str]) -> None:
    """The commit holds exactly `files` and ticks `C2g`, with `C2m` and `C2f` still open."""
    committed = git(root, "show", "--name-only", "--format=", ref).splitlines()
    assert sorted(committed) == sorted(files)
    assert _C2G_OPEN in git(root, "show", f"{ref}~1:{_LEDGER}").split("\n")
    ledger = git(root, "show", f"{ref}:{_LEDGER}").split("\n")
    assert _ticked("C2g") in ledger
    assert _C2M_OPEN in ledger
    assert _C2F_OPEN in ledger


def _assert_finding_ticked(root: Path) -> None:
    index = (root / _INDEX).read_text(encoding="utf-8").split("\n")
    assert "1. [x] **Finding 1** — f1 _(layer: general)_" in index


def _pairs(root: Path) -> list[str]:
    return sorted(path.name for path in (root / _CLARIFICATIONS).iterdir())


def _park(tmp_path: Path, root: Path, command: tuple[str, ...]) -> EngineOutcome:
    log: list[str] = []
    first = _run(tmp_path, root, log, command)
    assert (first.kind, first.next_entry, first.consumed, first.held) == ("park", None, (), ())
    assert log[-1] == _PARKED
    return first


def _answer(root: Path) -> None:
    (root / _CLARIFICATIONS / "answer_1.md").write_text("Layer general.\n", encoding="utf-8")


def test_a_clean_review_is_committed_with_c2g_then_c2m_and_c2f_tick(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(tmp_path, {"skeptic-reviewer": [_PASS]})
    log: list[str] = []

    outcome = _run(tmp_path, root, log, command)

    assert (outcome.kind, outcome.next_entry, outcome.consumed, outcome.held) == (
        "handed_off",
        "done",
        (),
        (),
    )
    assert _agents_called(tmp_path) == ["skeptic-reviewer"]
    assert _GENERATE_HEARTBEAT in log
    assert log[-3:] == [_LOOP_PASSED, _RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    calls = [*_setup_calls(root), *_clean_calls(root)]
    assert _wrapper_calls(root) == calls
    assert _subjects(root) == [*_clean_subjects(), *_SUBJECT_TAIL]
    _assert_review_commit(root, "HEAD~2", [_INDEX, _LEDGER])
    assert git(root, "show", f"HEAD~2:{_INDEX}") == CLEAN_REVIEW_INDEX

    second_log: list[str] = []
    second = _run(tmp_path, root, second_log, command)

    assert (second.kind, second.next_entry) == ("handed_off", "done")
    assert _agents_called(tmp_path) == ["skeptic-reviewer"]
    assert second_log[-1] == _HANDOFF
    assert _wrapper_calls(root) == [*calls, *_setup_calls(root)]


def test_a_stop_after_the_clean_reviews_commit_resumes_at_c2m_with_no_reviewer(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(tmp_path, {"skeptic-reviewer": [_PASS]})
    stop = root / "state" / "STOP"
    stopped: list[str] = []
    request = _request(tmp_path, root, stopped, command)

    def plant_stop() -> None:
        stop.write_text("", encoding="utf-8")

    narrator = _hooked_narrator(stopped, _REVIEW_COMMITTED, plant_stop)
    first = asyncio.run(run_engine(replace(request, narrator=narrator)))

    assert (first.kind, first.next_entry) == ("stop", None)
    assert _subjects(root) == ["chore: add skeptic review for feat_x", *_SUBJECT_TAIL]
    _assert_review_commit(root, "HEAD", [_INDEX, _LEDGER])

    stop.unlink()
    log: list[str] = []
    second = _run(tmp_path, root, log, command)

    assert (second.kind, second.next_entry) == ("handed_off", "done")
    assert _agents_called(tmp_path) == ["skeptic-reviewer"]
    assert log[-3:] == [_LOOP_PASSED, _RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    assert _wrapper_calls(root) == [
        *_setup_calls(root),
        _review_call(root),
        *_setup_calls(root),
        *_fix_flip_calls(root),
    ]
    assert _subjects(root) == [*_clean_subjects(), *_SUBJECT_TAIL]


def test_a_fail_meta_passes_commits_the_index_with_c2g_and_fixes_its_finding(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "skeptic-reviewer": [_FAILED],
            "review-plan-reviewer": [_PASS],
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
        "skeptic-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    assert _GENERATE_HEARTBEAT in log
    assert _META_HEARTBEAT in log
    assert _IMPLEMENT_HEARTBEAT in log
    assert _LOOP_PASSED not in log
    assert log[-2:] == [_RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    _assert_finding_ticked(root)
    assert _wrapper_calls(root) == [*_setup_calls(root), *_review_tail_calls(root)]
    assert _subjects(root) == [*_review_tail_subjects(), *_SUBJECT_TAIL]
    _assert_review_commit(root, "HEAD~3", [_INDEX, _FINDING, _META_FILE, _LEDGER])


def test_a_fail_with_only_a_should_fix_is_meta_reviewed_and_its_finding_fixed(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "skeptic-reviewer": [_ADVISORY],
            "review-plan-reviewer": [_PASS],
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
        "skeptic-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    assert log[-2:] == [_RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    assert _wrapper_calls(root) == [*_setup_calls(root), *_review_tail_calls(root)]
    assert _subjects(root) == [*_review_tail_subjects("guard"), *_SUBJECT_TAIL]
    _assert_review_commit(root, "HEAD~3", [_INDEX, _FINDING, _META_FILE, _LEDGER])
    assert git(root, "show", f"HEAD~3:{_META_FILE}") == "verdict: PASS\n"
    index = (root / _INDEX).read_text(encoding="utf-8").split("\n")
    assert "1. [x] **Finding 1** — guard _(layer: general)_" in index


def test_a_meta_fail_revises_per_its_findings_file_and_the_second_meta_is_iteration_1(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "skeptic-reviewer": [_FAILED, _REVISED],
            "review-plan-reviewer": [_META_FAIL, _PASS],
            "layer-implementer": [_IMPLEMENTED],
        },
    )
    log: list[str] = []

    outcome = _run(tmp_path, root, log, command)

    assert (outcome.kind, outcome.next_entry) == ("handed_off", "done")
    assert _agents_called(tmp_path) == [
        "skeptic-reviewer",
        "review-plan-reviewer",
        "skeptic-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    assert _prompts(tmp_path, "skeptic-reviewer")[1] == _REVISE_PROMPT
    meta_prompts = [prompt.split("\n") for prompt in _prompts(tmp_path, "review-plan-reviewer")]
    assert "iteration: 0" in meta_prompts[0]
    assert "iteration: 1" in meta_prompts[1]
    assert "[skeptic-drive] [C2 · skeptic-review · iter 1] → skeptic-reviewer" in log
    assert "[skeptic-drive] [C2 · meta-review · iter 1] → review-plan-reviewer" in log
    meta_dir = root / _META_DIR
    assert (meta_dir / "review_0.md").read_text(encoding="utf-8").startswith("verdict: FAIL\n")
    assert (meta_dir / "review_1.md").read_text(encoding="utf-8") == "verdict: PASS\n"
    assert log[-2:] == [_RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    assert _wrapper_calls(root) == [*_setup_calls(root), *_review_tail_calls(root)]


def test_a_fail_with_questions_commits_unticked_parks_and_its_answer_reaches_meta(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "skeptic-reviewer": [_FAIL_ASKED, _REVISED],
            "review-plan-reviewer": [_PASS],
            "layer-implementer": [_IMPLEMENTED],
        },
    )

    _park(tmp_path, root, command)

    assert _pairs(root) == ["question_1.md"]
    question = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question == _park_text()
    assert _C2G_OPEN in _ledger_lines(root)
    assert _wrapper_calls(root) == [*_setup_calls(root), _questions_commit_call(root)]
    assert _subjects(root) == ["chore: add skeptic review for feat_x", *_SUBJECT_TAIL]
    assert _C2G_OPEN in git(root, "show", f"HEAD:{_LEDGER}").split("\n")
    assert git(root, "ls-files", "--", _INDEX).splitlines() == [_INDEX]
    assert _agents_called(tmp_path) == ["skeptic-reviewer"]

    _answer(root)
    log: list[str] = []
    second = _run(tmp_path, root, log, command)

    assert (second.kind, second.next_entry, second.consumed, second.held) == (
        "handed_off",
        "done",
        (1,),
        (),
    )
    assert _agents_called(tmp_path) == [
        "skeptic-reviewer",
        "skeptic-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    answer_prompt = _prompts(tmp_path, "skeptic-reviewer")[1]
    assert answer_prompt == _ANSWER_PROMPT
    assert answer_prompt.endswith(_PARK_PAIR)
    assert _ANSWER_HEARTBEAT in log
    assert _GENERATE_HEARTBEAT not in log
    assert log.index(_ANSWER_HEARTBEAT) < log.index(_META_HEARTBEAT)
    assert log[-2:] == [_RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    _assert_finding_ticked(root)
    assert _wrapper_calls(root) == [
        *_setup_calls(root),
        _questions_commit_call(root),
        *_setup_calls(root),
        *_review_tail_calls(root),
    ]


def test_a_clean_review_with_questions_is_committed_unticked_and_its_clean_answer_resolves_it(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(tmp_path, {"skeptic-reviewer": [_PASS_ASKED, _ANSWERED_CLEAN]})

    _park(tmp_path, root, command)

    assert _pairs(root) == ["question_1.md"]
    question = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question == _park_text()
    assert _C2G_OPEN in _ledger_lines(root)
    assert _wrapper_calls(root) == [*_setup_calls(root), _questions_commit_call(root)]
    assert _subjects(root) == ["chore: add skeptic review for feat_x", *_SUBJECT_TAIL]
    assert git(root, "show", f"HEAD:{_INDEX}") == CLEAN_REVIEW_INDEX
    assert _C2G_OPEN in git(root, "show", f"HEAD:{_LEDGER}").split("\n")
    # The row's own start pushes before it restores, so a push recorded last is the park's.
    assert drive_record(tmp_path / "scripts")[-1].startswith("push-branch.sh ")
    assert _agents_called(tmp_path) == ["skeptic-reviewer"]

    _answer(root)
    log: list[str] = []
    second = _run(tmp_path, root, log, command)

    assert (second.kind, second.next_entry, second.consumed, second.held) == (
        "handed_off",
        "done",
        (1,),
        (),
    )
    assert _agents_called(tmp_path) == ["skeptic-reviewer", "skeptic-reviewer"]
    assert _prompts(tmp_path, "skeptic-reviewer")[1] == _ANSWER_PROMPT
    assert _ANSWER_HEARTBEAT in log
    assert log[-3:] == [_LOOP_PASSED, _RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    answered = [
        *_setup_calls(root),
        _questions_commit_call(root),
        *_setup_calls(root),
        *_clean_calls(root),
    ]
    assert _wrapper_calls(root) == answered
    _assert_review_commit(root, "HEAD~2", [_INDEX, _LEDGER])
    assert git(root, "show", f"HEAD~2:{_INDEX}") == _CLEAN_CONSUMED

    third_log: list[str] = []
    third = _run(tmp_path, root, third_log, command)

    assert (third.kind, third.next_entry) == ("handed_off", "done")
    assert _agents_called(tmp_path) == ["skeptic-reviewer", "skeptic-reviewer"]
    assert third_log[-1] == _HANDOFF
    assert _wrapper_calls(root) == [*answered, *_setup_calls(root)]


def test_a_clean_review_with_questions_whose_answer_adds_a_finding_reaches_meta(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "skeptic-reviewer": [_PASS_ASKED, _ANSWERED_FAIL],
            "review-plan-reviewer": [_PASS],
            "layer-implementer": [_IMPLEMENTED],
        },
    )
    _park(tmp_path, root, command)
    _answer(root)
    log: list[str] = []

    second = _run(tmp_path, root, log, command)

    assert (second.kind, second.next_entry, second.consumed, second.held) == (
        "handed_off",
        "done",
        (1,),
        (),
    )
    assert _agents_called(tmp_path) == [
        "skeptic-reviewer",
        "skeptic-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    assert _prompts(tmp_path, "skeptic-reviewer")[1] == _ANSWER_PROMPT
    assert log.index(_ANSWER_HEARTBEAT) < log.index(_META_HEARTBEAT)
    _assert_all_ticked(root)
    _assert_finding_ticked(root)
    assert _wrapper_calls(root) == [
        *_setup_calls(root),
        _questions_commit_call(root),
        *_setup_calls(root),
        *_review_tail_calls(root),
    ]
    assert _subjects(root) == [
        *_review_tail_subjects(),
        "chore: add skeptic review for feat_x",
        *_SUBJECT_TAIL,
    ]
    _assert_review_commit(root, "HEAD~3", [_INDEX, _FINDING, _META_FILE, _LEDGER])
    assert git(root, "show", f"HEAD~3:{_INDEX}") == _INDEX_CONSUMED


def test_a_killed_answer_drives_leftovers_are_restored_and_the_answer_dispatched_again(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(tmp_path, {"skeptic-reviewer": [_PASS_ASKED, _ANSWERED_CLEAN]})
    _park(tmp_path, root, command)
    _answer(root)
    (root / _INDEX).write_text(_INDEX_CONSUMED, encoding="utf-8")
    (root / _FINDING).parent.mkdir(parents=True)
    (root / _FINDING).write_text("### Finding 1 — f1\n", encoding="utf-8")
    log: list[str] = []
    request = _request(tmp_path, root, log, command)
    at_dispatch: list[tuple[str, bool]] = []

    def look() -> None:
        index = (root / _INDEX).read_text(encoding="utf-8")
        at_dispatch.append((index, (root / _FINDING).exists()))

    narrator = _hooked_narrator(log, _ANSWER_HEARTBEAT, look)
    second = asyncio.run(run_engine(replace(request, narrator=narrator)))

    assert (second.kind, second.next_entry, second.consumed, second.held) == (
        "handed_off",
        "done",
        (1,),
        (),
    )
    assert log.count(_RESTORED) == 1
    assert at_dispatch == [(CLEAN_REVIEW_INDEX, False)]
    assert _agents_called(tmp_path) == ["skeptic-reviewer", "skeptic-reviewer"]
    assert _prompts(tmp_path, "skeptic-reviewer")[1] == _ANSWER_PROMPT
    assert log[-3:] == [_LOOP_PASSED, _RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    _assert_review_commit(root, "HEAD~2", [_INDEX, _LEDGER])
    assert git(root, "show", f"HEAD~2:{_INDEX}") == _CLEAN_CONSUMED
    assert not (root / _FINDING).exists()


def test_a_pass_over_the_committed_index_is_meta_reviewed_and_its_commit_consumes_the_pair(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(
        tmp_path,
        {
            "skeptic-reviewer": [_FAIL_ASKED, _ANSWERED_PASS],
            "review-plan-reviewer": [_PASS],
            "layer-implementer": [_IMPLEMENTED],
        },
    )
    _park(tmp_path, root, command)
    _answer(root)
    log: list[str] = []

    second = _run(tmp_path, root, log, command)

    assert (second.kind, second.next_entry, second.consumed, second.held) == (
        "handed_off",
        "done",
        (1,),
        (),
    )
    assert _pairs(root) == ["answer_1.md", "question_1.md"]
    assert _agents_called(tmp_path) == [
        "skeptic-reviewer",
        "skeptic-reviewer",
        "review-plan-reviewer",
        "layer-implementer",
    ]
    assert _prompts(tmp_path, "skeptic-reviewer")[1] == _ANSWER_PROMPT
    assert log.index(_ANSWER_HEARTBEAT) < log.index(_META_HEARTBEAT)
    assert _wrapper_calls(root) == [
        *_setup_calls(root),
        _questions_commit_call(root),
        *_setup_calls(root),
        *_review_tail_calls(root),
    ]
    assert log.count(_READ_AS_FAIL) == 1
    assert log.index(_READ_AS_FAIL) < log.index(_META_HEARTBEAT)
    _assert_review_commit(root, "HEAD~3", [_META_FILE, _LEDGER])
    assert _subjects(root) == [
        *_review_tail_subjects(),
        "chore: add skeptic review for feat_x",
        *_SUBJECT_TAIL,
    ]
    assert log[-2:] == [_RESOLVED, _HANDOFF]
    _assert_all_ticked(root)
    _assert_finding_ticked(root)

    third = _run(tmp_path, root, [], command)

    assert (third.kind, third.next_entry) == ("handed_off", "done")
    assert len(_agents_called(tmp_path)) == 4
    assert _pairs(root) == ["answer_1.md", "question_1.md"]


def test_a_pass_with_questions_over_the_committed_index_parks_again_with_c2g_open(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path)
    command = _agents(tmp_path, {"skeptic-reviewer": [_FAIL_ASKED, _ANSWERED_PASS_ASKED]})
    _park(tmp_path, root, command)
    _answer(root)
    log: list[str] = []

    second = _run(tmp_path, root, log, command)

    assert (second.kind, second.next_entry) == ("park", None)
    assert _READ_AS_FAIL not in log
    assert _agents_called(tmp_path) == ["skeptic-reviewer", "skeptic-reviewer"]
    assert _pairs(root) == ["answer_1.md", "question_1.md", "question_2.md"]
    lines = (root / _CLARIFICATIONS / "question_2.md").read_text(encoding="utf-8").split("\n")
    assert lines[0] == "# Phase C2 review questions"
    assert lines[2] == "Raised by: task_skeptic_review questions_push (script-driven planning)"
    assert lines[4] == "Review park: state/skeptic_reviews/feat_x_skeptic_review.md"
    assert _C2G_OPEN in _ledger_lines(root)
    assert _wrapper_calls(root) == [
        *_setup_calls(root),
        _questions_commit_call(root),
        *_setup_calls(root),
        _questions_commit_call(root),
    ]
