"""The rule this file exists to enforce: `host/graph_change.py` → `check_graphs` records the graphs'
digest in the ledger's `## Run mode` block and commits it through the wrapper's `graph-hash` kind
with no `--push` when no line is recorded; returns `unchanged` for an equal digest; parks a
changed one, committing nothing, until a person answers `continue` (every hashed flow's walk,
the old-layout walk and the records beside them discarded, the new digest recorded and
committed), `stop` (nothing written) or another word (a new park), a leading `Q<k>` label and the
word's decoration skipped first; retries a ref lock alone up to three attempts, and turns every
other commit failure into one commit park, never an exception, whose answer re-runs the
record-and-commit step alone.
`discard_walk` removes the named flows' walks and no other flow's, and needs none to exist.
`write_graph_hash` replaces the section's last line, inserts one before the next `## ` heading,
and refuses a ledger with no `## Run mode` heading with its exact message.

Every record is planted under `tmp_path`: the ledger with the task engine's `## Run mode` block,
the graph files, the clarification pairs and the walk's kept records at their path functions'
paths. The commit wrapper is a planted bash script that logs its argv, prints a planted return
block and exits with a planted code per call. Each expected digest is computed in this file from
the rule `records/graph_hash.py` states, and every expected text is a literal written from the
task plan's contract, never taken from the code under test.

Deliberately not covered:
- The real `commit-on-branch.sh`'s `graph-hash` kind: its own suite's.
- Reading the digest and the recorded line: `tests/test_graph_hash.py` and `tests/test_ledger.py`.
"""

import asyncio
import hashlib
import json
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.graph_change import (
    GraphGate,
    check_graphs,
    discard_walk,
    write_graph_hash,
)
from devscene_flow_host.host.printed_reads import printed_reads_path
from devscene_flow_host.host.refusals import refusals_path
from devscene_flow_host.host.revision_findings import revision_findings_path
from devscene_flow_host.host.store import legacy_walk_state_path, walk_state_path
from devscene_flow_host.records.errors import RecordError

_STATE_DIR: Final = "devscene"
_BRANCH: Final = "feat_x"
_FLOW: Final = "task_plan_writing"
_GRAPH: Final = {"flow": "task_plan_writing", "nodes": {"a": {"kind": "end"}}}
_OLD: Final = "sha256:" + "0" * 64
_LEDGER_HEAD: Final = (
    "# Flow progress — feat_x\n"
    "\n"
    "## Run mode\n"
    "Source: devscene/task_prompts/feat_x_task_prompt.md → `### Run mode`\n"
    "- skipped: none\n"
    "- phases: parity=false, qa=false, docs=false\n"
    "- remote-skipped: none\n"
)
_LEDGER_TAIL: Final = (
    "\n"
    "## Planning\n"
    "- [ ] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
    "- [ ] P1. Task plan converged\n"
)
_OK: Final = (
    "commit_sha: 1234567\nsubject: chore: Record graph hash for feat_x\nfiles_committed: 1\n"
)
_LANDED_WRONG: Final = "commit_sha: 1234567\nfiles_committed: 0\n"
_UNSTAGED: Final = "error: the ledger is not staged\n"
_LOCKED: Final = "error: a ref lock is held\n"
_CHANGE_FIRST: Final = "# The run's graphs changed since this run recorded them"
_COMMIT_FIRST: Final = "# The graph hash could not be committed"
_RAISED_BY: Final = "Raised by: graph-hash (script-driven planning)"


def _digest(graph: object) -> str:
    canonical = json.dumps(graph, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    payload = _FLOW.encode("utf-8") + b"\n" + canonical.encode("utf-8") + b"\n"
    return "sha256:" + hashlib.sha256(payload).hexdigest()


_NEW: Final = _digest(_GRAPH)


def _worktree(tmp_path: Path, *, recorded: str | None) -> Path:
    worktree = tmp_path / "worktree"
    ledger = worktree / "devscene" / "flow_progress" / "feat_x_progress.md"
    ledger.parent.mkdir(parents=True)
    line = "" if recorded is None else f"- graph-hash: {recorded}\n"
    ledger.write_text(_LEDGER_HEAD + line + _LEDGER_TAIL, encoding="utf-8")
    graph = worktree / "flows" / "task_plan_writing.graph.json"
    graph.parent.mkdir()
    graph.write_text(json.dumps(_GRAPH, indent=2), encoding="utf-8")
    return worktree


def _ledger(worktree: Path) -> str:
    path = worktree / "devscene" / "flow_progress" / "feat_x_progress.md"
    return path.read_text(encoding="utf-8")


def _plant_wrapper(tmp_path: Path, calls: list[tuple[int, str]]) -> Path:
    """One `(exit code, stdout)` per call, in order."""
    directory = tmp_path / "bin"
    directory.mkdir()
    for n, (code, stdout) in enumerate(calls, start=1):
        (directory / f"stdout_{n}.txt").write_text(stdout, encoding="utf-8")
        (directory / f"code_{n}.txt").write_text(f"{code}\n", encoding="utf-8")
    wrapper = directory / "commit-on-branch.sh"
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        "(IFS=$'\\t'; printf '%s\\n' \"$*\") >>\"$here/calls.log\"\n"
        'n="$(wc -l <"$here/calls.log" | tr -d " ")"\n'
        'cat "$here/stdout_$n.txt"\n'
        'exit "$(cat "$here/code_$n.txt")"\n',
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return wrapper


def _calls(wrapper: Path) -> list[str]:
    log = wrapper.parent / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _clarifications(worktree: Path) -> Path:
    return worktree / "devscene" / "clarifications" / "feat_x"


def _plant_pair(worktree: Path, index: int, first_line: str, answer: str) -> None:
    directory = _clarifications(worktree)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"question_{index}.md").write_text(
        f"{first_line}\n\n{_RAISED_BY}\n\n## Q1 — a question\n", encoding="utf-8"
    )
    (directory / f"answer_{index}.md").write_text(answer, encoding="utf-8")


def _question(worktree: Path, index: int) -> str:
    return (_clarifications(worktree) / f"question_{index}.md").read_text(encoding="utf-8")


def _tree(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def _check(
    worktree: Path, wrapper: Path, narration: list[str], monkeypatch: pytest.MonkeyPatch
) -> GraphGate:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    return asyncio.run(
        check_graphs(
            worktree=worktree,
            state_dir=_STATE_DIR,
            branch=_BRANCH,
            graphs=((_FLOW, worktree / "flows" / "task_plan_writing.graph.json"),),
            wrapper=wrapper,
            narrate=narration.append,
        )
    )


def _plant_walk_records(worktree: Path) -> list[Path]:
    paths = [
        walk_state_path(worktree, _STATE_DIR, _BRANCH, _FLOW),
        refusals_path(worktree, _STATE_DIR, _BRANCH),
        revision_findings_path(worktree, _STATE_DIR, _BRANCH),
        printed_reads_path(worktree, _STATE_DIR, _BRANCH),
    ]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}", encoding="utf-8")
    return paths


def _commit_park(digest: str, cause: str) -> str:
    return (
        "# The graph hash could not be committed\n"
        "\n"
        "Raised by: graph-hash (script-driven planning)\n"
        "\n"
        f"The graph hash `{digest}` could not be committed:\n"
        "\n"
        f"```text\n{cause}\n```\n"
        "\n"
        "The `- graph-hash:` line is written in the worktree's ledger but not committed. "
        "No phase has run.\n"
        "\n"
        "## Q1 — Re-run the graph-hash commit?\n"
        "\n"
        "Answer once the cause is cleared; any answer re-runs the record-and-commit step alone.\n"
    )


def test_no_line_records_the_digest_as_the_blocks_last_line_and_commits_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=None)
    wrapper = _plant_wrapper(tmp_path, [(0, _OK)])
    narration: list[str] = []
    gate = _check(worktree, wrapper, narration, monkeypatch)
    assert gate == GraphGate("recorded", _NEW, (), None)
    assert _ledger(worktree) == _LEDGER_HEAD + f"- graph-hash: {_NEW}\n" + _LEDGER_TAIL
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\tgraph-hash"]
    assert narration == [f"graph: recorded {_NEW}"]


def test_an_equal_digest_is_unchanged_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_NEW)
    wrapper = _plant_wrapper(tmp_path, [])
    before = _tree(worktree)
    gate = _check(worktree, wrapper, [], monkeypatch)
    assert gate == GraphGate("unchanged", _NEW, (), None)
    assert _tree(worktree) == before
    assert _calls(wrapper) == []


def test_a_changed_digest_with_no_answer_parks_and_commits_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_OLD)
    wrapper = _plant_wrapper(tmp_path, [])
    ledger_before = _ledger(worktree)
    narration: list[str] = []
    gate = _check(worktree, wrapper, narration, monkeypatch)
    assert gate == GraphGate("parked", _NEW, (), None)
    assert _question(worktree, 1) == (
        "# The run's graphs changed since this run recorded them\n"
        "\n"
        "Raised by: graph-hash (script-driven planning)\n"
        "\n"
        "The graphs this run drives changed since this run recorded them.\n"
        "\n"
        f"- recorded: `{_OLD}`\n"
        f"- now: `{_NEW}`\n"
        "\n"
        "The graph files hashed:\n"
        "\n"
        "- `flows/task_plan_writing.graph.json`\n"
        "\n"
        "Nothing has run: no phase started on the changed graphs.\n"
        "\n"
        "## Q1 — Continue on the new graphs, or stop the run?\n"
        "\n"
        "Answer `continue` to accept the new graphs: the saved walk is discarded, rebuilt from the "
        "ledger, and the new digest recorded. Answer `stop` to end the run.\n"
    )
    assert _ledger(worktree) == ledger_before
    assert _calls(wrapper) == []
    assert narration == [f"graph: changed from {_OLD} to {_NEW}; parked"]


def test_continue_discards_the_walk_and_records_the_new_digest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_OLD)
    records = _plant_walk_records(worktree)
    _plant_pair(worktree, 1, _CHANGE_FIRST, "\n  Continue please\n")
    wrapper = _plant_wrapper(tmp_path, [(0, _OK)])
    narration: list[str] = []
    gate = _check(worktree, wrapper, narration, monkeypatch)
    assert gate == GraphGate("accepted", _NEW, (1,), None)
    assert _ledger(worktree) == _LEDGER_HEAD + f"- graph-hash: {_NEW}\n" + _LEDGER_TAIL
    assert [path.exists() for path in records] == [False, False, False, False]
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\tgraph-hash"]
    assert narration == ["graph: changed; continuing on the new graphs, the saved walk discarded"]


def test_continue_discards_every_hashed_flows_walk_and_the_old_layout_walk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_OLD)
    setup = {"flow": "task_setup", "nodes": {"a": {"kind": "end"}}}
    (worktree / "flows" / "task_setup.graph.json").write_text(json.dumps(setup), encoding="utf-8")
    walks = [
        walk_state_path(worktree, _STATE_DIR, _BRANCH, "task_setup"),
        walk_state_path(worktree, _STATE_DIR, _BRANCH, _FLOW),
        legacy_walk_state_path(worktree, _STATE_DIR, _BRANCH),
    ]
    for path in walks:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}", encoding="utf-8")
    _plant_pair(worktree, 1, _CHANGE_FIRST, "continue\n")
    wrapper = _plant_wrapper(tmp_path, [(0, _OK)])
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    payload = b""
    for flow, graph in (("task_setup", setup), (_FLOW, _GRAPH)):
        canonical = json.dumps(graph, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        payload += flow.encode("utf-8") + b"\n" + canonical.encode("utf-8") + b"\n"
    digest = "sha256:" + hashlib.sha256(payload).hexdigest()
    narration: list[str] = []
    gate = asyncio.run(
        check_graphs(
            worktree=worktree,
            state_dir=_STATE_DIR,
            branch=_BRANCH,
            graphs=(
                ("task_setup", worktree / "flows" / "task_setup.graph.json"),
                (_FLOW, worktree / "flows" / "task_plan_writing.graph.json"),
            ),
            wrapper=wrapper,
            narrate=narration.append,
        )
    )
    assert gate == GraphGate("accepted", digest, (1,), None)
    assert [path.exists() for path in walks] == [False, False, False]
    assert walks[2] == worktree / "devscene" / ".flow_walker_state" / "feat_x.json"


def test_discard_walk_leaves_the_walk_of_a_flow_it_is_not_given(tmp_path: Path) -> None:
    named = walk_state_path(tmp_path, _STATE_DIR, _BRANCH, "user_review_fix_planning")
    other = walk_state_path(tmp_path, _STATE_DIR, _BRANCH, "user_review_setup")
    for path in (named, other):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}", encoding="utf-8")
    for _ in range(2):
        discard_walk(tmp_path, _STATE_DIR, _BRANCH, ["user_review_fix_planning"])
        assert (named.exists(), other.exists()) == (False, True)


def test_stop_returns_stop_with_its_detail_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_OLD)
    _plant_walk_records(worktree)
    _plant_pair(worktree, 1, _CHANGE_FIRST, "Stop.\n")
    wrapper = _plant_wrapper(tmp_path, [])
    before = _tree(worktree)
    gate = _check(worktree, wrapper, [], monkeypatch)
    assert gate == GraphGate(
        "stop",
        _NEW,
        (1,),
        f"the run's graphs changed ({_OLD} to {_NEW}) and the park was answered 'stop'",
    )
    assert _tree(worktree) == before
    assert _calls(wrapper) == []


def test_another_word_parks_again_quoting_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_OLD)
    _plant_pair(worktree, 1, _CHANGE_FIRST, "maybe\n")
    wrapper = _plant_wrapper(tmp_path, [])
    ledger_before = _ledger(worktree)
    gate = _check(worktree, wrapper, [], monkeypatch)
    assert gate == GraphGate("parked", _NEW, (1,), None)
    text = _question(worktree, 2)
    assert text.split("\n")[:3] == [_CHANGE_FIRST, "", _RAISED_BY]
    assert "neither `continue` nor `stop`:\n\n```text\nmaybe\n```\n" in text
    assert text.count("## Q") == 1
    assert _ledger(worktree) == ledger_before
    assert _calls(wrapper) == []


@pytest.mark.parametrize(
    ("answer", "kind"),
    [
        ("Q1: continue\n", "accepted"),
        ("Q1 — stop\n", "stop"),
        ("`continue`\n", "accepted"),
        ("**stop**\n", "stop"),
        ("Q1: maybe\n", "parked"),
    ],
)
def test_a_question_label_and_decoration_are_skipped_before_the_word(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answer: str, kind: str
) -> None:
    worktree = _worktree(tmp_path, recorded=_OLD)
    _plant_pair(worktree, 1, _CHANGE_FIRST, answer)
    wrapper = _plant_wrapper(tmp_path, [(0, _OK)])
    gate = _check(worktree, wrapper, [], monkeypatch)
    assert gate.kind == kind


def test_a_wrapper_exit_2_parks_with_the_commit_park(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=None)
    wrapper = _plant_wrapper(tmp_path, [(2, _UNSTAGED)])
    narration: list[str] = []
    gate = _check(worktree, wrapper, narration, monkeypatch)
    cause = "commit-on-branch.sh --artifact graph-hash exited 2: the ledger is not staged"
    assert gate == GraphGate("parked", _NEW, (), None)
    assert _question(worktree, 1) == _commit_park(_NEW, cause)
    assert _ledger(worktree) == _LEDGER_HEAD + f"- graph-hash: {_NEW}\n" + _LEDGER_TAIL
    assert narration == [f"graph: the graph-hash commit failed ({cause}); parked"]


def test_a_ref_lock_is_retried_alone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    worktree = _worktree(tmp_path, recorded=None)
    wrapper = _plant_wrapper(tmp_path, [(4, _LOCKED), (4, _LOCKED), (0, _OK)])
    gate = _check(worktree, wrapper, [], monkeypatch)
    assert gate == GraphGate("recorded", _NEW, (), None)
    assert len(_calls(wrapper)) == 3


def test_a_ref_lock_on_every_attempt_parks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    worktree = _worktree(tmp_path, recorded=None)
    wrapper = _plant_wrapper(tmp_path, [(4, _LOCKED), (4, _LOCKED), (4, _LOCKED)])
    gate = _check(worktree, wrapper, [], monkeypatch)
    cause = "commit-on-branch.sh --artifact graph-hash exited 4: a ref lock is held"
    assert gate == GraphGate("parked", _NEW, (), None)
    assert len(_calls(wrapper)) == 3
    assert _question(worktree, 1) == _commit_park(_NEW, cause)


def test_a_commit_that_landed_wrong_parks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    worktree = _worktree(tmp_path, recorded=None)
    wrapper = _plant_wrapper(tmp_path, [(0, _LANDED_WRONG)])
    gate = _check(worktree, wrapper, [], monkeypatch)
    assert gate == GraphGate("parked", _NEW, (), None)
    assert _question(worktree, 1) == _commit_park(_NEW, "commit_sha: 1234567 — files_committed: 0")


def test_continue_whose_commit_fails_parks_without_consuming_the_change_pair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_OLD)
    records = _plant_walk_records(worktree)
    _plant_pair(worktree, 1, _CHANGE_FIRST, "continue\n")
    wrapper = _plant_wrapper(tmp_path, [(2, _UNSTAGED)])
    gate = _check(worktree, wrapper, [], monkeypatch)
    assert gate == GraphGate("parked", _NEW, (), None)
    assert not records[0].exists()
    assert _question(worktree, 2).split("\n")[:3] == [_COMMIT_FIRST, "", _RAISED_BY]


def test_an_answered_commit_park_re_runs_the_commit_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_NEW)
    _plant_pair(worktree, 1, _COMMIT_FIRST, "done\n")
    wrapper = _plant_wrapper(tmp_path, [(0, _OK)])
    narration: list[str] = []
    gate = _check(worktree, wrapper, narration, monkeypatch)
    assert gate == GraphGate("recorded", _NEW, (1,), None)
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\tgraph-hash"]
    assert _ledger(worktree) == _LEDGER_HEAD + f"- graph-hash: {_NEW}\n" + _LEDGER_TAIL
    assert narration == [f"graph: recorded {_NEW}"]


def test_an_answered_commit_park_with_a_continue_still_answered_is_accepted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    worktree = _worktree(tmp_path, recorded=_NEW)
    _plant_pair(worktree, 1, _CHANGE_FIRST, "continue\n")
    _plant_pair(worktree, 2, _COMMIT_FIRST, "retry\n")
    wrapper = _plant_wrapper(tmp_path, [(0, _OK)])
    gate = _check(worktree, wrapper, [], monkeypatch)
    assert gate == GraphGate("accepted", _NEW, (2, 1), None)
    assert len(_calls(wrapper)) == 1


def test_write_graph_hash_replaces_the_last_line_in_place(tmp_path: Path) -> None:
    worktree = _worktree(tmp_path, recorded=_OLD)
    write_graph_hash(worktree, _STATE_DIR, _BRANCH, _NEW)
    assert _ledger(worktree) == _LEDGER_HEAD + f"- graph-hash: {_NEW}\n" + _LEDGER_TAIL


def test_write_graph_hash_inserts_before_the_next_heading(tmp_path: Path) -> None:
    worktree = _worktree(tmp_path, recorded=None)
    ledger = worktree / "devscene" / "flow_progress" / "feat_x_progress.md"
    ledger.write_text("## Run mode\n- skipped: none\n## Planning\n- [ ] P1. x\n", encoding="utf-8")
    write_graph_hash(worktree, _STATE_DIR, _BRANCH, _NEW)
    assert ledger.read_text(encoding="utf-8") == (
        f"## Run mode\n- skipped: none\n- graph-hash: {_NEW}\n## Planning\n- [ ] P1. x\n"
    )
    assert ledger.stat().st_mode & 0o777 == 0o644


def test_write_graph_hash_refuses_a_ledger_with_no_run_mode(tmp_path: Path) -> None:
    worktree = _worktree(tmp_path, recorded=None)
    ledger = worktree / "devscene" / "flow_progress" / "feat_x_progress.md"
    ledger.write_text("## Planning\n- [ ] P1. x\n", encoding="utf-8")
    with pytest.raises(RecordError) as raised:
        write_graph_hash(worktree, _STATE_DIR, _BRANCH, _NEW)
    assert str(raised.value) == (
        f"{ledger}: no '## Run mode' heading to record the graph hash under"
    )
