"""`ScreenPromptBuilder`, the setup graph's `AgentPromptBuilder`, and `ScreenReplySink`, the
`UsageSink` that writes the reviewer's reply where `prompt-injection-screen.sh verdict` reads it.

The rule: the reviewer is dispatched and its return handed over as
`plugin/instructions/prompt_injection_screen.md` step 3 states.
- Construction cuts each dispatch node's block through `records/prompt_blocks.py`, and raises
  `ValueError` for a node that declares no `promptSource` or whose heading carries a block count
  other than 1; a source that does not parse or read raises unchanged.
- Each call reads `state.target` afresh and rebuilds the prompt from the cut block, replacing
  `<repo-relative path>` with the target's path, `<engine>` and `<branch>`, and appending nothing:
  no pairs, no `context_notes:` line. A setup-graph `Dispatch` carries no per-file value, so
  nothing is cached on it. With no target it raises `ValueError` before any launch.
- `ScreenReplySink` writes `reply_text(usage.stream)` verbatim — the reply alone, a form the step's
  verdict file admits — to `repo_root / verdict_file_path(state_dir, branch)` for a `Completed`
  `SCREEN_AGENT` usage with a reply, creating the directory and replacing the file through a
  temporary file beside it; it writes nothing otherwise, and forwards every usage unchanged to its
  inner sink after the write.

Deliberately not covered:
- Parsing the verdict: the script's, through `host/screen_functions.py` → `screen_verdict`.
- Building the `ClaudeExecutor` and acting on the node's result: `host/setup_run.py`'s.
"""

import os
import re
import tempfile
from pathlib import Path
from typing import Final

from graphscene import Completed, Dispatch, DispatchNode, FlowGraph

from devscene_flow_host.host.claude_executor import SessionUsage, UsageSink
from devscene_flow_host.host.screen_calls import SCREEN_AGENT, verdict_file_path
from devscene_flow_host.host.screen_functions import ScreenState
from devscene_flow_host.host.session_stream import reply_text
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks

PATH_TOKEN: Final = "<repo-relative path>"
ENGINE_TOKEN: Final = "<engine>"
BRANCH_TOKEN: Final = "<branch>"
_TOKENS: Final = re.compile(
    "|".join(re.escape(token) for token in (PATH_TOKEN, ENGINE_TOKEN, BRANCH_TOKEN))
)


class ScreenPromptBuilder:
    """Builds the screen reviewer's prompt for the target `state` holds at each call."""

    def __init__(
        self,
        graph: FlowGraph,
        *,
        plugin_dir: Path,
        state: ScreenState,
        engine: str,
        branch: str,
    ) -> None:
        self._state = state
        self._engine = engine
        self._branch = branch
        self._blocks: dict[str, str] = {}
        for name, node in graph.nodes.items():
            if not isinstance(node, DispatchNode):
                continue
            if node.prompt_source is None:
                raise ValueError(
                    f"ScreenPromptBuilder: dispatch node '{name}' declares no promptSource"
                )
            source = parse_prompt_source(node.prompt_source)
            blocks = read_prompt_blocks(plugin_dir, source)
            if len(blocks) != 1:
                raise ValueError(
                    f"ScreenPromptBuilder: the heading '{source.heading}' carries {len(blocks)} "
                    f"fenced block(s) in '{source.document}', where node '{name}' needs 1"
                )
            self._blocks[name] = blocks[0]

    def __call__(self, dispatch: Dispatch) -> str:
        block = self._blocks.get(dispatch.node)
        if block is None:
            raise ValueError(f"graph has no dispatch node '{dispatch.node}'")
        target = self._state.target
        if target is None:
            raise ValueError(f"the screen holds no target for '{dispatch.node}'")
        values = {PATH_TOKEN: target.path, ENGINE_TOKEN: self._engine, BRANCH_TOKEN: self._branch}
        # One pass, so a token inside a substituted value stays literal.
        return _TOKENS.sub(lambda match: values[match.group(0)], block)


class ScreenReplySink:
    """Writes the screen reviewer's reply to the verdict file, then forwards the usage."""

    def __init__(self, inner: UsageSink, *, repo_root: Path, state_dir: str, branch: str) -> None:
        self._inner = inner
        self._path = repo_root / verdict_file_path(state_dir, branch)

    def record(self, usage: SessionUsage) -> None:
        if usage.agent == SCREEN_AGENT and isinstance(usage.result, Completed):
            reply = reply_text(usage.stream)
            if reply is not None:
                _write_replacing(self._path, reply)
        self._inner.record(usage)


def _write_replacing(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
