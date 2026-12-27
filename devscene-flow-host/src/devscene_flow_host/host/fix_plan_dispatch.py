"""`FixPlanPromptBuilder`, the fix-planning graph's `AgentPromptBuilder`, and `FixPlanExecutor`, a
`graphscene.Executor` over an inner one that starts every writer run from `HEAD` and takes a
writer's return only when its files are there.

The rule: the graph is bound to the user-review round `<N>` (`host/fix_plan_graph.py` →
`bind_review_round`), and the prompts are the fenced blocks each dispatch node's `promptSource`
names.
- Construction cuts every dispatch node's blocks and raises as `host/agent_prompts.py` →
  `CorePromptBuilder` does. Block `i` is the prompt of variant `prompts[i]`.
- The tokens are replaced in one pass, so a value is never read again: `<branch>`, `<state_dir>`,
  `<user_review_path>`, `<fix_plan_path>`, `<fix_finding_dir>`, `<N>`; `<fix_round>`, the dispatch's
  round number; `<review_mode>`, `converging` or `full`; `<revision_note>`, that round's note;
  `<findings_files>`, on a revision, every file of the closed round in gate order, joined by `, `;
  and `<feedback>`, `ANSWERS_FEEDBACK`. Every other `<…>` stays literal.
- The answered pairs go to the first writer dispatch asked about, and to no other. Its variant is
  `feedback` when `HEAD` holds the plan index and `initial` otherwise, and the pairs follow its
  block, rendered by `answered_pairs_text`. Every other dispatch takes the walk's variant. A call
  that takes a writer's return passes the pairs its prompt carried, so that dispatch is again the
  first asked about and gets the variant and pairs it was handed out with.
- A dispatch equal to one built before returns that text unchanged.
- `writer_files` is the one list of the writer's files, repo-relative: the plan index, its folder,
  the files named `fix_plan_<N>_*` in `PLAN_REVISIONS_FOLDER`, on disk or at `HEAD`, and
  `LESSONS_PATH`. `restore_writer_files` returns them to `HEAD` and touches no other path.
  `FixPlanExecutor` calls it before every writer run, a retry included.
- With a `WriterHandOut`, one writer run spans two calls: the first hands the agent out, a later one
  takes its return. While that return is `owed`, nothing is restored, since the restore would remove
  what the writer wrote. Any other writer run, a retry included, first asks `users_files`: a file
  named there raises `UsersFilesInTheWay` with nothing restored and the inner executor not run.
- After `returned`, the plan index must be on disk, and so must the round's revision note unless
  the prompt was `initial`: without its note a revision cannot be told from an unrevised plan. A
  missing one is `Failed("infra", …)` naming it, so the writer runs again.
- A `returned` writer that had the pairs then gets its line in the answers record, in the form
  `records/fix_plan_answers.py` parses, before the result is passed on, so the saved walk never
  moves past the writer without it. The record opens with `fix_plan_templates/answers_title.md`.
- Every other result, and every gate's, is passed on unchanged.

Deliberately not covered:
- A verdict without a usable review file: `host/planning_executor.py` → `PlanningExecutor`, which
  this executor goes around.
- Committing what the writer left: `host/fix_plan_functions.py`'s.
- Which pairs a drive has: `host/fix_plan_entry.py`'s.
- Whether a writer's file holds a change of the user's: `host/fix_plan_files.py`, which imports
  this module and is never imported here. `WriterHandOut.users_files` brings its answer.
- What the user is asked when `UsersFilesInTheWay` is raised: the caller's.
- A note `HEAD` already holds for the same round, which counts as this run's.
"""

import asyncio
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path, PurePosixPath
from typing import Final

from graphscene import Completed, Dispatch, DispatchNode, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.agent_prompts import (
    BRANCH_TOKEN,
    FINDINGS_FILES_TOKEN,
    REVIEW_MODE_TOKEN,
    STATE_DIR_TOKEN,
    answered_pairs_text,
)
from devscene_flow_host.host.entry_loop import RETURNED_OUTCOME
from devscene_flow_host.host.fix_plan_graph import (
    ANSWERS_RECORD_PATH,
    FILES_PATH,
    INDEX_PATH,
    REVISION_NOTE_PATH,
    USER_REVIEW_PATH,
    WRITER_NODE,
)
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.prompt_variants import (
    INITIAL_VARIANT,
    REVISION_VARIANT,
    dispatch_variant,
    findings_files,
)
from devscene_flow_host.host.stale_review import restore_to_head
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import LESSONS_PATH, PLAN_REVISIONS_FOLDER
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.git_tracked import committed_bytes, committed_files
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks

FEEDBACK_VARIANT: Final = "feedback"
ANSWERS_FEEDBACK: Final = "the answered questions below"
FIX_PLAN_TEMPLATE_DIRECTORY: Final = "fix_plan_templates"
ANSWERS_TITLE_TEMPLATE: Final = "answers_title.md"

USER_REVIEW_TOKEN: Final = "<user_review_path>"
FIX_PLAN_TOKEN: Final = "<fix_plan_path>"
FINDING_DIR_TOKEN: Final = "<fix_finding_dir>"
REVIEW_ROUND_TOKEN: Final = "<N>"
FIX_ROUND_TOKEN: Final = "<fix_round>"
REVISION_NOTE_TOKEN: Final = "<revision_note>"
FEEDBACK_TOKEN: Final = "<feedback>"

_TOKENS: Final = re.compile(
    "|".join(
        (
            BRANCH_TOKEN,
            STATE_DIR_TOKEN,
            USER_REVIEW_TOKEN,
            FIX_PLAN_TOKEN,
            FINDING_DIR_TOKEN,
            REVIEW_ROUND_TOKEN,
            FIX_ROUND_TOKEN,
            REVIEW_MODE_TOKEN,
            REVISION_NOTE_TOKEN,
            FINDINGS_FILES_TOKEN,
            FEEDBACK_TOKEN,
        )
    )
)


def fix_plan_template(name: str) -> str:
    resource = files("devscene_flow_host.host") / FIX_PLAN_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


class FixPlanPromptBuilder:
    def __init__(
        self,
        graph: FlowGraph,
        *,
        plugin_dir: Path,
        repo_root: Path,
        state_dir: str,
        branch: str,
        review_round: int,
        pairs: Sequence[AnsweredPair] = (),
    ) -> None:
        self._graph = graph
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._review_round = review_round
        self._pairs = tuple(pairs)
        self._answered: Dispatch | None = None
        self._built: list[tuple[Dispatch, str]] = []
        self._blocks: dict[str, tuple[str, ...]] = {}
        for name, node in graph.nodes.items():
            if not isinstance(node, DispatchNode):
                continue
            if node.prompt_source is None:
                raise ValueError(
                    f"FixPlanPromptBuilder: dispatch node '{name}' declares no promptSource"
                )
            source = parse_prompt_source(node.prompt_source)
            blocks = read_prompt_blocks(plugin_dir, source)
            needed = len(node.prompts) if node.prompts is not None else 1
            if len(blocks) != needed:
                raise ValueError(
                    f"FixPlanPromptBuilder: the heading '{source.heading}' carries {len(blocks)} "
                    f"fenced block(s) in '{source.document}', where node '{name}' needs {needed}"
                )
            self._blocks[name] = blocks

    def pairs_for(self, dispatch: Dispatch) -> tuple[AnsweredPair, ...]:
        """The pairs `dispatch` carries: all of them for the first writer dispatch asked about,
        whether this call hands it out or takes the return of one an earlier call handed out."""
        if dispatch.node != WRITER_NODE:
            return ()
        if self._answered is None:
            self._answered = dispatch
        return self._pairs if dispatch == self._answered else ()

    def variant(self, dispatch: Dispatch) -> str | None:
        """The variant of `dispatch`'s prompt, the same in the call that takes its return as in the
        one that handed it out: `HEAD` gets the writer's files only after the return is taken."""
        node = self._node(dispatch)
        if not self.pairs_for(dispatch):
            return dispatch_variant(node, dispatch)
        index = render_path(self._graph.paths[INDEX_PATH], self._state_dir, self._branch)
        committed = committed_bytes(self._repo_root, index) is not None
        return FEEDBACK_VARIANT if committed else INITIAL_VARIANT

    def __call__(self, dispatch: Dispatch) -> str:
        for built, text in self._built:
            if built == dispatch:
                return text
        node = self._node(dispatch)
        variant = self.variant(dispatch)
        block = self._blocks[dispatch.node][0]
        if variant is not None and node.prompts is not None:
            block = self._blocks[dispatch.node][node.prompts.index(variant)]
        values = self._values(dispatch)
        if variant == REVISION_VARIANT:
            found = findings_files((), dispatch.closed_round)
            if not found:
                raise ValueError(
                    f"a revision of '{dispatch.node}' is due and its closed round names no file"
                )
            values[FINDINGS_FILES_TOKEN] = ", ".join(found)
        text = _TOKENS.sub(lambda match: values.get(match.group(0), match.group(0)), block)
        pairs = self.pairs_for(dispatch)
        if pairs:
            text = f"{text}\n{answered_pairs_text(self._repo_root, pairs)}"
        self._built.append((dispatch, text))
        return text

    def _node(self, dispatch: Dispatch) -> DispatchNode:
        node = self._graph.nodes.get(dispatch.node)
        if not isinstance(node, DispatchNode):
            raise ValueError(f"graph has no dispatch node '{dispatch.node}'")
        return node

    def _values(self, dispatch: Dispatch) -> dict[str, str]:
        number = _round_number(dispatch)
        paths = self._graph.paths
        state_dir, branch = self._state_dir, self._branch
        return {
            BRANCH_TOKEN: branch,
            STATE_DIR_TOKEN: state_dir,
            USER_REVIEW_TOKEN: render_path(paths[USER_REVIEW_PATH], state_dir, branch),
            FIX_PLAN_TOKEN: render_path(paths[INDEX_PATH], state_dir, branch),
            FINDING_DIR_TOKEN: render_path(paths[FILES_PATH], state_dir, branch),
            REVIEW_ROUND_TOKEN: str(self._review_round),
            FIX_ROUND_TOKEN: str(number),
            REVIEW_MODE_TOKEN: "converging" if dispatch.converging else "full",
            REVISION_NOTE_TOKEN: render_path(paths[REVISION_NOTE_PATH], state_dir, branch, number),
            FEEDBACK_TOKEN: ANSWERS_FEEDBACK,
        }


def writer_files(
    graph: FlowGraph, repo_root: Path, state_dir: str, branch: str, review_round: int
) -> tuple[str, ...]:
    revisions = render_path(PLAN_REVISIONS_FOLDER, state_dir, branch)
    folder = repo_root / revisions
    on_disk = [entry.name for entry in folder.iterdir()] if folder.is_dir() else []
    committed = [rel.removeprefix(revisions) for rel in committed_files(repo_root, revisions)]
    names = {
        name
        for name in (*on_disk, *committed)
        if name.startswith(f"fix_plan_{review_round}_") and "/" not in name
    }
    return (
        render_path(graph.paths[INDEX_PATH], state_dir, branch),
        render_path(graph.paths[FILES_PATH], state_dir, branch),
        *(revisions + name for name in sorted(names)),
        render_path(LESSONS_PATH, state_dir, branch),
    )


def restore_writer_files(
    graph: FlowGraph, repo_root: Path, state_dir: str, branch: str, review_round: int
) -> None:
    restore_to_head(repo_root, writer_files(graph, repo_root, state_dir, branch, review_round))


class UsersFilesInTheWay(Exception):
    """The writer's restore would discard the user's uncommitted changes in `paths`."""

    def __init__(self, paths: Sequence[str]) -> None:
        super().__init__(", ".join(paths))
        self.paths = tuple(paths)


@dataclass(frozen=True)
class WriterHandOut:
    """`owed` tells whether the writer's return is there to be taken. `users_files` names the user's
    changes among the files the writer's start returns to `HEAD`, and runs in a thread."""

    owed: Callable[[], bool]
    users_files: Callable[[], Sequence[str]]


class FixPlanExecutor:
    def __init__(
        self,
        inner: Executor,
        *,
        builder: FixPlanPromptBuilder,
        graph: FlowGraph,
        repo_root: Path,
        state_dir: str,
        branch: str,
        review_round: int,
        hand_out: WriterHandOut | None = None,
    ) -> None:
        self._inner = inner
        self._hand_out = hand_out
        self._builder = builder
        self._repo_root = repo_root
        self._index = render_path(graph.paths[INDEX_PATH], state_dir, branch)
        self._graph = graph
        self._review_round = review_round
        self._state_dir = state_dir
        self._branch = branch
        self._note_template = graph.paths[REVISION_NOTE_PATH]
        self._record = render_path(graph.paths[ANSWERS_RECORD_PATH], state_dir, branch)

    async def run(self, dispatch: Dispatch) -> NodeResult:
        if dispatch.node != WRITER_NODE:
            return await self._inner.run(dispatch)
        if self._hand_out is None or not self._hand_out.owed():
            await asyncio.to_thread(self._restore)
        result = await self._inner.run(dispatch)
        if not isinstance(result, Completed) or result.outcome != RETURNED_OUTCOME:
            return result
        return await asyncio.to_thread(self._take, dispatch, result)

    def _restore(self) -> None:
        users = () if self._hand_out is None else self._hand_out.users_files()
        if users:
            raise UsersFilesInTheWay(users)
        restore_writer_files(
            self._graph, self._repo_root, self._state_dir, self._branch, self._review_round
        )

    def _take(self, dispatch: Dispatch, result: Completed) -> NodeResult:
        number = _round_number(dispatch)
        owed = [self._index]
        if self._builder.variant(dispatch) != INITIAL_VARIANT:
            owed.append(render_path(self._note_template, self._state_dir, self._branch, number))
        missing = [rel for rel in owed if not (self._repo_root / rel).is_file()]
        if missing:
            return Failed("infra", f"{RETURNED_OUTCOME} and wrote no {', '.join(missing)}")
        pairs = self._builder.pairs_for(dispatch)
        if pairs:
            self._record_answers(number, pairs)
        return result

    def _record_answers(self, number: int, pairs: Sequence[AnsweredPair]) -> None:
        path = self._repo_root / self._record
        text = path.read_bytes() if path.is_file() else b""
        if not text:
            text = f"{fix_plan_template(ANSWERS_TITLE_TEMPLATE)}\n\n".encode()
        elif not text.endswith(b"\n"):
            text += b"\n"
        questions = ", ".join(PurePosixPath(pair.question).name for pair in pairs)
        replace_file(path, text + f"- round {number}: {questions}\n".encode())


def _round_number(dispatch: Dispatch) -> int:
    if dispatch.round_number is None:
        raise ValueError(f"the dispatch of '{dispatch.node}' carries no round number")
    return dispatch.round_number
