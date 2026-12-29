"""The one dispatch of the interactive tests' graph, a task run's or a user-review round's:
`TesterPromptBuilder`, its `AgentPromptBuilder`; `tester_heartbeat`, whose tag is the `QaScope`'s;
`clear_leftovers`; and `TesterExecutor`, a `graphscene.Executor` over an inner one that keeps what a
tester returned as its test's result.

The rule: the test is the round's record's `current` (`host/test_results.py`), and none is a
`ValueError`.
- `TesterPromptBuilder` cuts the tester's block at construction, raising as
  `host/docs_survey_dispatch.py` → `dispatch_block` does, and fills its tokens in one pass. The
  block's `# test_credentials` comment line is left out: the tester reads the credentials itself.
- `clear_leftovers` moves away what a cut or refused tester left of one test: each file in the
  round's folder that is that test's by `is_test_file` and is not as `HEAD` holds it, an ignored
  one included. `host/set_aside.py` → `set_aside` keeps the copies, whose folder is narrated.
- `TesterExecutor` clears them before every run, a retry included, except while a return is `owed`:
  the files are then the ones that return is about.
- A return holds when:
  - `PASS`: `findings_file` names this test's index in this round's folder, absolute or
    repo-relative, and that index is on disk and lists no finding;
  - `FAIL`: it names that index too, and `read_test_findings` reads it;
  - `blocked`: `blocked_tests` has an item for this test, with a cause.
- A return that holds is stored, and `current` cleared, before the result is passed on, so the saved
  walk never moves past a tester without its result.
- `blocker` stores nothing. Its text is `TesterExecutor.blocker()`, for the caller's question.
- Any other return is `Failed("infra", …)`, whose reason has passed `clean`, the caller's
  machine-path cleaner, since a question may commit it. A `Failed` is passed on unchanged.

Deliberately not covered:
- Choosing `current`, and committing any file of a test: the round's functions'.
- Whether `must_fix_count` agrees with the index.
- A test's index that `HEAD` already holds in this round's folder, which is there when a committed
  pass was opened again by hand: a tester that writes none is judged by that one.
- A leftover a git filter applies to: `set_aside` refuses it with a `ValueError`, which propagates.
- A round's folder that is, or stands below, a symbolic link: nothing in it is moved.
"""

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path, PurePosixPath
from typing import Final

from graphscene import Completed, Dispatch, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.docs_survey_dispatch import dispatch_block
from devscene_flow_host.host.loop_prompts import (
    FAIL_OUTCOME,
    FINDINGS_FILE_FIELD,
    PASS_OUTCOME,
    render_loop_template,
)
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.qa_scope import TASK_QA, QaScope
from devscene_flow_host.host.set_aside import set_aside
from devscene_flow_host.host.test_findings import read_test_findings
from devscene_flow_host.host.test_results import (
    BLOCKED_OUTCOME,
    RoundResults,
    RoundResultsStore,
    TestResult,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.text import encodable_line
from devscene_flow_host.records.ui_test_rounds import (
    is_test_file,
    test_index_path,
    test_round_folder,
)

TEST_NODE: Final = "test"
UI_TEST_INDEX_PATH: Final = "ui_test_index"
UI_TEST_FILES_PATH: Final = "ui_test_files"
BLOCKER_OUTCOME: Final = "blocker"

TESTER_HEARTBEAT: Final = "[{tag} · qa · test {test} · iter 0] → qa-tester"
LEFTOVERS_LINE: Final = (
    "files an earlier tester of test {test} left were moved away: {paths}; "
    "what they held is kept in {folder}"
)
NO_TEST_DUE: Final = "no interactive test is due"

# Every round of a typed run has its own folder, so no index name ever counts past 0.
_ITERATION: Final = "0"
_CREDENTIALS_COMMENT: Final = "# test_credentials"
_BLOCKED_TESTS_FIELD: Final = "blocked_tests"
_BLOCKER_FIELD: Final = "blocker"


def tester_heartbeat(test: int, scope: QaScope = TASK_QA) -> str:
    return TESTER_HEARTBEAT.format(tag=scope.heartbeat_tag, test=test)


class TesterPromptBuilder:
    """`base_url` is asked at each call, because the server may start after construction."""

    def __init__(
        self,
        graph: FlowGraph,
        *,
        plugin_dir: Path,
        state_dir: str,
        branch: str,
        store: RoundResultsStore,
        base_url: Callable[[], str],
    ) -> None:
        self._state_dir = state_dir
        self._branch = branch
        self._store = store
        self._base_url = base_url
        self._index = render_path(graph.paths[UI_TEST_INDEX_PATH], state_dir, branch)
        self._files = render_path(graph.paths[UI_TEST_FILES_PATH], state_dir, branch)
        block = dispatch_block(graph, plugin_dir, TEST_NODE, builder="TesterPromptBuilder")
        self._block = "\n".join(
            line for line in block.split("\n") if not line.startswith(_CREDENTIALS_COMMENT)
        )

    def __call__(self, dispatch: Dispatch) -> str:
        if dispatch.node != TEST_NODE:
            raise ValueError(f"the tester's prompt is not node '{dispatch.node}''s")
        held, test = _due(self._store)
        folder = test_round_folder(self._state_dir, self._branch, held.round)
        values = {
            "ui_test_index": self._index,
            "ui_test_files_dir": self._files,
            "N": str(test),
            "base_url": self._base_url(),
            "qa_review_findings_dir": f"{folder}/",
            "iteration": _ITERATION,
        }
        return render_loop_template(self._block, values)


def clear_leftovers(
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    round_number: int,
    test: int,
    narrate: Callable[[str], None],
) -> None:
    folder = test_round_folder(state_dir, branch, round_number)
    directory = repo_root / folder
    if not directory.is_dir():
        return
    left = [
        f"{folder}/{path.name}"
        for path in sorted(directory.iterdir())
        if is_test_file(path.name, test) and _is_left_over(repo_root, folder, path)
    ]
    copies = set_aside(repo_root, state_dir, branch, left)
    if copies is not None:
        narrate(LEFTOVERS_LINE.format(test=test, paths=", ".join(left), folder=copies))


def _is_left_over(repo_root: Path, folder: str, path: Path) -> bool:
    if path.is_symlink():
        return True
    if not path.is_file():
        return False
    return path.read_bytes() != committed_bytes(repo_root, f"{folder}/{path.name}")


class TesterExecutor:
    """`documents` is the sessions' `return_document`. `owed` tells whether the tester's return is
    there to be taken."""

    def __init__(
        self,
        inner: Executor,
        *,
        store: RoundResultsStore,
        documents: Callable[[str], Mapping[str, object] | None],
        owed: Callable[[], bool],
        repo_root: Path,
        state_dir: str,
        branch: str,
        clean: Callable[[str], str],
        narrate: Callable[[str], None],
    ) -> None:
        self._inner = inner
        self._store = store
        self._documents = documents
        self._owed = owed
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._clean = clean
        self._narrate = narrate
        self._blocker: str | None = None

    def blocker(self) -> str | None:
        return self._blocker

    async def run(self, dispatch: Dispatch) -> NodeResult:
        held, test = await asyncio.to_thread(_due, self._store)
        if not self._owed():
            await asyncio.to_thread(self._clear, held.round, test)
        result = await self._inner.run(dispatch)
        if not isinstance(result, Completed):
            return result
        document = self._documents(dispatch.node) or {}
        return await asyncio.to_thread(self._take, held, test, result, document)

    def _clear(self, round_number: int, test: int) -> None:
        clear_leftovers(
            self._repo_root,
            self._state_dir,
            self._branch,
            round_number=round_number,
            test=test,
            narrate=self._narrate,
        )

    def _take(
        self, held: RoundResults, test: int, result: Completed, document: Mapping[str, object]
    ) -> NodeResult:
        if result.outcome == BLOCKER_OUTCOME:
            blocker = document.get(_BLOCKER_FIELD)
            self._blocker = blocker if isinstance(blocker, str) else None
            return result
        try:
            kept = self._result(held.round, test, result.outcome, document)
        except RecordError as error:
            cause = self._clean(encodable_line(str(error)))
            return Failed("infra", f"test {test}: {encodable_line(result.outcome)}, but {cause}")
        self._store.write(replace(held, results={**held.results, test: kept}, current=None))
        return result

    def _result(
        self, round_number: int, test: int, outcome: str, document: Mapping[str, object]
    ) -> TestResult:
        """Raises `RecordError` for a return that does not hold."""
        if outcome == BLOCKED_OUTCOME:
            return TestResult(BLOCKED_OUTCOME, {}, _blocked_cause(document, test))
        if outcome not in (PASS_OUTCOME, FAIL_OUTCOME):
            raise RecordError("the outcome is not one a tester has")
        index = test_index_path(self._state_dir, self._branch, round_number, test)
        self._check_named(document.get(FINDINGS_FILE_FIELD), index)
        rels = [index]
        if outcome == FAIL_OUTCOME:
            rels += [finding.file for finding in read_test_findings(self._repo_root, index)]
        elif read_readiness(self._repo_root / index):
            raise RecordError(f"{index} lists a finding")
        return TestResult(outcome, {rel: self._digest(rel) for rel in rels})

    def _check_named(self, named: object, index: str) -> None:
        if not isinstance(named, str):
            raise RecordError(f"it names no {FINDINGS_FILE_FIELD}")
        # An agent may report the run copy by its resolved path, `/private/var/…` for `/var/…`.
        roots = (Path(), self._repo_root, self._repo_root.resolve())
        if PurePosixPath(named) not in [PurePosixPath(root / index) for root in roots]:
            raise RecordError(f"its {FINDINGS_FILE_FIELD} is not {index}")
        if not (self._repo_root / index).is_file():
            raise RecordError(f"{index} was not written")

    def _digest(self, rel: str) -> str:
        digest = document_digest(self._repo_root / rel)
        if digest is None:
            raise RecordError(f"{rel} is no longer there")
        return digest


def _due(store: RoundResultsStore) -> tuple[RoundResults, int]:
    held = store.read()
    if held is None or held.current is None:
        raise ValueError(NO_TEST_DUE)
    return held, held.current


def _blocked_cause(document: Mapping[str, object], test: int) -> str:
    items = document.get(_BLOCKED_TESTS_FIELD)
    for item in items if isinstance(items, list) else ():
        if isinstance(item, Mapping) and item.get("test_id") == test:
            cause = item.get("cause")
            if isinstance(cause, str) and cause.strip():
                return cause
    raise RecordError(f"{_BLOCKED_TESTS_FIELD} has no item for this test")
