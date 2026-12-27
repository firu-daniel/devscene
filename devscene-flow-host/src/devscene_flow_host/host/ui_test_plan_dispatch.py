"""The `user_review_ui_test_plan` graph's names and its one dispatch: `UiTestPlanPromptBuilder`, its
`AgentPromptBuilder`, and `UiTestPlanExecutor`, a `graphscene.Executor` over an inner one that
starts every writer run from the committed plan and leaves only what a finished run wrote.

The rule: the graph is bound to the user-review round (`host/fix_plan_graph.py` →
`bind_review_round`), and other modules import its names from here.
- `UiTestPlanPromptBuilder` cuts the writer's block at construction, raising as
  `host/docs_survey_dispatch.py` → `dispatch_block` does, and fills its tokens in one pass; every
  other `<…>`, `<K>` among them, stays literal. The given pairs follow the block in every run,
  rendered by `host/agent_prompts.py` → `answered_pairs_text`.
- Before every run, a retry included, `UiTestPlanExecutor` writes the record of the started update
  (`host/open_ui_test_update.py`) with `written` `null`, and only then returns `plan_paths` to
  `HEAD`, so a drive killed at any point leaves a record of it.
- With a `WriterHandOut` (`host/fix_plan_dispatch.py`), one writer run spans two calls: the first
  hands the agent out, a later one takes its return. Then:
  - While that return is `owed`, a run starts nothing: no record is written and no file put back.
  - Any other run, a retry included, first asks `users_files`. A file named there raises
    `UsersFilesInTheWay`, and an exception of the callable propagates, with the record and the files
    unchanged and the inner executor not run.
  - Each put-back is `host/set_aside.py` → `set_aside` over the paths `plan_changes` names, so a
    file git ignores stays and what is put back is copied first. One narrated line names the files
    and the copies' folder; with nothing changed there is neither.
- After the run, the return is read through `documents`. A path it names may be absolute or
  repo-relative, and must be the graph's; the index must be on disk. Otherwise the result is
  `Failed("infra", …)`, whose reason quotes no path the agent gave, since a park may commit it.
  - `returned` with both paths: `plan_changes` is recorded as `written`, empty when nothing changed.
  - `questions` naming the index: the files stay, and the record with `written` `null`; with a
    `WriterHandOut`, `plan_changes` is recorded as after `returned`.
  - Every other result, that `Failed` included: the plan returns to `HEAD`, then the record is
    cleared.
- Every other result is returned unchanged. A `no_ui` narrates its `reason`.
- Each write and clear of the record happens under `RefusalStore`'s lock.

**What cannot be told apart**, with a `WriterHandOut`: an edit of the plan the user makes while the
writer is out is taken for the writer's, and so is one made after a session or a run ended with it
out. It is kept, committed or put back with the writer's files.

Deliberately not covered:
- Committing what the writer left.
- Which answered pairs a drive has: the caller's.
- A run that raises or is cancelled: its record stays, and the next run starts over, unless a
  `WriterHandOut` says the writer's return is owed.
- Which changes are the user's: `WriterHandOut.users_files` brings the answer. What the user is
  asked when `UsersFilesInTheWay` is raised: the caller's.
- With a `WriterHandOut`, a plan file a git filter applies to: `set_aside` refuses it with a
  `ValueError`, which propagates.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path, PurePosixPath
from typing import Final

from graphscene import Completed, Dispatch, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.agent_prompts import answered_pairs_text
from devscene_flow_host.host.docs_survey_dispatch import dispatch_block
from devscene_flow_host.host.entry_loop import RETURNED_OUTCOME
from devscene_flow_host.host.fix_plan_dispatch import UsersFilesInTheWay, WriterHandOut
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.open_ui_test_update import (
    UiTestUpdateStore,
    plan_changes,
    plan_paths,
)
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.set_aside import set_aside
from devscene_flow_host.host.stale_review import restore_to_head
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.text import encodable_line

UI_TEST_PLAN_FLOW: Final = "user_review_ui_test_plan"
UI_TESTS_WRITER_NODE: Final = "ui_tests_writer"

FIX_PLAN_INDEX_PATH: Final = "fix_plan_index"
FIX_PLAN_FILES_PATH: Final = "fix_plan_files"
UI_TEST_INDEX_PATH: Final = "ui_test_index"
UI_TEST_FILES_PATH: Final = "ui_test_files"

WRITER_ASK_BINDING: Final = "<writer_ask>"

NO_UI_OUTCOME: Final = "no_ui"
QUESTIONS_OUTCOME: Final = "questions"
BLOCKER_OUTCOME: Final = "blocker"

NO_UI_LINE: Final = "the UI-test plan writer found no UI to test: {reason}"
PLAN_PUT_BACK_LINE: Final = "UI-test plan files put back to what HEAD holds: {paths}"
PLAN_COPIES_CLAUSE: Final = "; what they held is kept in {folder}"

_INDEX_FIELD: Final = "ui_test_index"
_FILES_FIELD: Final = "ui_test_files_dir"


class UiTestPlanPromptBuilder:
    def __init__(
        self,
        graph: FlowGraph,
        *,
        plugin_dir: Path,
        repo_root: Path,
        state_dir: str,
        branch: str,
        pairs: Sequence[AnsweredPair] = (),
    ) -> None:
        self._repo_root = repo_root
        self._pairs = tuple(pairs)
        block = dispatch_block(
            graph, plugin_dir, UI_TESTS_WRITER_NODE, builder="UiTestPlanPromptBuilder"
        )
        self._text = render_loop_template(
            block,
            {
                "branch": branch,
                "fix_plan_path": render_path(graph.paths[FIX_PLAN_INDEX_PATH], state_dir, branch),
                "fix_finding_dir": render_path(graph.paths[FIX_PLAN_FILES_PATH], state_dir, branch),
                "ui_test_index": render_path(graph.paths[UI_TEST_INDEX_PATH], state_dir, branch),
                "ui_test_files_dir": render_path(
                    graph.paths[UI_TEST_FILES_PATH], state_dir, branch
                ),
            },
        )

    def __call__(self, dispatch: Dispatch) -> str:
        if not self._pairs:
            return self._text
        return f"{self._text}\n{answered_pairs_text(self._repo_root, self._pairs)}"


class UiTestPlanExecutor:
    """`documents` is the sessions' `return_document`."""

    def __init__(
        self,
        inner: Executor,
        *,
        graph: FlowGraph,
        documents: Callable[[str], Mapping[str, object] | None],
        repo_root: Path,
        state_dir: str,
        branch: str,
        review_round: int,
        narrate: Callable[[str], None],
        hand_out: WriterHandOut | None = None,
    ) -> None:
        self._inner = inner
        self._hand_out = hand_out
        self._documents = documents
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._review_round = review_round
        self._narrate = narrate
        self._index = render_path(graph.paths[UI_TEST_INDEX_PATH], state_dir, branch)
        self._files = render_path(graph.paths[UI_TEST_FILES_PATH], state_dir, branch)
        self._updates = UiTestUpdateStore(repo_root, state_dir, branch)
        self._refusals = RefusalStore(repo_root, state_dir, branch)

    async def run(self, dispatch: Dispatch) -> NodeResult:
        if self._hand_out is None or not self._hand_out.owed():
            await asyncio.to_thread(self._start)
        result = await self._inner.run(dispatch)
        document = self._documents(dispatch.node) or {}
        return await asyncio.to_thread(self._finish, result, document)

    def _start(self) -> None:
        users = () if self._hand_out is None else self._hand_out.users_files()
        if users:
            raise UsersFilesInTheWay(users)
        with self._refusals.lock():
            self._updates.write(self._review_round, None)
        self._restore()

    def _finish(self, result: NodeResult, document: Mapping[str, object]) -> NodeResult:
        if isinstance(result, Completed):
            returned = result.outcome == RETURNED_OUTCOME
            if returned or (result.outcome == QUESTIONS_OUTCOME and _INDEX_FIELD in document):
                fault = self._fault(document, files_owed=returned)
                if fault is None:
                    if returned or self._hand_out is not None:
                        self._record_written()
                    return result
                result = Failed("infra", f"{result.outcome} and {fault}")
            elif result.outcome == NO_UI_OUTCOME:
                reason = encodable_line(str(document.get("reason", "not reported")))
                self._narrate(NO_UI_LINE.format(reason=reason))
        # Cleared last: a drive killed in between still has its record.
        self._restore()
        with self._refusals.lock():
            self._updates.clear()
        return result

    def _fault(self, document: Mapping[str, object], *, files_owed: bool) -> str | None:
        owed = {_INDEX_FIELD: self._index}
        if files_owed or _FILES_FIELD in document:
            owed[_FILES_FIELD] = self._files
        for field, rel in owed.items():
            named = document.get(field)
            if not isinstance(named, str):
                return f"named no {field}"
            # An agent may report the run copy by its resolved path, `/private/var/…` for `/var/…`.
            roots = (Path(), self._repo_root, self._repo_root.resolve())
            if PurePosixPath(named) not in [PurePosixPath(root / rel) for root in roots]:
                return f"named another {field} than {rel}"
        if not (self._repo_root / self._index).is_file():
            return f"wrote no {self._index}"
        return None

    def _record_written(self) -> None:
        written = plan_changes(self._repo_root, self._state_dir, self._branch)
        with self._refusals.lock():
            self._updates.write(self._review_round, written)

    def _restore(self) -> None:
        if self._hand_out is None:
            restore_to_head(self._repo_root, plan_paths(self._state_dir, self._branch))
            return
        changed = tuple(plan_changes(self._repo_root, self._state_dir, self._branch))
        if not changed:
            return
        folder = set_aside(self._repo_root, self._state_dir, self._branch, changed)
        line = PLAN_PUT_BACK_LINE.format(paths=", ".join(encodable_line(rel) for rel in changed))
        self._narrate(line + ("" if folder is None else PLAN_COPIES_CLAUSE.format(folder=folder)))
