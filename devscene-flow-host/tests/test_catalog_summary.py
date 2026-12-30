"""The rule this file exists to enforce: `CatalogSummary` writes a docs catalog run's section with
the main checkout's `run-summary.sh write-docs <branch>` and commits it in one pushed `run-summary`
commit, with two calls of the wrapper at most. It calls no script when the docs phase is off or
`HEAD` holds the section, and then makes no push either; otherwise it pushes the commits still
waiting before the script runs, and that push changes no answer. Whatever fails is one line, free of
machine paths, and an answer; nothing raises. After a failure a committed summary is back at its
`HEAD` bytes and nothing is staged, while a summary `HEAD` does not hold stays on disk, untracked.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out. `run-summary.sh` is a stub that appends the section once, or exits `2` when
`refuse` lies beside it. It and the `push-branch.sh` stub log to one file, `run-summary.sh` with the
number of commits `origin/feat_x` lacks. The commit wrapper is a stub that really commits the
summary and takes one action per call from `actions.txt`: `refuse` and `lock` stage the
file and commit nothing, `late` commits and then reports an error. Every expected value is a literal
written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The real script and the real wrapper: their own suites'.
- The graph nodes that call the two methods.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed

from devscene_flow_host.host.catalog_summary import CatalogSummary
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch
from round_fixtures import commit, git

_MODULE: Final = "devscene_flow_host.host.catalog_summary"
_SUMMARY: Final = "state/run_summaries/feat_x.md"
_EARLIER: Final = "# Run summary\n\n## Task run\n\n- rows: 3\n"
_SECTION: Final = "## Docs catalog run\n\n- documents: 2\n"
_WHOLE: Final = _EARLIER + _SECTION
_SECTION_LINES: Final = ["## Docs catalog run", "", "- documents: 2"]
_COMMITTED_LINE: Final = (
    "docs: run summary section committed: abc chore: Add run summary for feat_x"
)
_REFUSED_LINE: Final = (
    "docs: the run summary section was not committed: "
    "commit-on-branch.sh --artifact run-summary exited 1: state/run_summaries/feat_x.md is held"
)

_SCRIPT: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
echo "$* $PLANTED_MARK" >>"$here/script.log"
echo "summary $(git rev-list --count origin/feat_x..HEAD 2>/dev/null)" >>"$here/order.log"
if [ -e "$here/refuse" ]; then
  echo "- half" >>state/run_summaries/feat_x.md
  echo "run-summary: $PWD/state has an open entry" >&2
  exit 2
fi
file=state/run_summaries/feat_x.md
if grep -qx '## Docs catalog run' "$file" 2>/dev/null; then
  echo "unchanged: $file"
else
  mkdir -p state/run_summaries
  printf '## Docs catalog run\n\n- documents: 2\n' >>"$file"
  echo "written: $file"
fi
printf '## Docs catalog run\n\n- documents: 2\n'
"""

_WRAPPER: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
echo "$*" >>"$here/calls.log"
repo="$2"
file=state/run_summaries/feat_x.md
action="$(sed -n "$(($(wc -l <"$here/calls.log")))p" "$here/actions.txt")"
[ ! -e "$repo/$file" ] || git -C "$repo" add -- "$file"
case "$action" in
  refuse) echo "error: $repo/$file is held"; exit 1 ;;
  lock) echo "error: ref lock held"; exit 4 ;;
esac
if git -C "$repo" diff --cached --quiet; then
  echo "error: nothing to commit"
  exit 3
fi
git -C "$repo" -c user.name=r -c user.email=r@r commit -q -m planted
if [ "$action" = late ]; then echo "error: late"; exit 1; fi
echo "commit_sha: abc"
echo "subject: chore: Add run summary for feat_x"
echo "files_committed: 1"
echo "pushed: ${action:-yes}"
"""


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


class _Run:
    """A run copy on `feat_x` whose `HEAD` holds `summary`, or no summary for `None`, beside a main
    checkout that holds the two stubs."""

    def __init__(
        self,
        tmp_path: Path,
        summary: str | None = _EARLIER,
        *,
        docs: bool | None = True,
        actions: str = "",
    ) -> None:
        self.root = tmp_path / "copy"
        self.bin = tmp_path / "main" / "bin"
        self.bin.mkdir(parents=True)
        (tmp_path / "main" / "devscene.config.json").write_text(
            '{"defaultBranch": "dev", "scriptsDir": "bin"}', encoding="utf-8"
        )
        (self.bin / "run-summary.sh").write_text(_SCRIPT, encoding="utf-8")
        (self.bin / "commit-on-branch.sh").write_text(_WRAPPER, encoding="utf-8")
        (self.bin / "actions.txt").write_text(
            "".join(f"{action}\n" for action in actions.split()), encoding="utf-8"
        )
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "feat_x")
        config: dict[str, object] = {"defaultBranch": "dev", "stateDir": "state"}
        if docs is not None:
            config["phases"] = {"docs": docs}
        planted = [self.plant("devscene.config.json", json.dumps(config))]
        if summary is not None:
            planted.append(self.plant(_SUMMARY, summary))
        commit(self.root, planted, "chore: Plant")
        self.lines: list[str] = []
        self.observations = Observations()

    def plant(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def plant_push(self, answer: str, *, lands: bool = False) -> None:
        """A commit `origin/feat_x` lacks, and a `push-branch.sh` that prints `answer` and moves
        that ref to `HEAD` when it `lands`."""
        commit(self.root, [self.plant("change.txt", "x\n")], "chore: Change")
        git(self.root, "update-ref", "refs/remotes/origin/feat_x", "HEAD~1")
        (self.bin / "push.txt").write_text(f"{answer}\n", encoding="utf-8")
        (self.bin / "push-branch.sh").write_text(
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            'echo "push $*" >>"$here/order.log"\n'
            + ("git update-ref refs/remotes/origin/feat_x HEAD\n" if lands else "")
            + 'cat "$here/push.txt"\n',
            encoding="utf-8",
        )

    def answer(self, node: str) -> str:
        """One call, its object and the log new, as in a drive of its own."""
        self.lines = []
        summary = CatalogSummary(
            repo_root=self.root,
            main_repo=self.bin.parent,
            state_dir="state",
            branch="feat_x",
            environ={**os.environ, "PLANTED_MARK": "marked"},
            narrate=self.lines.append,
            observations=self.observations,
            latch=HeldPushLatch(),
        )
        result = asyncio.run({"write": summary.write, "commit": summary.commit}[node]())
        assert isinstance(result, Completed)
        return result.outcome

    def _log(self, name: str) -> list[str]:
        log = self.bin / name
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    @property
    def script_calls(self) -> list[str]:
        return self._log("script.log")

    @property
    def order(self) -> list[str]:
        """The pushes and the summary script's runs, in the order they ran."""
        return self._log("order.log")

    @property
    def commit_calls(self) -> list[str]:
        return self._log("calls.log")

    @property
    def commit_call(self) -> str:
        return f"--repo {self.root} --artifact run-summary --push"

    @property
    def commits(self) -> int:
        """The commits made after the planted one."""
        return int(git(self.root, "rev-list", "--count", "HEAD")) - 1

    def on_disk(self) -> str:
        return (self.root / _SUMMARY).read_text(encoding="utf-8")

    def at_head(self) -> str:
        return git(self.root, "show", f"HEAD:{_SUMMARY}")

    def status(self) -> str:
        return git(self.root, "status", "--porcelain", "--untracked-files=all")


# --- write --------------------------------------------------------------------------------------


@pytest.mark.parametrize("docs", [False, None])
def test_with_the_docs_phase_not_on_no_script_runs(tmp_path: Path, docs: bool | None) -> None:
    run = _Run(tmp_path, docs=docs)
    assert run.answer("write") == "nothing"
    assert run.script_calls == []
    assert run.lines == []
    assert run.on_disk() == _EARLIER


def test_a_section_at_head_is_left_alone(tmp_path: Path) -> None:
    run = _Run(tmp_path, _WHOLE)
    assert run.answer("write") == "nothing"
    assert run.script_calls == []
    assert run.lines == []


def test_a_line_that_only_starts_with_the_heading_is_no_section(tmp_path: Path) -> None:
    run = _Run(tmp_path, "## Docs catalog run notes\n")
    assert run.answer("write") == "written"
    assert run.script_calls == ["write-docs feat_x marked"]


def test_the_section_is_written_narrated_and_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.answer("write") == "written"
    assert run.script_calls == ["write-docs feat_x marked"]
    assert run.lines == _SECTION_LINES
    assert run.answer("commit") == "committed"
    assert run.commit_calls == [run.commit_call]
    assert run.at_head() == _WHOLE
    assert run.status() == ""
    assert run.lines == [_COMMITTED_LINE]


def test_the_waiting_commits_are_pushed_before_the_section_is_written(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant_push("push-branch.sh: pushed feat_x to origin", lands=True)
    assert run.answer("write") == "written"
    assert run.order == [f"push --hold-workflows {run.root}", "summary 0"]


def test_a_push_that_is_held_leaves_the_section_written_and_says_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant_push("push-branch.sh: holding the push: the commits to send change a workflow file")
    assert run.answer("write") == "written"
    assert run.order == [f"push --hold-workflows {run.root}", "summary 1"]
    assert run.lines == _SECTION_LINES


@pytest.mark.parametrize(("summary", "docs"), [(_WHOLE, True), (_EARLIER, False)])
def test_a_section_that_is_not_owed_makes_no_push(tmp_path: Path, summary: str, docs: bool) -> None:
    run = _Run(tmp_path, summary, docs=docs)
    run.plant_push("push-branch.sh: pushed feat_x to origin", lands=True)
    assert run.answer("write") == "nothing"
    assert run.order == []


def test_a_section_an_ended_drive_left_on_disk_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_SUMMARY, _WHOLE)
    assert run.answer("write") == "written"
    assert run.on_disk() == _WHOLE
    assert run.lines == _SECTION_LINES
    assert run.answer("commit") == "committed"
    assert run.at_head() == _WHOLE


def test_a_script_that_refuses_is_one_line_and_the_summary_is_put_back(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    (run.bin / "refuse").touch()
    assert run.answer("write") == "not_written"
    assert run.lines == [
        "docs: the run summary section was not written: "
        "run-summary.sh write-docs exited 2: run-summary: state has an open entry"
    ]
    assert run.on_disk() == _EARLIER
    assert run.status() == ""


def test_a_missing_script_is_one_line(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    (run.bin / "run-summary.sh").unlink()
    assert run.answer("write") == "not_written"
    assert len(run.lines) == 1
    assert run.lines[0].startswith(
        "docs: the run summary section was not written: run-summary.sh write-docs exited 127: "
    )
    assert str(tmp_path) not in run.lines[0]


def test_an_unreadable_configuration_is_one_line(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant("devscene.config.json", "{")
    assert run.answer("write") == "not_written"
    assert run.lines == [
        "docs: the run summary section was not written: devscene.config.json: not valid JSON"
    ]
    assert run.script_calls == []


# --- commit -------------------------------------------------------------------------------------


@pytest.mark.parametrize("action", ["refuse", "lock"])
def test_a_refused_commit_is_tried_once_more(tmp_path: Path, action: str) -> None:
    run = _Run(tmp_path, actions=action)
    run.plant(_SUMMARY, _WHOLE)
    assert run.answer("commit") == "committed"
    assert run.commit_calls == [run.commit_call] * 2
    assert run.commits == 1
    assert run.lines == [_COMMITTED_LINE]


def test_a_commit_refused_twice_leaves_a_committed_summary_at_head(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="refuse refuse")
    run.plant(_SUMMARY, _WHOLE)
    assert run.answer("commit") == "not_committed"
    assert run.commit_calls == [run.commit_call] * 2
    assert run.commits == 0
    assert run.on_disk() == _EARLIER
    assert run.status() == ""
    assert run.lines == [_REFUSED_LINE]


def test_a_new_summary_refused_twice_stays_untracked_for_the_next_launch(tmp_path: Path) -> None:
    run = _Run(tmp_path, None, actions="refuse refuse")
    assert run.answer("write") == "written"
    assert run.answer("commit") == "not_committed"
    assert run.on_disk() == _SECTION
    assert run.status() == f"?? {_SUMMARY}\n"
    assert run.lines == [_REFUSED_LINE]
    assert run.answer("write") == "written"
    assert run.answer("commit") == "committed"
    assert run.at_head() == _SECTION


def test_a_commit_that_landed_behind_an_error_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="late")
    run.plant(_SUMMARY, _WHOLE)
    assert run.answer("commit") == "committed"
    assert len(run.commit_calls) == 1
    assert run.at_head() == _WHOLE
    assert run.lines == [
        "docs: the run-summary commit landed although the commit wrapper reported an error"
    ]


def test_a_commit_run_again_after_it_landed_is_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path, _WHOLE)
    assert run.answer("commit") == "committed"
    assert run.commits == 0


def test_a_commit_without_the_section_is_not_committed(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.answer("commit") == "not_committed"
    assert run.lines == [
        "docs: the run summary section was not committed: "
        "HEAD holds no such section after the commit"
    ]


def test_a_push_that_failed_changes_no_answer(tmp_path: Path) -> None:
    run = _Run(tmp_path, actions="failed")
    run.plant(_SUMMARY, _WHOLE)
    assert run.answer("commit") == "committed"
    assert run.lines == [_COMMITTED_LINE, "docs: the push did not land: failed"]


def test_a_main_checkout_with_no_configuration_is_one_line(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_SUMMARY, _WHOLE)
    (run.bin.parent / "devscene.config.json").unlink()
    assert run.answer("commit") == "not_committed"
    assert len(run.lines) == 1
    assert run.lines[0].startswith("docs: the run summary section was not committed: ")
    assert str(tmp_path) not in run.lines[0]
    assert run.on_disk() == _EARLIER


def test_a_summary_that_cannot_be_put_back_is_one_more_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def full(repo_root: Path, rel: str) -> bool:
        raise OSError("no space left")

    run = _Run(tmp_path, actions="refuse refuse")
    run.plant(_SUMMARY, _WHOLE)
    monkeypatch.setattr(f"{_MODULE}.put_back_to_head", full)
    assert run.answer("commit") == "not_committed"
    assert run.lines == [_REFUSED_LINE, "docs: the run summary was not put back: no space left"]
    assert git(run.root, "diff", "--cached", "--name-only") == ""
