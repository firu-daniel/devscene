"""The rule this file exists to enforce: no failure of the run-complete step leaves `D` open but a
failed completion check, a function that failed outright and a tick that did not land.
`check_run_complete` answers `complete` for a passed check, and `incomplete` with the check's detail
and one narrated line naming every open entry and disagreeing phase for a failed one; a record it
cannot read is a `Failed`. `write_run_summary` narrates the script's section and answers `written`
only for a summary that differs from `HEAD`, and `not_written`, logged and observed, for a script
that failed. It pushes the commits still waiting before the script runs, makes no push with none
waiting, and a push that does not land changes and narrates nothing. `commit_run_summary` makes one
pushed `run-summary --flip D` commit and answers `not_committed`, never a `Failed`, for a
refused one, leaving no tracked summary dirty.
`tick_run_complete` makes the pushed `ledger-flip --entry D` commit, a refusal a `Failed`.
`RUN_COMPLETE_FUNCTIONS` binds exactly the shipped graph's functions. For a user-review round the
script's verb is `write-round`, the entry is `R5`, the observed cost is the round's, and neither
`not_written` nor `not_committed` leaves the summary modified or staged: one `HEAD` holds goes back
to its bytes there, and one it does not hold stays on disk untracked.

The run copy, a git repository with the machine's `git` configuration shut out, carries a planted
ledger and `devscene.config.json`; the main checkout carries the commit wrapper, a bash script that
logs its argv, prints a planted return block and exits with a planted code per call, staging the
summary on a call that names no entry, as the real one's index sync does, and a fake
`run-summary.sh` that writes a planted summary in the run copy and prints a planted answer. That
script and the fake `push-branch.sh` log to one file, the script with the number of commits
`origin/feat_x` lacks. Every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- The walk and the park: `tests/test_run_complete_run.py`.
- The real wrapper's `run-summary` and `ledger-flip` kinds: its own suite's.
- The real `run-summary.sh` and what the summary says: `devscene-run-report`'s suite's.
"""

import asyncio
import json
import os
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.run_complete_step import (
    RUN_COMPLETE_FUNCTIONS,
    RunCompleteFunctions,
)
from devscene_flow_host.host.run_control import BACKOFF_ENV
from round_fixtures import commit, git

_GRAPH = load_graph_file(
    Path(__file__).resolve().parents[2] / "cli/templates/scripts/flows/task_run_complete.graph.json"
)
_LEDGER: Final = """# Flow progress — feat_x   (engine: task)

## Run mode
- phases: parity=false, qa=false, docs=false
- remote-skipped: none
- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Implementation
- [x] G.      Run gates passed
- [{ds}] Ds.     Branch statistics resolved
- [x] Do.     Improvement observations resolved
- [x] Dc.     Clarification digest resolved
- [{d}] D.      Run complete
"""
_OPEN_LEDGER: Final = _LEDGER.format(ds="x", d=" ")
_DONE_LEDGER: Final = _LEDGER.format(ds="x", d="x")
_PHASES_OFF: Final = {"parity": False, "qa": False, "docs": False}
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_SUMMARY_REL: Final = "state/run_summaries/feat_x.md"
_SUMMARY: Final = "# Run summary — feat_x\n\n- Outcome: ready\n"
_WRITTEN: Final = "written: state/run_summaries/feat_x.md\n## Task run\n- rows: 3\n"
_UNCHANGED: Final = "unchanged: state/run_summaries/feat_x.md\n"
_COST: Final = "the branch has no run summary for this run"
_COMMITTED_LINE: Final = "D: run summary committed: 1234567 chore: Record run summary for feat_x"
_TICKED_LINE: Final = "D: ledger entry D ticked: 1234567 chore: Flow progress D for feat_x"
_ROUND_LEDGER: Final = """# Flow progress — feat_x   (engine: user_review, round 1)

## Run mode
- phases: parity=false, qa=false, docs=false
- remote-skipped: none
- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Fixing
- [x] RG. Run gates passed
- [{r5s}] R5s. Post-user-review statistics resolved
- [x] R5o. Improvement observations resolved
- [x] R5c. Clarification digest resolved
- [{r5}] R5. Round complete
"""
_TASK_SUMMARY: Final = "# Run summary — feat_x\n\n## Task run\n- rows: 3\n"
_ROUND_SUMMARY: Final = f"{_TASK_SUMMARY}\n## User review 1\n- rows: 2\n"
_ROUND_COST: Final = "the branch's run summary has no section for this round"
_REFUSED: Final = (1, "error: refused\n")
_LOCKED: Final = (4, "error: a ref lock is held\n")
_REFUSED_CAUSE: Final = "commit-on-branch.sh --artifact run-summary exited 1: refused"


def _commit_return(flipped: str = "- [x] D.      Run complete") -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Record run summary for feat_x\n"
        "files_committed: 2\n"
        "plan_flipped: none\n"
        f"ledger_flipped: {flipped}\n"
        "pushed: yes\n"
    )


def _tick_return() -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Flow progress D for feat_x\n"
        "files_committed: 1\n"
        "plan_flipped: none\n"
        "ledger_flipped: none\n"
        "pushed: yes\n"
    )


def _not_committed_entry(cause: str, cost: str = _COST) -> str:
    return (
        "## The run summary was written but not committed\n"
        "- **category:** silent-failure\n"
        f"- **evidence:** {cause}\n"
        f"- **cost this run:** {cost}\n\n"
    )


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


class _Run:
    def __init__(
        self,
        tmp_path: Path,
        calls: Sequence[tuple[int, str]] = (),
        *,
        ledger: str | None = _OPEN_LEDGER,
        phases: object = _PHASES_OFF,
        summary: tuple[int, str, str] = (0, _WRITTEN, ""),
        summary_body: str | None = _SUMMARY,
        engine: str | None = None,
    ) -> None:
        """`calls` is one `(exit code, stdout)` per wrapper call, in order; `summary` is the fake
        `run-summary.sh`'s `(exit code, stdout, stderr)`, and `summary_body` what it writes.
        `engine` is passed on only when given."""
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.lines: list[str] = []
        scripts = self.main / "tools"
        scripts.mkdir(parents=True)
        main_config = json.dumps(
            {"defaultBranch": "dev", "stateDir": "state", "scriptsDir": "tools"}
        )
        (self.main / "devscene.config.json").write_text(main_config, encoding="utf-8")
        for n, (code, stdout) in enumerate(calls, start=1):
            (scripts / f"stdout_{n}.txt").write_text(stdout, encoding="utf-8")
            (scripts / f"code_{n}.txt").write_text(f"{code}\n", encoding="utf-8")
        wrapper = scripts / "commit-on-branch.sh"
        wrapper.write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
            'n="$(wc -l <"$here/calls.log" | tr -d " ")"\n'
            'case "$*" in\n'
            "  *--flip* | *--entry*) ;;\n"
            '  *) git -C "$2" add -- state/run_summaries ;;\n'
            "esac\n"
            'cat "$here/stdout_$n.txt"\n'
            'exit "$(cat "$here/code_$n.txt")"\n',
            encoding="utf-8",
        )
        code, stdout, stderr = summary
        (scripts / "summary_stdout.txt").write_text(stdout, encoding="utf-8")
        (scripts / "summary_stderr.txt").write_text(stderr, encoding="utf-8")
        (scripts / "summary_code.txt").write_text(f"{code}\n", encoding="utf-8")
        if summary_body is not None:
            (scripts / "summary_body.txt").write_text(summary_body, encoding="utf-8")
        (scripts / "run-summary.sh").write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'printf \'%s\\n\' "$*" >>"$here/summary_calls.log"\n'
            'waiting="$(git rev-list --count origin/feat_x..HEAD 2>/dev/null)"\n'
            'echo "summary $waiting" >>"$here/order.log"\n'
            'if [ -f "$here/summary_body.txt" ]; then\n'
            "  mkdir -p state/run_summaries\n"
            '  cp "$here/summary_body.txt" "state/run_summaries/$2.md"\n'
            "fi\n"
            'cat "$here/summary_stdout.txt"\n'
            'cat "$here/summary_stderr.txt" >&2\n'
            'exit "$(cat "$here/summary_code.txt")"\n',
            encoding="utf-8",
        )
        self.worktree.mkdir()
        git(self.worktree, "init", "-q", "-b", "dev")
        planted = self.worktree / "devscene.config.json"
        planted.write_text(
            json.dumps(
                {
                    "defaultBranch": "dev",
                    "stateDir": "state",
                    "scriptsDir": "tools",
                    "phases": phases,
                }
            ),
            encoding="utf-8",
        )
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", "feat_x")
        self.ledger = self.worktree / _LEDGER_REL
        if ledger is not None:
            self.ledger.parent.mkdir(parents=True)
            self.ledger.write_text(ledger, encoding="utf-8")
        self.summary = self.worktree / _SUMMARY_REL
        self.observations = Observations()
        self.observations.bind(
            ObservationsTarget(
                repo_root=self.worktree,
                main_repo=self.main,
                state_dir="state",
                branch="feat_x",
                wrapper=wrapper,
                record=tmp_path / "logs" / "observations.json",
                home=str(tmp_path / "home"),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
            )
        )
        self.observations.start()
        given = {} if engine is None else {"engine": engine}
        self.functions = RunCompleteFunctions(
            repo_root=self.worktree,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            environ=dict(os.environ),
            narrate=self.lines.append,
            observations=self.observations,
            latch=HeldPushLatch(),
            **given,
        )

    def plant_summary(self, text: str, *, committed: bool) -> None:
        self.summary.parent.mkdir(parents=True, exist_ok=True)
        self.summary.write_text(text, encoding="utf-8")
        if committed:
            commit(self.worktree, [self.summary], "chore: Plant summary")

    def plant_push(self, answer: str, *, lands: bool = False, waiting: bool = True) -> None:
        """A fake `push-branch.sh` that prints `answer`, and moves `origin/feat_x` to `HEAD` when it
        `lands`; that ref starts one commit behind `HEAD`, or at it when none is `waiting`."""
        change = self.worktree / "change.txt"
        change.write_text("x\n", encoding="utf-8")
        commit(self.worktree, [change], "chore: Change")
        behind = "HEAD~1" if waiting else "HEAD"
        git(self.worktree, "update-ref", "refs/remotes/origin/feat_x", behind)
        scripts = self.main / "tools"
        (scripts / "push_stdout.txt").write_text(f"{answer}\n", encoding="utf-8")
        (scripts / "push-branch.sh").write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'echo "push $*" >>"$here/order.log"\n'
            + ("git update-ref refs/remotes/origin/feat_x HEAD\n" if lands else "")
            + 'cat "$here/push_stdout.txt"\n',
            encoding="utf-8",
        )

    @property
    def order(self) -> list[str]:
        """The pushes and the summary script's runs, in the order they ran."""
        return (self.main / "tools" / "order.log").read_text(encoding="utf-8").splitlines()

    def run(self, function: str) -> NodeResult:
        call = Call("node", function, MappingProxyType({}), MappingProxyType({}), (), ())
        return asyncio.run(self.functions.run(call))

    def stage_summary(self) -> None:
        git(self.worktree, "add", "--", _SUMMARY_REL)

    @property
    def status(self) -> str:
        return git(self.worktree, "status", "--porcelain", "-uall", "--", _SUMMARY_REL)

    @property
    def text(self) -> str:
        return self.summary.read_text(encoding="utf-8")

    @property
    def observed(self) -> str:
        """The entries this drive observed, between the file's heading and its closing label."""
        text = (self.worktree / "state/improvement_observations/feat_x.md").read_text(
            encoding="utf-8"
        )
        return text.removeprefix("# Run driver — 2026-11-27T10:00:00Z\n\n").removesuffix(
            "# Task run (Phase D)\n"
        )

    @property
    def wrapper_calls(self) -> list[str]:
        log = self.main / "tools" / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def summary_calls(self) -> list[str]:
        log = self.main / "tools" / "summary_calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def commit_call(self) -> str:
        return f"--repo {self.worktree} --artifact run-summary --flip D --push"

    @property
    def tick_call(self) -> str:
        return f"--repo {self.worktree} --artifact ledger-flip --entry D --push"


def test_the_table_binds_exactly_the_graphs_functions(tmp_path: Path) -> None:
    assert dict(RUN_COMPLETE_FUNCTIONS) == {
        "check_run_complete": "complete",
        "write_run_summary": "written",
        "commit_run_summary": "committed",
        "tick_run_complete": "committed",
    }
    assert set(_GRAPH.vocabulary.functions or {}) == set(RUN_COMPLETE_FUNCTIONS)
    functions = _Run(tmp_path).functions
    assert all(functions.provides(name) for name in RUN_COMPLETE_FUNCTIONS)
    assert not functions.provides("tick_clarification_digest")


def test_an_unknown_function_is_a_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError) as raised:
        _Run(tmp_path).run("tick_clarification_digest")
    assert (
        str(raised.value) == "RunCompleteFunctions provides no function 'tick_clarification_digest'"
    )


# --- check_run_complete -------------------------------------------------------------------------


def test_a_passed_check_is_complete(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.run("check_run_complete") == Completed("complete")
    assert run.lines == []
    assert run.wrapper_calls == []


def test_an_open_ds_is_incomplete_with_the_checks_detail(tmp_path: Path) -> None:
    run = _Run(tmp_path, ledger=_LEDGER.format(ds=" ", d=" "))
    assert run.run("check_run_complete") == Completed(
        "incomplete", detail="- Ds — Branch statistics resolved"
    )
    assert run.lines == ["D: the run is not complete: Ds"]


def test_a_disagreeing_phase_is_named_after_the_open_entries(tmp_path: Path) -> None:
    run = _Run(
        tmp_path,
        ledger=_LEDGER.format(ds=" ", d=" "),
        phases={"parity": False, "qa": False, "docs": True},
    )
    assert run.run("check_run_complete") == Completed(
        "incomplete",
        detail=(
            "- Ds — Branch statistics resolved\n- phases.docs: recorded false, live true — gates Dd"
        ),
    )
    assert run.lines == ["D: the run is not complete: Ds, phases.docs"]


def test_a_missing_ledger_fails_the_check(tmp_path: Path) -> None:
    run = _Run(tmp_path, ledger=None)
    assert run.run("check_run_complete") == Failed(
        "agent", f"the flow-progress ledger '{run.ledger}' does not exist"
    )
    assert run.lines == []


# --- write_run_summary --------------------------------------------------------------------------


def test_a_new_summary_is_written_and_its_section_narrated(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.run("write_run_summary") == Completed("written")
    assert run.summary_calls == ["write feat_x"]
    assert run.lines == ["## Task run", "- rows: 3"]
    assert run.text == _SUMMARY
    assert run.observed == ""
    assert run.wrapper_calls == []


def test_a_summary_equal_to_heads_is_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path, summary=(0, _UNCHANGED, ""))
    run.plant_summary(_SUMMARY, committed=True)
    assert run.run("write_run_summary") == Completed("nothing")
    assert run.lines == []


def test_a_failed_script_is_not_written_logged_and_observed(tmp_path: Path) -> None:
    run = _Run(tmp_path, summary=(2, "", "run-summary: boom\n"), summary_body=None)
    assert run.run("write_run_summary") == Completed("not_written")
    assert run.lines == [
        "D: the run summary was not written: run-summary.sh write exited 2: run-summary: boom"
    ]
    assert run.observed == (
        "## The run summary was not written\n"
        "- **category:** silent-failure\n"
        "- **evidence:** run-summary.sh write exited 2: run-summary: boom\n"
        f"- **cost this run:** {_COST}\n\n"
    )
    assert not run.summary.exists()


# --- commit_run_summary -------------------------------------------------------------------------


def test_the_summary_the_tick_and_the_push_go_in_one_call(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_commit_return()])
    run.plant_summary(_SUMMARY, committed=False)
    assert run.run("commit_run_summary") == Completed("committed")
    assert run.wrapper_calls == [run.commit_call]
    assert run.lines == [_COMMITTED_LINE]
    assert run.observed == ""


def test_a_refused_commit_keeps_an_untracked_summary(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED])
    run.plant_summary(_SUMMARY, committed=False)
    assert run.run("commit_run_summary") == Completed("not_committed")
    assert run.wrapper_calls == [run.commit_call]
    assert run.lines == [f"D: the run summary was not committed: {_REFUSED_CAUSE}"]
    assert run.observed == _not_committed_entry(_REFUSED_CAUSE)
    assert run.text == _SUMMARY


def test_a_lasting_ref_lock_puts_a_tracked_summary_back_and_stages_it_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(BACKOFF_ENV, "0")
    run = _Run(tmp_path, [_LOCKED, _LOCKED, _LOCKED, (3, "error: nothing to commit\n")])
    run.plant_summary("# Old summary\n", committed=True)
    run.plant_summary(_SUMMARY, committed=False)
    assert run.run("commit_run_summary") == Completed("not_committed")
    restage = f"--repo {run.worktree} --artifact run-summary"
    assert run.wrapper_calls == [run.commit_call] * 3 + [restage]
    assert run.text == "# Old summary\n"


# --- tick_run_complete --------------------------------------------------------------------------


def test_the_tick_is_one_pushed_ledger_flip(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_tick_return()])
    assert run.run("tick_run_complete") == Completed("committed")
    assert run.ledger.read_text(encoding="utf-8") == _DONE_LEDGER
    assert run.wrapper_calls == [run.tick_call]
    assert run.lines == [_TICKED_LINE]


def test_a_refused_tick_is_an_agent_failure(tmp_path: Path) -> None:
    run = _Run(tmp_path, [_REFUSED])
    assert run.run("tick_run_complete") == Failed(
        "agent", "commit-on-branch.sh --artifact ledger-flip exited 1: refused"
    )
    assert run.lines == []


# --- a user-review round ------------------------------------------------------------------------


def _round(
    tmp_path: Path,
    calls: Sequence[tuple[int, str]] = (),
    *,
    r5s: str = "x",
    summary: tuple[int, str, str] = (0, _WRITTEN, ""),
    summary_body: str | None = _ROUND_SUMMARY,
) -> _Run:
    return _Run(
        tmp_path,
        calls,
        ledger=_ROUND_LEDGER.format(r5s=r5s, r5=" "),
        summary=summary,
        summary_body=summary_body,
        engine="user_review",
    )


@pytest.mark.parametrize("plant", [_Run, _round], ids=["task", "round"])
def test_the_waiting_commits_are_pushed_before_the_summary_is_written(
    tmp_path: Path, plant: Callable[[Path], _Run]
) -> None:
    run = plant(tmp_path)
    run.plant_push("push-branch.sh: pushed feat_x to origin", lands=True)
    assert run.run("write_run_summary") == Completed("written")
    assert run.order == [f"push --hold-workflows {run.worktree}", "summary 0"]


@pytest.mark.parametrize("plant", [_Run, _round], ids=["task", "round"])
@pytest.mark.parametrize(
    "answer",
    [
        "push-branch.sh: holding the push: the commits to send change a workflow file",
        "push-branch.sh: refusing to push: could not scan the commits to send for a credential",
    ],
    ids=["held", "refused"],
)
def test_a_push_that_does_not_land_leaves_the_summary_written_and_says_nothing(
    tmp_path: Path, plant: Callable[[Path], _Run], answer: str
) -> None:
    run = plant(tmp_path)
    run.plant_push(answer)
    assert run.run("write_run_summary") == Completed("written")
    assert run.order == [f"push --hold-workflows {run.worktree}", "summary 1"]
    assert run.lines == ["## Task run", "- rows: 3"]
    assert run.observed == ""


@pytest.mark.parametrize("plant", [_Run, _round], ids=["task", "round"])
def test_with_no_commit_waiting_the_summary_is_written_with_no_push(
    tmp_path: Path, plant: Callable[[Path], _Run]
) -> None:
    run = plant(tmp_path)
    run.plant_push("push-branch.sh: pushed feat_x to origin", waiting=False)
    assert run.run("write_run_summary") == Completed("written")
    assert run.order == ["summary 0"]


def test_an_unknown_engine_is_a_key_error_at_construction(tmp_path: Path) -> None:
    with pytest.raises(KeyError):
        _Run(tmp_path, engine="other")


def test_a_rounds_passed_check_is_complete(tmp_path: Path) -> None:
    run = _round(tmp_path)
    assert run.run("check_run_complete") == Completed("complete")
    assert run.lines == []


def test_a_rounds_open_r5s_is_incomplete_and_r5_is_not_named(tmp_path: Path) -> None:
    run = _round(tmp_path, r5s=" ")
    assert run.run("check_run_complete") == Completed(
        "incomplete", detail="- R5s — Post-user-review statistics resolved"
    )
    assert run.lines == ["D: the run is not complete: R5s"]


def test_a_rounds_section_is_written_by_write_round(tmp_path: Path) -> None:
    answer = "written: state/run_summaries/feat_x.md\n## User review 1\n- rows: 2\n"
    run = _round(tmp_path, summary=(0, answer, ""))
    run.plant_summary(_TASK_SUMMARY, committed=True)
    assert run.run("write_run_summary") == Completed("written")
    assert run.summary_calls == ["write-round feat_x"]
    assert run.lines == ["## User review 1", "- rows: 2"]
    assert run.text == _ROUND_SUMMARY


def test_a_rounds_summary_equal_to_heads_is_nothing(tmp_path: Path) -> None:
    run = _round(tmp_path, summary=(0, _UNCHANGED, ""))
    run.plant_summary(_ROUND_SUMMARY, committed=True)
    assert run.run("write_run_summary") == Completed("nothing")


def test_a_rounds_summary_is_committed_with_r5(tmp_path: Path) -> None:
    run = _round(tmp_path, [_commit_return("- [x] R5. Round complete")])
    run.plant_summary(_ROUND_SUMMARY, committed=False)
    assert run.run("commit_run_summary") == Completed("committed")
    assert run.wrapper_calls == [f"--repo {run.worktree} --artifact run-summary --flip R5 --push"]
    assert run.lines == [_COMMITTED_LINE]


def test_a_commit_that_flipped_d_is_not_a_rounds(tmp_path: Path) -> None:
    run = _round(tmp_path, [_commit_return()])
    run.plant_summary(_ROUND_SUMMARY, committed=False)
    assert run.run("commit_run_summary") == Completed("not_committed")


def test_a_rounds_tick_is_r5s(tmp_path: Path) -> None:
    run = _round(tmp_path, [_tick_return()])
    assert run.run("tick_run_complete") == Completed("committed")
    assert run.ledger.read_text(encoding="utf-8") == _ROUND_LEDGER.format(r5s="x", r5="x")
    assert run.wrapper_calls == [f"--repo {run.worktree} --artifact ledger-flip --entry R5 --push"]


@pytest.mark.parametrize("staged", [False, True])
def test_a_failed_round_script_puts_back_an_earlier_drives_section(
    tmp_path: Path, staged: bool
) -> None:
    run = _round(tmp_path, summary=(2, "", "run-summary: boom\n"), summary_body=None)
    run.plant_summary(_TASK_SUMMARY, committed=True)
    run.plant_summary(_ROUND_SUMMARY, committed=False)
    if staged:
        run.stage_summary()
    assert run.run("write_run_summary") == Completed("not_written")
    assert run.text == _TASK_SUMMARY
    assert run.status == ""
    cause = "run-summary.sh write-round exited 2: run-summary: boom"
    assert run.lines == [f"D: the run summary was not written: {cause}"]
    assert run.observed == (
        "## The run summary was not written\n"
        "- **category:** silent-failure\n"
        f"- **evidence:** {cause}\n"
        f"- **cost this run:** {_ROUND_COST}\n\n"
    )


def test_a_rounds_refused_commit_leaves_a_tracked_summary_clean(tmp_path: Path) -> None:
    run = _round(tmp_path, [_REFUSED])
    run.plant_summary(_TASK_SUMMARY, committed=True)
    run.plant_summary(_ROUND_SUMMARY, committed=False)
    run.stage_summary()
    assert run.run("commit_run_summary") == Completed("not_committed")
    assert run.wrapper_calls == [f"--repo {run.worktree} --artifact run-summary --flip R5 --push"]
    assert run.text == _TASK_SUMMARY
    assert run.status == ""
    assert run.lines == [f"D: the run summary was not committed: {_REFUSED_CAUSE}"]
    assert run.observed == _not_committed_entry(_REFUSED_CAUSE, _ROUND_COST)


def test_a_rounds_lasting_ref_lock_leaves_a_tracked_summary_clean(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(BACKOFF_ENV, "0")
    run = _round(tmp_path, [_LOCKED, _LOCKED, _LOCKED, (3, "error: nothing to commit\n")])
    run.plant_summary(_TASK_SUMMARY, committed=True)
    run.plant_summary(_ROUND_SUMMARY, committed=False)
    run.stage_summary()
    assert run.run("commit_run_summary") == Completed("not_committed")
    call = f"--repo {run.worktree} --artifact run-summary"
    assert run.wrapper_calls == [f"{call} --flip R5 --push"] * 3 + [call]
    assert run.text == _TASK_SUMMARY
    assert run.status == ""


@pytest.mark.parametrize("calls", [[_REFUSED], [_LOCKED, _LOCKED, _LOCKED]])
def test_a_round_keeps_a_new_summary_untracked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, calls: list[tuple[int, str]]
) -> None:
    monkeypatch.setenv(BACKOFF_ENV, "0")
    run = _round(tmp_path, calls)
    run.plant_summary(_ROUND_SUMMARY, committed=False)
    run.stage_summary()
    assert run.run("commit_run_summary") == Completed("not_committed")
    assert len(run.wrapper_calls) == len(calls)
    assert run.text == _ROUND_SUMMARY
    assert run.status == f"?? {_SUMMARY_REL}\n"


def test_a_round_logs_a_summary_it_could_not_unstage(tmp_path: Path) -> None:
    run = _round(tmp_path, [_REFUSED])
    run.plant_summary(_ROUND_SUMMARY, committed=False)
    run.stage_summary()
    (run.worktree / ".git" / "index.lock").touch()
    assert run.run("commit_run_summary") == Completed("not_committed")
    assert len(run.lines) == 2
    assert run.lines[1].startswith("D: the run summary was not put back: git ")
    assert run.text == _ROUND_SUMMARY
