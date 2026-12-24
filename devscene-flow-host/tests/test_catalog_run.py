"""The rule this file exists to enforce: `host/catalog_run.py` → `run_catalog_row` drives the
`docs_catalog_documents` graph to one of its exits, and answers `handed_off` when no entry is open
and `unfinished` when an entry was left open. A document, the `INDEX` last, is written, reviewed and
committed with its box ticked; a writer's blocker leaves the box open. A drive paused between two
steps goes on at the next one, no step is exempt from the job's time check, and an unanswered park
of this graph stays parked with no session. A pause names the phase `docs`, a STOP the docs engine's
re-entry command.
A writer's parity gaps are kept only with `phases.parity` on.

The graph is the real `cli/templates/scripts/flows/docs_catalog_documents.graph.json` and the plugin
the real `plugin/`, both read only. The run copy, a git repository with the machine's `git`
configuration shut out, and the main checkout are planted under `tmp_path`. The agents are
`fake_planning_agent`'s. The commit wrapper is a stub that really commits the checklist and its
`--path` files. Every expected value is a literal written from the task plan's rules, never taken
from the output of the code under test.

Deliberately not covered:
- Each function's own work: `tests/test_next_catalog_entry.py`, `tests/test_catalog_commits.py` and
  `tests/test_catalog_summary.py`.
- The prompts and the answers: `tests/test_catalog_dispatch.py` and
  `tests/test_docs_documents_dispatch.py`.
- The entry rules and halts every row shares: `tests/test_single_row.py`.
"""

import asyncio
import json
import os
import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Completed, load_graph_file

import fake_planning_agent
from devscene_flow_host.host.catalog_dispatch import CatalogState
from devscene_flow_host.host.catalog_run import (
    CATALOG_FUNCTIONS,
    CatalogFunctions,
    run_catalog_row,
)
from devscene_flow_host.host.docs_progress import DocsProgressStore
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "docs_catalog_documents.graph.json"
)
_PLUGIN_DIR: Final = _ROOT / "plugin"
_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_GAPS: Final = "state/docs_catalog/parity_gaps.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_GUIDE_REL: Final = "docs/guide.md"
_GUIDE_TEXT: Final = "# The Guide\n"
_OPEN: Final = (
    "# Docs\n\n"
    "- [ ] `guide` · feature · docs/guide.md\n"
    "      title: The Guide\n"
    "      entry: usecases: guide\n"
    "- [ ] `INDEX` · concept · docs/INDEX.md\n"
    "      title: Index\n"
    "      entry: every document\n"
)
_TICKED: Final = _OPEN.replace("- [ ] `guide`", "- [x] `guide`")
_ALL_TICKED: Final = _OPEN.replace("- [ ]", "- [x]")
_INDEX_REL: Final = "docs/INDEX.md"
_INDEX_TEXT: Final = "# main Docs Index\n"
_WRITTEN: Final = {"outcome": "written", "doc_path": _GUIDE_REL, "parity_gaps": ["no undo"]}
_WRITTEN_ENTRY: Final = {"return": _WRITTEN, "writes": {_GUIDE_REL: _GUIDE_TEXT}}
_PASS_ENTRY: Final = {
    "return": {
        "outcome": "PASS",
        "findings_file": "state/docs_catalog/reviews/guide/review_0.md",
        "summary": "accurate",
    }
}
_INDEX_WRITTEN_ENTRY: Final = {
    "return": {"outcome": "written", "doc_path": _INDEX_REL, "parity_gaps": ["no search"]},
    "writes": {_INDEX_REL: _INDEX_TEXT},
}
_INDEX_PASS_ENTRY: Final = {
    "return": {
        "outcome": "PASS",
        "findings_file": "state/docs_catalog/reviews/index/review_0.md",
        "summary": "complete",
    }
}
_BLOCKER_ENTRY: Final = {
    "return": {"outcome": "blocker", "blocker": "src/guide.py: refused"},
    "writes": {_GUIDE_REL: "# Half a gui"},
}
_COMMIT_CALL: Final = (
    "--artifact docs-catalog-document --path docs/guide.md "
    "--path state/docs_catalog/needs_review.md --path state/docs_catalog/parity_gaps.md "
    "--path state/docs_catalog/reviews/guide --push"
)
_INDEX_COMMIT_CALL: Final = (
    "--artifact docs-catalog-document --path docs/INDEX.md "
    "--path state/docs_catalog/needs_review.md --path state/docs_catalog/parity_gaps.md "
    "--path state/docs_catalog/reviews/index --push"
)

# Called as `--repo <worktree> --artifact <kind> …`.
_WRAPPER: Final = r"""#!/usr/bin/env bash
echo "${*:3}" >>"$(dirname "$0")/calls.log"
cd "$2" || exit 1
git add -- state/docs_catalog/feat_x_docs.md
previous=""
for word in "$@"; do
  if [ "$previous" = --path ] && [ -e "$word" ]; then git add -- "$word"; fi
  previous="$word"
done
git -c user.name=r -c user.email=r@r commit -q -m planted >&2 || exit 1
echo "commit_sha: abc"
echo "subject: docs: The Guide"
echo "files_committed: $(git show --name-only --format= HEAD | wc -l | tr -d ' ')"
echo "pushed: yes"
"""


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Row:
    """A run copy on `feat_x` whose `HEAD` holds the checklist with `guide` open, `returns` the
    docs-writer's script and `reviews` the docs-reviewer's, one entry per session."""

    def __init__(
        self,
        tmp_path: Path,
        returns: Sequence[Mapping[str, object]] = (),
        reviews: Sequence[Mapping[str, object]] = (),
        *,
        parity: bool = False,
    ) -> None:
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        (tmp_path / "scratch").mkdir()
        config = json.dumps(
            {
                "defaultBranch": "dev",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"docs": True, "parity": parity},
                "docs": {"root": "docs"},
            }
        )
        (self.main / "bin").mkdir(parents=True)
        (self.main / "devscene.config.json").write_text(config, encoding="utf-8")
        wrapper = self.main / "bin" / "commit-on-branch.sh"
        wrapper.write_text(_WRAPPER, encoding="utf-8")
        wrapper.chmod(0o755)
        self.worktree.mkdir()
        git(self.worktree, "init", "-q", "-b", "feat_x")
        planted = [
            self.plant("devscene.config.json", config),
            self.plant(_CHECKLIST, _OPEN),
        ]
        commit(self.worktree, planted, "chore: Plant")
        self._calls_log = tmp_path / "calls.jsonl"
        self._command = fake_planning_agent.plant(
            tmp_path,
            {
                "calls_log": str(self._calls_log),
                "returns": {
                    "docs-writer": [dict(r) for r in returns],
                    "docs-reviewer": [dict(r) for r in reviews],
                },
            },
        )
        self.lines: list[str] = []

    def plant(self, rel: str, text: str) -> Path:
        path = self.worktree / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def drive(self, *, plugin_dir: Path = _PLUGIN_DIR, deadline: str = "") -> RowOutcome:
        self.lines = []
        request = RowRequest(
            branch="feat_x",
            worktree=self.worktree,
            main_repo=self.main,
            state_dir="state",
            graph=_GRAPH,
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.lines.append,
            environ={
                **os.environ,
                "HARNESS_JOB_DEADLINE_EPOCH": deadline,
                "HOME": str(self._tmp_path / "home"),
            },
            plugin_dir=plugin_dir,
            plugin_dir_added=False,
            command=self._command,
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_catalog_row(request))

    def drive_without_plugin(self, *, deadline: str = "") -> RowOutcome:
        """Building the `ClaudeExecutor` would fail here, since it reads the plugin."""
        return self.drive(plugin_dir=self._tmp_path / "no-plugin", deadline=deadline)

    def sessions(self) -> list[object]:
        return [call["agent"] for call in fake_planning_agent.read_calls(self._calls_log)]

    def commits(self) -> list[str]:
        log = self.main / "bin" / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    def read(self, rel: str) -> str:
        return (self.worktree / rel).read_text(encoding="utf-8")

    def at_head(self, rel: str) -> str:
        return git(self.worktree, "show", f"HEAD:{rel}")


# --- the ends -----------------------------------------------------------------------------------


def test_a_document_is_written_reviewed_and_committed_with_its_tick(tmp_path: Path) -> None:
    returns = [_WRITTEN_ENTRY, _INDEX_WRITTEN_ENTRY]
    row = _Row(tmp_path, returns, [_PASS_ENTRY, _INDEX_PASS_ENTRY])
    assert row.drive() == RowOutcome("handed_off")
    assert row.sessions() == ["docs-writer", "docs-reviewer"] * 2
    assert row.commits() == [_COMMIT_CALL, _INDEX_COMMIT_CALL]
    assert git(row.worktree, "show", f"HEAD~1:{_CHECKLIST}") == _TICKED
    assert row.at_head(_CHECKLIST) == _ALL_TICKED
    assert row.at_head(_GUIDE_REL) == _GUIDE_TEXT
    assert row.lines[:2] == [
        "[docs · write · iter 0] → docs-writer",
        "docs: docs target guide: docs/guide.md",
    ]
    assert "docs: docs target guide committed: abc docs: The Guide" in row.lines


def test_a_writers_blocker_leaves_the_entry_open_and_the_run_unfinished(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_BLOCKER_ENTRY])
    assert row.drive() == RowOutcome("unfinished")
    assert row.sessions() == ["docs-writer"]
    assert row.commits() == []
    assert row.read(_CHECKLIST) == _OPEN
    assert not (row.worktree / _GUIDE_REL).exists()
    assert row.lines[-1] == "docs: entry guide stays open: src/guide.py: refused"


def test_a_checklist_with_only_the_index_open_writes_reviews_and_commits_it(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_INDEX_WRITTEN_ENTRY], [_INDEX_PASS_ENTRY])
    row.plant(_CHECKLIST, _TICKED)
    assert row.drive() == RowOutcome("handed_off")
    assert row.sessions() == ["docs-writer", "docs-reviewer"]
    assert row.commits() == [_INDEX_COMMIT_CALL]
    assert row.at_head(_CHECKLIST) == _ALL_TICKED
    assert row.at_head(_INDEX_REL) == _INDEX_TEXT


def test_an_index_writers_blocker_leaves_the_run_unfinished(tmp_path: Path) -> None:
    blocked = {
        "return": {"outcome": "blocker", "blocker": "docs/guide.md: refused"},
        "writes": {_INDEX_REL: "# Half an ind"},
    }
    row = _Row(tmp_path, [blocked])
    row.plant(_CHECKLIST, _TICKED)
    assert row.drive() == RowOutcome("unfinished")
    assert row.sessions() == ["docs-writer"]
    assert row.commits() == []
    assert row.read(_CHECKLIST) == _TICKED
    assert not (row.worktree / _INDEX_REL).exists()
    assert row.lines[-1] == "docs: entry index stays open: docs/guide.md: refused"


def test_a_checklist_with_no_open_entry_hands_off_with_no_session(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.plant(_CHECKLIST, _ALL_TICKED)
    assert row.drive_without_plugin() == RowOutcome("handed_off")
    assert row.sessions() == []
    assert row.commits() == []


@pytest.mark.parametrize("parity", [True, False])
def test_parity_gaps_are_kept_only_with_the_parity_phase_on(tmp_path: Path, parity: bool) -> None:
    returns = [_WRITTEN_ENTRY, _INDEX_WRITTEN_ENTRY]
    row = _Row(tmp_path, returns, [_PASS_ENTRY, _INDEX_PASS_ENTRY], parity=parity)
    assert row.drive() == RowOutcome("handed_off")
    assert (row.worktree / _GAPS).exists() is parity
    if parity:
        assert row.at_head(_GAPS) == "## guide\n- no undo\n\n## index\n- no search\n"


# --- the stops ----------------------------------------------------------------------------------


def test_a_drive_paused_after_the_write_goes_on_at_the_review(tmp_path: Path) -> None:
    pausing = {"return": _WRITTEN, "writes": {_GUIDE_REL: _GUIDE_TEXT, "state/PAUSE": ""}}
    row = _Row(tmp_path, [pausing, _INDEX_WRITTEN_ENTRY], [_PASS_ENTRY, _INDEX_PASS_ENTRY])
    assert row.drive() == RowOutcome("pause")
    assert row.sessions() == ["docs-writer"]
    assert "- phase: docs\n- next step: call review\n" in row.read("state/PAUSE_PROGRESS.md")

    (row.worktree / "state" / "PAUSE").unlink(missing_ok=True)
    assert row.drive() == RowOutcome("handed_off")
    assert row.sessions() == ["docs-writer", "docs-reviewer"] * 2
    assert row.at_head(_CHECKLIST) == _ALL_TICKED


def test_too_little_time_for_a_dispatch_is_a_budget_stop_before_it(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    # A call is estimated at 60 seconds and a dispatch at 960.
    deadline = str(int(time.time()) + 600)
    assert row.drive_without_plugin(deadline=deadline) == RowOutcome("budget")
    assert row.sessions() == []
    assert "- phase: docs\n- next step: call write; 960s needed, " in row.read(
        "state/PAUSE_PROGRESS.md"
    )


def test_the_first_step_is_not_exempt_from_the_time_check(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.drive_without_plugin(deadline="1") == RowOutcome("budget")
    assert "- next step: call next; 60s needed, 0s left " in row.read("state/PAUSE_PROGRESS.md")


def test_a_stop_names_the_docs_engines_command(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.plant("state/STOP", "")
    assert row.drive_without_plugin() == RowOutcome("stop")
    assert row.lines == [
        "Halted by STOP file at state/STOP. Delete the file and re-run "
        "/devscene:branch-start-docs-autonomous to continue."
    ]


def test_an_unanswered_park_of_this_graph_stays_parked(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    question = (
        "# A call failed\n\nRaised by: docs_catalog_documents save (script-driven planning)\n"
    )
    row.plant(f"{_CLARIFICATIONS}/question_1.md", question)
    assert row.drive_without_plugin() == RowOutcome("park")
    assert row.lines == ["PARKED: feat_x — the park at save is still unanswered; no node ran"]
    assert row.sessions() == []
    assert row.read(_CHECKLIST) == _OPEN


# --- the function host --------------------------------------------------------------------------


def test_the_table_holds_each_functions_step_mode_outcome() -> None:
    assert dict(CATALOG_FUNCTIONS) == {
        "next_catalog_entry": "write",
        "commit_catalog_entry": "committed",
        "leave_catalog_entry": "left",
        "write_catalog_summary": "written",
        "commit_catalog_summary": "committed",
    }


def _functions(worktree: Path, main: Path, lines: list[str]) -> CatalogFunctions:
    return CatalogFunctions(
        repo_root=worktree,
        main_repo=main,
        state_dir="state",
        branch="feat_x",
        environ={"PATH": os.environ["PATH"]},
        state=CatalogState(),
        progress=DocsProgressStore(worktree, "state", "feat_x"),
        narrate=lines.append,
        observations=Observations(),
        latch=HeldPushLatch(),
    )


def _call(function: str) -> Call:
    return Call(node="x", function=function, args={}, counters={}, closed_round=(), passed=())


def test_the_summary_functions_reach_the_script_and_the_wrapper(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    script = row.main / "bin" / "run-summary.sh"
    script.write_text(
        '#!/usr/bin/env bash\necho "written: x"\necho "$*, home ${HOME:-unset}"\n',
        encoding="utf-8",
    )
    lines: list[str] = []
    functions = _functions(row.worktree, row.main, lines)
    assert functions.provides("write_catalog_summary")
    assert functions.provides("commit_catalog_summary")
    assert asyncio.run(functions.run(_call("write_catalog_summary"))) == Completed("written")
    # The environment is the one the functions were given, which holds no HOME.
    assert lines == ["write-docs feat_x, home unset"]
    result = asyncio.run(functions.run(_call("commit_catalog_summary")))
    assert result == Completed("not_committed")
    assert row.commits() == ["--artifact run-summary --push"] * 2


def test_an_unknown_function_is_refused(tmp_path: Path) -> None:
    functions = _functions(tmp_path, tmp_path, [])
    assert functions.provides("leave_catalog_entry")
    assert not functions.provides("tick_docs_survey")
    with pytest.raises(LookupError, match="provides no function 'tick_docs_survey'"):
        asyncio.run(functions.run(_call("tick_docs_survey")))
