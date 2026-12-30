"""The rule this file exists to enforce: `TesterPromptBuilder` builds the tester's prompt exactly as
the plugin's core states it, less the credentials comment, for the test and the round the record
names; and `TesterExecutor` keeps a tester's return as that test's result only when the files it
names are that test's own and say the same, after moving away what an earlier tester of the test
left, and nothing else.

Every repository is planted under `tmp_path`; the graph and the plugin are this checkout's, read
only. Every expected value is a literal written from the core's `### E.1` block and the task plan's
rules, never taken from the output of the code under test.

Deliberately not covered:
- Which index `read_test_findings` refuses, and why: `test_test_findings.py` has it.
- How a file is put back and copied: `test_set_aside.py` has it.
"""

import asyncio
import hashlib
import os
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed, Dispatch, Failed, NodeResult, load_graph_file

# The modules, not their names: pytest would collect an imported `TesterExecutor`,
# `tester_heartbeat` or `TestResult` as a test.
from devscene_flow_host.host import test_dispatch as sent
from devscene_flow_host.host import test_results as kept
from devscene_flow_host.host.qa_scope import round_qa
from round_fixtures import commit, init_repo

_CHECKOUT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _CHECKOUT / "cli/templates/scripts/flows/task_interactive_tests.graph.json"
_FOLDER: Final = "state/qa_reviews/feat_x_qa_review_2"
_INDEX: Final = f"{_FOLDER}/qa_review_0_t3.md"
_FINDING: Final = f"{_FOLDER}/finding_t3_1.md"
_OTHERS_INDEX: Final = f"{_FOLDER}/qa_review_0_t1.md"
_ROUND_1_INDEX: Final = "state/qa_reviews/feat_x_qa_review/qa_review_0_t3.md"
_HEADING: Final = "## Phase 2 Readiness — Ordered Fix List"
_PASSED: Final = f"Test 3.\n\n{_HEADING}\n\nNo findings.\n"
_FAILED: Final = f"""Test 3.

{_HEADING}

1. [ ] **Finding 1** — One. _(layer: ui)_

## Must Fix

### 1. First
→ [finding_t3_1.md](feat_x_qa_review_2/finding_t3_1.md)
"""
_EARLIER: Final = kept.TestResult("blocked", {}, "No account.")
_DISPATCH: Final = Dispatch(
    node="test",
    agent="qa-tester",
    prompt_variant=None,
    counters={},
    round_number=None,
    converging=None,
    closed_round=(),
    passed=(),
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _store(root: Path) -> kept.RoundResultsStore:
    return kept.RoundResultsStore(root, "state", "feat_x")


def _due(root: Path, *, number: int = 2, current: int | None = 3) -> kept.RoundResults:
    held = kept.RoundResults(number, {1: _EARLIER}, (4,), current)
    _store(root).write(held)
    return held


# --- The prompt ----------------------------------------------------------------------------------


def _builder(root: Path) -> sent.TesterPromptBuilder:
    return sent.TesterPromptBuilder(
        load_graph_file(_GRAPH),
        plugin_dir=_CHECKOUT / "plugin",
        state_dir="state",
        branch="feat_x",
        store=_store(root),
        base_url=lambda: "http://localhost:3007",
    )


@pytest.mark.parametrize(("number", "suffix"), [(1, ""), (2, "_2")])
def test_the_tester_gets_the_cores_block_filled_without_its_comment(
    tmp_path: Path, number: int, suffix: str
) -> None:
    builder = _builder(tmp_path)
    _due(tmp_path, number=number)
    assert builder(_DISPATCH) == (
        "ui_test_index: state/ui_test_plans/feat_x_ui_test_plan.md\n"
        "ui_test_files_dir: state/ui_test_plans/feat_x/\n"
        "test_ids: 3\n"
        "base_url: http://localhost:3007\n"
        f"findings_folder: state/qa_reviews/feat_x_qa_review{suffix}/\n"
        "iteration: 0"
    )


def test_no_prompt_is_built_when_no_test_is_due(tmp_path: Path) -> None:
    builder = _builder(tmp_path)
    with pytest.raises(ValueError, match="^no interactive test is due$"):
        builder(_DISPATCH)
    _due(tmp_path, current=None)
    with pytest.raises(ValueError, match="^no interactive test is due$"):
        builder(_DISPATCH)


def test_the_heartbeat_names_the_test() -> None:
    assert sent.tester_heartbeat(12) == "[E · qa · test 12 · iter 0] → qa-tester"


def test_the_heartbeat_of_a_user_review_round_has_its_own_tag() -> None:
    assert sent.tester_heartbeat(3, round_qa(2)) == "[QA · qa · test 3 · iter 0] → qa-tester"


# --- The executor --------------------------------------------------------------------------------


class _Tester:
    """Notes the round's files each run starts from, then runs `act`."""

    def __init__(self, root: Path, act: Callable[[], object], result: NodeResult) -> None:
        self._root = root
        self._act = act
        self._result = result
        self.seen: list[str] = []

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self.seen = _round_files(self._root)
        self._act()
        return self._result


def _round_files(root: Path) -> list[str]:
    return sorted(path.name for path in (root / _FOLDER).glob("*"))


def _repo(root: Path) -> Path:
    init_repo(root)
    commit(root, [_write(root, "src/app.py", "old\n")], "one")
    return root


def _executor(
    root: Path,
    result: NodeResult,
    document: Mapping[str, object] | None = None,
    *,
    act: Callable[[], object] = lambda: None,
    owed: bool = False,
    narrated: list[str] | None = None,
) -> tuple[sent.TesterExecutor, _Tester]:
    tester = _Tester(root, act, result)
    executor = sent.TesterExecutor(
        tester,
        store=_store(root),
        documents={"test": document}.get,
        owed=lambda: owed,
        repo_root=root,
        state_dir="state",
        branch="feat_x",
        clean=lambda text: text.replace(f"{root}/", ""),
        narrate=(narrated if narrated is not None else []).append,
    )
    return executor, tester


def _plant(root: Path, index: str) -> None:
    _write(root, _INDEX, index)
    _write(root, _FINDING, "the finding\n")


@pytest.mark.parametrize("prefix", ["", "{root}/", "{resolved}/"])
@pytest.mark.parametrize(
    ("outcome", "index", "files"),
    [
        ("PASS", _PASSED, {_INDEX: _sha(_PASSED)}),
        ("FAIL", _FAILED, {_INDEX: _sha(_FAILED), _FINDING: _sha("the finding\n")}),
    ],
)
def test_a_pass_and_a_fail_are_stored_with_the_files_they_rest_on(
    tmp_path: Path, outcome: str, index: str, files: dict[str, str], prefix: str
) -> None:
    _repo(tmp_path / "real")
    root = tmp_path / "link"
    root.symlink_to(tmp_path / "real")
    _due(root)
    named = prefix.format(root=root, resolved=root.resolve()) + _INDEX
    result = Completed(outcome)
    executor, _ = _executor(root, result, {"findings_file": named}, act=lambda: _plant(root, index))
    assert asyncio.run(executor.run(_DISPATCH)) is result
    assert _store(root).read() == kept.RoundResults(
        2, {1: _EARLIER, 3: kept.TestResult(outcome, files)}, (4,), None
    )


def test_a_blocked_test_is_stored_with_its_own_cause(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _due(root)
    result = Completed("blocked")
    items = [{"test_id": 1, "cause": "Not this one."}, {"test_id": 3, "cause": "No peer."}]
    executor, _ = _executor(root, result, {"blocked_tests": items})
    assert asyncio.run(executor.run(_DISPATCH)) is result
    assert _store(root).read() == kept.RoundResults(
        2, {1: _EARLIER, 3: kept.TestResult("blocked", {}, "No peer.")}, (4,), None
    )


def test_a_blocker_stores_nothing_and_keeps_its_text(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    held = _due(root)
    result = Completed("blocker")
    executor, _ = _executor(root, result, {"blocker": "application not reachable"})
    assert executor.blocker() is None
    assert asyncio.run(executor.run(_DISPATCH)) is result
    assert executor.blocker() == "application not reachable"
    assert _store(root).read() == held


def test_a_failed_run_is_passed_on_and_stores_nothing(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    held = _due(root)
    result = Failed("undelivered", "limit")
    executor, _ = _executor(root, result)
    assert asyncio.run(executor.run(_DISPATCH)) is result
    assert _store(root).read() == held


@pytest.mark.parametrize(
    ("outcome", "index", "document", "cause"),
    [
        ("PASS", _PASSED, None, "it names no findings_file"),
        ("PASS", _PASSED, {"findings_file": _OTHERS_INDEX}, f"its findings_file is not {_INDEX}"),
        ("FAIL", _FAILED, {"findings_file": _ROUND_1_INDEX}, f"its findings_file is not {_INDEX}"),
        (
            "PASS",
            _PASSED,
            {"findings_file": f"/elsewhere/{_INDEX}"},
            f"its findings_file is not {_INDEX}",
        ),
        ("PASS", None, {"findings_file": _INDEX}, f"{_INDEX} was not written"),
        ("PASS", _FAILED, {"findings_file": _INDEX}, f"{_INDEX} lists a finding"),
        ("PASS", "No list.\n", {"findings_file": _INDEX}, f"{_INDEX}: no '{_HEADING}' section"),
        ("FAIL", _PASSED, {"findings_file": _INDEX}, f"{_INDEX}: lists no finding"),
        (
            "blocked",
            None,
            {"blocked_tests": [{"test_id": 1, "cause": "No account."}]},
            "blocked_tests has no item for this test",
        ),
        ("returned", None, {}, "the outcome is not one a tester has"),
    ],
)
def test_a_return_that_does_not_hold_is_infra_and_stores_nothing(
    tmp_path: Path,
    outcome: str,
    index: str | None,
    document: dict[str, object] | None,
    cause: str,
) -> None:
    root = _repo(tmp_path)
    held = _due(root)
    # Both wrong indices exist and would hold for the test and the round they belong to.
    _write(root, _OTHERS_INDEX, _PASSED)
    _write(root, _ROUND_1_INDEX, _PASSED)
    executor, _ = _executor(
        root,
        Completed(outcome),
        document,
        act=lambda: None if index is None else _plant(root, index),
    )
    result = asyncio.run(executor.run(_DISPATCH))
    assert result == Failed("infra", f"test 3: {outcome}, but {cause}")
    assert _store(root).read() == held


# --- The leftovers -------------------------------------------------------------------------------


def test_a_testers_leftovers_are_moved_away_before_the_next_goes_out(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _due(root)
    # Ignored files are leftovers too, and one as `HEAD` holds it is none.
    commit(root, [_write(root, f"{_FOLDER}/finding_t3_7.md", "committed\n")], "two")
    _write(root, ".gitignore", "finding_t3_1.md\n")
    _plant(root, _PASSED)
    stay = ("finding_t13_1.md", "finding_t3_note.md", "qa_review_0.md", "qa_review_0_t1.md")
    for name in stay:
        _write(root, f"{_FOLDER}/{name}", "stays\n")
    _write(root, _ROUND_1_INDEX, "stays\n")
    narrated: list[str] = []
    executor, tester = _executor(
        root, Completed("PASS"), {"findings_file": _INDEX}, narrated=narrated
    )

    # This tester writes nothing, so the index it names can only be the earlier one's.
    result = asyncio.run(executor.run(_DISPATCH))
    assert result == Failed("infra", f"test 3: PASS, but {_INDEX} was not written")
    assert tester.seen == sorted([*stay, "finding_t3_7.md"])
    assert (root / _ROUND_1_INDEX).read_text(encoding="utf-8") == "stays\n"

    (copies,) = (root / "state/scratch/set-aside-feat_x").iterdir()
    assert (copies / _INDEX).read_text(encoding="utf-8") == _PASSED
    assert (copies / _FINDING).read_text(encoding="utf-8") == "the finding\n"
    assert sum(path.is_file() for path in copies.rglob("*")) == 2
    assert narrated == [
        f"files an earlier tester of test 3 left were moved away: {_FINDING}, {_INDEX}; "
        f"what they held is kept in {copies.relative_to(root).as_posix()}"
    ]


def test_a_call_that_takes_an_owed_return_moves_no_file(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _due(root)
    _plant(root, _FAILED)
    narrated: list[str] = []
    result = Completed("FAIL")
    executor, tester = _executor(
        root, result, {"findings_file": _INDEX}, owed=True, narrated=narrated
    )
    assert asyncio.run(executor.run(_DISPATCH)) is result
    assert tester.seen == ["finding_t3_1.md", "qa_review_0_t3.md"]
    assert not (root / "state/scratch").exists()
    assert narrated == []
