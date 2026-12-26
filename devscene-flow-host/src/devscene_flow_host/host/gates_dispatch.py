"""`GatesPromptBuilder`, the Run gates graph's `AgentPromptBuilder` for its `write`, `revise` and
`arch` dispatches; `GatesExecutor`, a `graphscene.Executor` over an inner one that narrates each of
those three and maps `test-fix-plan-writer`'s and `architecture-reviewer`'s returns; `GatesMemory`,
what one drive's returns leave for its park. Both pass an `implement` or `review` dispatch to the
fix loop.

The rule: the prompts and returns are `plugin/instructions/plan_orchestration_instructions_core.md`
→ `### G.2 Write and review the test fix plan`, `### G.2.1 Architecture gate over the test fix
plan` and `### G.2.2 Revise the test fix plan`, read from each node's `promptSource`.
- `IMPLEMENT_NODE` and `REVIEW_NODE` are the fix loop's. The builder returns `fix_prompt(dispatch)`
  for either without touching its retry cache, and the executor returns `fix.run(dispatch)`
  unmapped, narrating nothing, since the loop's executor prints its own heartbeat. Without
  `fix_prompt`, or without `fix`, such a dispatch is a `ValueError` naming what is missing and the
  node; construction never tests either.
- For the other three, construction cuts one fenced block per dispatch node through
  `records/prompt_blocks.py`. A node other than the three and the fix loop's two, one of the three
  with no `promptSource`, a block count other than 1, or a `write` or `revise` block not ending in
  `PARK_ANSWER_SUFFIX` is a `ValueError` naming the node and heading; a `RecordError` propagates.
- Each of their calls reads `resolve_gate_round` for the constructor's `gate_key` — `TASK_GATE_KEY`,
  its default, for the task engine, `review_gate_key(<n>)` for user-review round `<n>` — and every
  path below is that key's. It fills the block in one pass, so a substituted value is never
  rescanned: `<branch>`; `<log>`, the round's `gate_log_path`; `<paths or none>`, each earlier
  round's log present under `repo_root`, joined by `, `, or `none`; `<test_fix_plan_path>`,
  `<test_fix_findings_dir>`, `<test_fix_review_folder>` at the round;
  at `arch`, `<test_fix_review_index>`, the review folder's `next_review_index`, never the counter;
  at `revise`, `<findings_file>`, `GatesMemory.findings()`, its absence a `ValueError`. Every other
  `<…>` stays literal.
- The `Park answer:` clause, `write` and `revise` only: on the `answer` arm, `<question_file> +
  <answer_file>` becomes each `answer_pairs()` pair as `<question> + <answer>`, joined by `; `, an
  empty list a `ValueError`; on any other arm the suffix is removed. `answer_pairs()` is called only
  on an `answer`-arm build, since calling it marks the pairs delivered.
- A call of theirs whose dispatch and round equal the previous one's returns the previous text, so
  a retried session gets the same prompt and delivers no pair twice.
- `GatesPromptBuilder.state` is that previous text with its node, counters, round number and arm as
  JSON values, or `None` before any. `restored` is a copy of the builder with such a state in place
  of its own, for a new process: a first call whose node, counters, round number and arm are the
  state's returns its text, so a reviewer that wrote its file and then failed is not sent the next
  free index. `GatesMemory.state` is the findings file or `None`, and `GatesMemory.restored` the
  memory such a state was read from; the questions and the blocker are not in it, since the call
  that records them also parks them. A value `state` does not write is a `ValueError` naming the
  wrong part.
- For the three, `GatesExecutor.run` gives `graph.nodes[dispatch.node].heartbeat`, with
  `{iteration}` from `dispatch.counters` (0 when absent), to `heartbeat`, or to `narrate` when none
  is given, then delegates and maps the result. A node that is not a `DispatchNode` is a
  `ValueError`. The mapping:
  - writer `returned`: a non-integer `fixable` is `Failed("infra")`; no `<test_fix_plan_path>`
    file under `repo_root` is `Failed("agent")`; `fixable` 0 is `Completed(NOT_FIXABLE_OUTCOME)`.
  - writer `questions` records the document's string `questions` items; a writer or gate `blocker`
    records its `blocker` string.
  - gate `PASS` or `FAIL`: a blank or absent `detail` is
    `Failed("infra", "<outcome> carries no findings_file")`; one that is not a file is
    `Failed("agent", "architecture-reviewer <outcome> named <path> but wrote no file")`, `<path>`
    repo-relative when under `repo_root`. Only a `FAIL`'s path is recorded, as `findings()`, so a
    pass never reaches `revise`.
  - every other result passes through unchanged.

Deliberately not covered:
- Writing a park: the caller reads `GatesMemory` when the walk stops.
- The implementer's and the layer reviewer's prompts and returns: `host/fix_loop.py` →
  `GateFixLoop`.
- Consuming a delivered pair: `host/loop_answers.py` → `ReviewAnswers`, after the commit.
- The commit: `commit_test_fix_plan`'s.
- Which pairs are pending: `host/gate_rounds.py` → `resolve_gate_round`.
"""

import asyncio
import copy
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from graphscene import Completed, Dispatch, DispatchNode, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.entry_loop import ITERATION_COUNTER, QUESTIONS_OUTCOME, REVIEW_NODE
from devscene_flow_host.host.fix_loop import FIX_ARM, IMPLEMENT_NODE
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, GateRound, resolve_gate_round
from devscene_flow_host.host.loop_exits import BLOCKER_FIELD
from devscene_flow_host.host.loop_prompts import (
    FAIL_OUTCOME,
    FINDINGS_FILE_FIELD,
    QUESTIONS_FIELD,
    VERDICT_OUTCOMES,
)
from devscene_flow_host.records.gate_lane import gate_log_path
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks
from devscene_flow_host.records.review_park import ReviewParkPair
from devscene_flow_host.records.round_files import next_review_index
from devscene_flow_host.records.test_fix_plans import (
    test_fix_findings_dir,
    test_fix_plan_path,
    test_fix_review_folder,
)

WRITE_NODE: Final = "write"
REVISE_NODE: Final = "revise"
ARCH_NODE: Final = "arch"
WRITER_AGENT: Final = "test-fix-plan-writer"
GATE_AGENT: Final = "architecture-reviewer"
NOT_FIXABLE_OUTCOME: Final = "not_fixable"
RETURNED_OUTCOME: Final = "returned"
BLOCKER_OUTCOME: Final = "blocker"
FIXABLE_FIELD: Final = "fixable"
RUN_ARM: Final = "run"
ANSWER_ARM: Final = "answer"

BRANCH_TOKEN: Final = "<branch>"
LOG_TOKEN: Final = "<log>"
EARLIER_LOGS_TOKEN: Final = "<paths or none>"
PLAN_PATH_TOKEN: Final = "<test_fix_plan_path>"
FINDINGS_DIR_TOKEN: Final = "<test_fix_findings_dir>"
REVIEW_FOLDER_TOKEN: Final = "<test_fix_review_folder>"
REVIEW_INDEX_TOKEN: Final = "<test_fix_review_index>"
FINDINGS_FILE_TOKEN: Final = "<findings_file>"
PAIRS_TOKEN: Final = "<question_file> + <answer_file>"
PARK_ANSWER_SUFFIX: Final = f" Park answer: {PAIRS_TOKEN}."
NO_EARLIER_LOGS: Final = "none"

_WRITER_NODES: Final = (WRITE_NODE, REVISE_NODE)
_NODES: Final = (*_WRITER_NODES, ARCH_NODE)
_FIX_NODES: Final = (IMPLEMENT_NODE, REVIEW_NODE)
_ARMS: Final = (RUN_ARM, ANSWER_ARM, FIX_ARM)
_NODE_KEY: Final = "node"
_COUNTERS_KEY: Final = "counters"
_ROUND_KEY: Final = "round"
_ARM_KEY: Final = "arm"
_TEXT_KEY: Final = "text"
_TOKENS: Final = re.compile(
    "|".join(
        re.escape(token)
        for token in (
            PAIRS_TOKEN,
            BRANCH_TOKEN,
            LOG_TOKEN,
            EARLIER_LOGS_TOKEN,
            PLAN_PATH_TOKEN,
            FINDINGS_DIR_TOKEN,
            REVIEW_FOLDER_TOKEN,
            REVIEW_INDEX_TOKEN,
            FINDINGS_FILE_TOKEN,
        )
    )
)


class GatesMemory:
    """What the writer and gate returns of one drive leave for the park the walk stops on."""

    def __init__(self) -> None:
        self._questions: tuple[str, ...] = ()
        self._blocker: str | None = None
        self._findings: str | None = None

    @classmethod
    def restored(cls, state: object) -> "GatesMemory":
        if state is not None and (not isinstance(state, str) or not state.strip()):
            raise ValueError("the gates memory's findings file is neither a path nor null")
        memory = cls()
        memory._findings = state
        return memory

    def state(self) -> str | None:
        return self._findings

    def record_questions(self, items: Sequence[str]) -> None:
        self._questions = tuple(items)

    def questions(self) -> tuple[str, ...]:
        return self._questions

    def record_blocker(self, text: str) -> None:
        self._blocker = text

    def blocker(self) -> str | None:
        return self._blocker

    def record_findings(self, path: str) -> None:
        self._findings = path

    def findings(self) -> str | None:
        return self._findings


@dataclass(frozen=True)
class _LastPrompt:
    node: str
    counters: Mapping[str, int]
    round_number: int
    arm: str
    text: str

    def built_for(self, dispatch: Dispatch, gate_round: GateRound) -> bool:
        return (
            self.node == dispatch.node
            and self.counters == dict(dispatch.counters)
            and self.round_number == gate_round.number
            and self.arm == gate_round.arm
        )


class GatesPromptBuilder:
    def __init__(
        self,
        graph: FlowGraph,
        *,
        plugin_dir: Path,
        repo_root: Path,
        state_dir: str,
        branch: str,
        memory: GatesMemory,
        answer_pairs: Callable[[], Sequence[ReviewParkPair]],
        fix_prompt: Callable[[Dispatch], str] | None = None,
        gate_key: str = TASK_GATE_KEY,
    ) -> None:
        self._repo_root = repo_root
        self._gate_key = gate_key
        self._state_dir = state_dir
        self._branch = branch
        self._memory = memory
        self._answer_pairs = answer_pairs
        self._fix_prompt = fix_prompt
        self._blocks: dict[str, str] = {}
        self._last: _LastPrompt | None = None
        # What `_last` was asked for; `None` while `_last` is a restored one.
        self._last_asked: tuple[Dispatch, GateRound] | None = None
        for name, node in graph.nodes.items():
            if not isinstance(node, DispatchNode) or name in _FIX_NODES:
                continue
            if name not in _NODES:
                raise ValueError(f"GatesPromptBuilder: dispatch node '{name}' is not one it builds")
            if node.prompt_source is None:
                raise ValueError(
                    f"GatesPromptBuilder: dispatch node '{name}' declares no promptSource"
                )
            source = parse_prompt_source(node.prompt_source)
            blocks = read_prompt_blocks(plugin_dir, source)
            if len(blocks) != 1:
                raise ValueError(
                    f"GatesPromptBuilder: the heading '{source.heading}' carries {len(blocks)} "
                    f"fenced block(s) in '{source.document}', where node '{name}' needs 1"
                )
            if name in _WRITER_NODES and not blocks[0].endswith(PARK_ANSWER_SUFFIX):
                raise ValueError(
                    f"GatesPromptBuilder: the heading '{source.heading}' block for node '{name}' "
                    f"does not end in '{PARK_ANSWER_SUFFIX}'"
                )
            self._blocks[name] = blocks[0]

    def state(self) -> dict[str, object] | None:
        last = self._last
        if last is None:
            return None
        return {
            _NODE_KEY: last.node,
            _COUNTERS_KEY: dict(last.counters),
            _ROUND_KEY: last.round_number,
            _ARM_KEY: last.arm,
            _TEXT_KEY: last.text,
        }

    def restored(self, state: object) -> "GatesPromptBuilder":
        builder = copy.copy(self)
        builder._last = None if state is None else _state_prompt(state)
        builder._last_asked = None
        return builder

    def __call__(self, dispatch: Dispatch) -> str:
        if dispatch.node in _FIX_NODES:
            if self._fix_prompt is None:
                raise ValueError(
                    "GatesPromptBuilder: no fix_prompt was given for dispatch node "
                    f"'{dispatch.node}'"
                )
            return self._fix_prompt(dispatch)
        block = self._blocks.get(dispatch.node)
        if block is None:
            raise ValueError(f"graph has no dispatch node '{dispatch.node}'")
        state_dir, branch, key = self._state_dir, self._branch, self._gate_key
        gate_round = resolve_gate_round(self._repo_root, state_dir, branch, key)
        asked = (dispatch, gate_round)
        last = self._last
        if last is not None and (
            last.built_for(dispatch, gate_round)
            if self._last_asked is None
            else self._last_asked == asked
        ):
            self._last_asked = asked
            return last.text
        j = gate_round.number
        logs = [gate_log_path(state_dir, branch, key, k) for k in range(1, j)]
        earlier = [log for log in logs if (self._repo_root / log).is_file()]
        review_folder = test_fix_review_folder(state_dir, branch, key, j)
        values = {
            BRANCH_TOKEN: branch,
            LOG_TOKEN: gate_log_path(state_dir, branch, key, j),
            EARLIER_LOGS_TOKEN: ", ".join(earlier) or NO_EARLIER_LOGS,
            PLAN_PATH_TOKEN: test_fix_plan_path(state_dir, branch, key, j),
            FINDINGS_DIR_TOKEN: test_fix_findings_dir(state_dir, branch, key, j),
            REVIEW_FOLDER_TOKEN: review_folder,
        }
        if dispatch.node == ARCH_NODE:
            values[REVIEW_INDEX_TOKEN] = str(next_review_index(self._repo_root / review_folder))
        if dispatch.node == REVISE_NODE:
            findings = self._memory.findings()
            if findings is None:
                raise ValueError(f"no architecture findings are recorded for '{REVISE_NODE}'")
            values[FINDINGS_FILE_TOKEN] = findings
        if dispatch.node in _WRITER_NODES:
            if gate_round.arm == ANSWER_ARM:
                pairs = self._answer_pairs()
                if not pairs:
                    raise ValueError(
                        f"round {j} is pending an answer, but no answer pair was given to "
                        f"'{dispatch.node}'"
                    )
                values[PAIRS_TOKEN] = "; ".join(f"{p.question} + {p.answer}" for p in pairs)
            else:
                block = block.removesuffix(PARK_ANSWER_SUFFIX)
        text = _TOKENS.sub(lambda match: values.get(match.group(0), match.group(0)), block)
        self._last = _LastPrompt(dispatch.node, dict(dispatch.counters), j, gate_round.arm, text)
        self._last_asked = asked
        return text


def _state_prompt(state: object) -> _LastPrompt:
    keys = {_NODE_KEY, _COUNTERS_KEY, _ROUND_KEY, _ARM_KEY, _TEXT_KEY}
    if not isinstance(state, dict) or set(state) != keys:
        raise ValueError("the last prompt's keys are not node, counters, round, arm and text")
    node, counters, number = state[_NODE_KEY], state[_COUNTERS_KEY], state[_ROUND_KEY]
    arm, text = state[_ARM_KEY], state[_TEXT_KEY]
    if node not in _NODES:
        raise ValueError("the last prompt's node is unknown")
    if not isinstance(counters, dict) or not all(
        isinstance(name, str) and isinstance(count, int) and not isinstance(count, bool)
        for name, count in counters.items()
    ):
        raise ValueError("the last prompt's counters are not whole numbers by name")
    if not isinstance(number, int) or isinstance(number, bool) or number < 1:
        raise ValueError("the last prompt's round is not a round number")
    if arm not in _ARMS:
        raise ValueError("the last prompt's arm is unknown")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("the last prompt's text is blank or no string")
    return _LastPrompt(node, dict(counters), number, arm, text)


class GatesExecutor:
    def __init__(
        self,
        inner: Executor,
        *,
        graph: FlowGraph,
        repo_root: Path,
        state_dir: str,
        branch: str,
        memory: GatesMemory,
        documents: Callable[[str], Mapping[str, object] | None],
        narrate: Callable[[str], None],
        fix: Executor | None = None,
        gate_key: str = TASK_GATE_KEY,
        heartbeat: Callable[[str], None] | None = None,
    ) -> None:
        self._inner = inner
        self._gate_key = gate_key
        self._graph = graph
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._memory = memory
        self._documents = documents
        self._say_heartbeat = narrate if heartbeat is None else heartbeat
        self._fix = fix

    async def run(self, dispatch: Dispatch) -> NodeResult:
        node = self._graph.nodes.get(dispatch.node)
        if not isinstance(node, DispatchNode):
            raise ValueError(f"graph has no dispatch node '{dispatch.node}'")
        if dispatch.node in _FIX_NODES:
            if self._fix is None:
                raise ValueError(
                    f"GatesExecutor: no fix executor was given for dispatch node '{dispatch.node}'"
                )
            return await self._fix.run(dispatch)
        iteration = dispatch.counters.get(ITERATION_COUNTER, 0)
        self._say_heartbeat(node.heartbeat.replace("{iteration}", str(iteration)))
        result = await self._inner.run(dispatch)
        if not isinstance(result, Completed):
            return result
        if dispatch.node in _WRITER_NODES:
            return await self._writer(dispatch, result)
        if dispatch.node == ARCH_NODE:
            return await self._gate(dispatch, result)
        return result

    async def _writer(self, dispatch: Dispatch, result: Completed) -> NodeResult:
        document: Mapping[str, object] = self._documents(dispatch.node) or {}
        if result.outcome == QUESTIONS_OUTCOME:
            listed = document.get(QUESTIONS_FIELD)
            items = listed if isinstance(listed, list | tuple) else ()
            self._memory.record_questions([item for item in items if isinstance(item, str)])
            return result
        if result.outcome == BLOCKER_OUTCOME:
            self._record_blocker(document)
            return result
        if result.outcome != RETURNED_OUTCOME:
            return result
        fixable = document.get(FIXABLE_FIELD)
        if not isinstance(fixable, int) or isinstance(fixable, bool):
            return Failed("infra", f"{RETURNED_OUTCOME} carries no {FIXABLE_FIELD}")
        gate_round = await asyncio.to_thread(
            resolve_gate_round, self._repo_root, self._state_dir, self._branch, self._gate_key
        )
        plan = test_fix_plan_path(self._state_dir, self._branch, self._gate_key, gate_round.number)
        if not await asyncio.to_thread((self._repo_root / plan).is_file):
            return Failed("agent", f"{WRITER_AGENT} {RETURNED_OUTCOME} and wrote no {plan}")
        if fixable == 0:
            return Completed(NOT_FIXABLE_OUTCOME, result.detail)
        return result

    async def _gate(self, dispatch: Dispatch, result: Completed) -> NodeResult:
        if result.outcome == BLOCKER_OUTCOME:
            self._record_blocker(self._documents(dispatch.node) or {})
            return result
        if result.outcome not in VERDICT_OUTCOMES:
            return result
        detail = result.detail
        if detail is None or not detail.strip():
            return Failed("infra", f"{result.outcome} carries no {FINDINGS_FILE_FIELD}")
        named = self._repo_relative(detail)
        if not await asyncio.to_thread((self._repo_root / named).is_file):
            return Failed("agent", f"{GATE_AGENT} {result.outcome} named {named} but wrote no file")
        if result.outcome == FAIL_OUTCOME:
            self._memory.record_findings(named)
        return result

    def _record_blocker(self, document: Mapping[str, object]) -> None:
        blocker = document.get(BLOCKER_FIELD)
        if isinstance(blocker, str):
            self._memory.record_blocker(blocker)

    def _repo_relative(self, detail: str) -> str:
        path = Path(detail)
        if path.is_absolute() and path.is_relative_to(self._repo_root):
            return path.relative_to(self._repo_root).as_posix()
        return detail
