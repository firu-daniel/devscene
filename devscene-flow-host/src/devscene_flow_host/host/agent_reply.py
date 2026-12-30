"""Judges the text a terminal session got back from its `Agent` tool into the `NodeResult` and
return document a headless session's stream gives.

The rule: `unwrap_agent_result` takes the reply out of the whole `Agent` result by the form
`plugin/instructions/agent_return_contract.md` → `## Reading a return` point 1 gives. No bash reader
but `cli/templates/scripts/prompt-injection-screen.sh` → `pis_unwrap_vlines` reads this form. In
order, the result holds:
1. whole-line `<tools-used-before-summary>…</tools-used-before-summary>` elements, at column 0 or
   indented by two spaces, then at most one harness notice line, indented by two spaces, with blank
   lines among them;
2. a column-0 frame line opening `[Subagent hand-back]`;
3. the reply, every non-blank line indented by two spaces, which are removed. When no notice
   preceded the frame, the reply's first non-blank line may be that notice, and it is dropped;
4. optionally, a column-0 line opening `agentId: ` and at most one `<usage>` block.
Only that whole shape is unwrapped. A text with no frame, or with any other text around the reply,
is the reply as it stands.

`judge_agent_result` judges the reply, and the first clause that holds decides:
1. a blank reply — `undelivered`;
2. no return block, and an overload marker in the reply — `undelivered`;
3. otherwise `judge_return`'s answer, each `<\\` whose next character is not `"`, `/` or `\\` first
   read as those two literal characters: Claude Code rewrites a control tag that way in a
   handed-back reply. `AgentReading.reply` keeps the reply without that change.

Departures from `pis_unwrap_vlines`:
- The notice is known by its opening alone, and the `<usage>` block may hold any text without a
  `<`.

Deliberately not covered:
- The session's tool list and its usage, which an `Agent` result does not carry: no withheld or
  undeclared tool is reported, and no cost.
- Launching the agent, and storing or printing what it returned: the caller's.
"""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from graphscene import Failed, NodeResult

from devscene_flow_host.host.session_stream import judge_return, overload_failure, return_block
from devscene_flow_host.records.plugin_contracts import AgentContract

_INDENT: Final = "  "
_FRAME: Final = "[Subagent hand-back]"
_NOTICE: Final = f"{_INDENT}[harness: subagent output matched instruction-shaped pattern(s): "
_AGENT_ID: Final = "agentId: "
_TOOLS_USED: Final = re.compile(
    r"(?:  )?<tools-used-before-summary>[^<>]+</tools-used-before-summary>"
)
_AFTER_AGENT_ID: Final = re.compile(r"\s*(?:^<usage>[^<]*</usage>\s*)?", re.MULTILINE)
_NEUTRALIZED: Final = re.compile(r'<\\(?!["/\\])')


@dataclass(frozen=True)
class AgentReading:
    result: NodeResult
    return_document: Mapping[str, object] | None
    reply: str


def judge_agent_result(text: str, contract: AgentContract, cwd: Path) -> AgentReading:
    reply = unwrap_agent_result(text)
    if not reply.strip():
        return AgentReading(Failed("undelivered", "the agent returned nothing"), None, reply)
    if return_block(reply) is None:
        overloaded = overload_failure(reply)
        if overloaded is not None:
            return AgentReading(overloaded, None, reply)
    result, document = judge_return(_NEUTRALIZED.sub(r"<\\\\", reply), contract, cwd)
    return AgentReading(result, document, reply)


def unwrap_agent_result(text: str) -> str:
    lines = text.replace("\r\n", "\n").split("\n")
    opened = _frame(lines)
    if opened is None:
        return text
    frame, notice_allowed = opened
    reply: list[str] = []
    for index in range(frame + 1, len(lines)):
        line = lines[index]
        if line.startswith(_AGENT_ID):
            if _AFTER_AGENT_ID.fullmatch("\n".join(lines[index + 1 :])) is None:
                return text
            break
        if line.strip():
            if not line.startswith(_INDENT):
                return text
            is_notice = notice_allowed and line.startswith(_NOTICE)
            notice_allowed = False
            if is_notice:
                continue
        reply.append(line.removeprefix(_INDENT))
    return "\n".join(reply)


def _frame(lines: Sequence[str]) -> tuple[int, bool] | None:
    """The frame line's index, and whether the reply may still open with the notice."""
    notice_seen = False
    for index, line in enumerate(lines):
        if line.startswith(_FRAME):
            return index, not notice_seen
        if not line.strip():
            continue
        if notice_seen:
            return None
        if line.startswith(_NOTICE):
            notice_seen = True
        elif _TOOLS_USED.fullmatch(line) is None:
            return None
    return None
