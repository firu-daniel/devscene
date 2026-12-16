"""The rule this file exists to enforce: no failure of the run-complete step leaves `D` open but a
failed completion check, a function that failed outright and a tick that did not land.
`check_run_complete` answers `complete` for a passed check, and `incomplete` with the check's detail
and one narrated line naming every open entry and disagreeing phase for a failed one; a record it
cannot read is a `Failed`. `write_run_summary` narrates the script's section and answers `written`
only for a summary that differs from `HEAD`, and `not_written`, logged and observed, for a script
that failed. `commit_run_summary` makes one pushed `run-summary --flip D` commit and answers
`not_committed`, never a `Failed`, for a refused one, leaving no tracked summary dirty.
`tick_run_complete` makes the pushed `ledger-flip --entry D` commit, a refusal a `Failed`.
`RUN_COMPLETE_FUNCTIONS` binds exactly the shipped graph's functions.

The run copy, a git repository with the machine's `git` configuration shut out, carries a planted
ledger and `devscene.config.json`; the main checkout carries the commit wrapper, a bash script that
logs its argv, prints a planted return block and exits with a planted code per call, and a fake
`run-summary.sh` that writes a planted summary in the run copy and prints a planted answer. Every
expected value is a literal written from the task plan's rules, never taken from the output of the
code under test.

Deliberately not covered:
- The walk and the park: `tests/test_run_complete_run.py`.
- The real wrapper's `run-summary` and `ledger-flip` kinds: its own suite's.
- The real `run-summary.sh` and what the summary says: `devscene-run-report`'s suite's.
"""

import asyncio
import json
import os
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.observations import Observations, ObservationsTarget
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
_REFUSED: Final = (1, "error: refused\n")
_LOCKED: Final = (4, "error: a ref lock is held\n")
_REFUSED_CAUSE: Final = "commit-on-branch.sh --artifact run-summary exited 1: refused"


def _commit_return() -> tuple[int, str]:
    return 0, (
        "commit_sha: 1234567\n"
        "subject: chore: Record run summary for feat_x\n"
        "files_committed: 2\n"
        "plan_flipped: none\n"
        "ledger_flipped: - [x] D.      Run complete\n"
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


def _not_committed_entry(cause: str) -> str:
    return (
        "## The run summary was written but not committed\n"
        "- **category:** silent-failure\n"
        f"- **evidence:** {cause}\n"
        f"- **cost this run:** {_COST}\n\n"
    )


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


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
    ) -> None:
        """`calls` is one `(exit code, stdout)` per wrapper call, in order; `summary` is the fake
        `run-summary.sh`'s `(exit code, stdout, stderr)`, and `summary_body` what it writes."""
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
        self.functions = RunCompleteFunctions(
            repo_root=self.worktree,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            environ=dict(os.environ),
            narrate=self.lines.append,
            observations=self.observations,
        )

    def plant_summary(self, text: str, *, committed: bool) -> None:
        self.summary.parent.mkdir(parents=True, exist_ok=True)
        self.summary.write_text(text, encoding="utf-8")
        if committed:
            commit(self.worktree, [self.summary], "chore: Plant summary")

    def run(self, function: str) -> NodeResult:
        call = Call("node", function, MappingProxyType({}), MappingProxyType({}), (), ())
        return asyncio.run(self.functions.run(call))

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
