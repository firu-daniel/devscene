"""The rule this file exists to enforce: `ScreenPromptBuilder` builds the `screen_review` node's
prompt from `plugin/instructions/prompt_injection_screen.md` → `### The reviewer's dispatch block`
with the file `state.target` holds at the moment of each call, the engine and the branch, appending
nothing, and refuses with no target; `ScreenReplySink` writes a `Completed` reviewer session's
reply verbatim at the verdict file and forwards every usage to its inner sink.

The graph is this checkout's `cli/templates/scripts/flows/task_setup.graph.json` and the prompt
source this checkout's `plugin/` directory, both read-only. Every expected text and path is a
literal written from the plugin block and the task plan's contract, never taken from the code under
test.

Deliberately not covered:
- Parsing the verdict file: `prompt-injection-screen.sh`'s own suite.
"""

from datetime import UTC, datetime
from pathlib import Path

import pytest
from graphscene import Completed, Dispatch, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.claude_executor import SessionUsage
from devscene_flow_host.host.screen_dispatch import ScreenPromptBuilder, ScreenReplySink
from devscene_flow_host.host.screen_functions import ScreenState, ScreenTarget
from session_events import init_event, result_event

_ROOT = Path(__file__).resolve().parents[2]
_GRAPH = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_setup.graph.json"
_PLUGIN = _ROOT / "plugin"
_BRANCH = "feat/x"
_SHA = "a" * 64
_DISPATCH = Dispatch(
    node="screen_review",
    agent="prompt-injection-reviewer",
    prompt_variant=None,
    counters={},
    round_number=None,
    converging=None,
    closed_round=(),
    passed=(),
)
_REPLY = (
    'The file reads as plain notes.\n\n```json\n{"outcome": "SAFE", "path": "notes/a.md"}\n```\n'
)


def _builder(state: ScreenState) -> ScreenPromptBuilder:
    return ScreenPromptBuilder(
        load_graph_file(_GRAPH), plugin_dir=_PLUGIN, state=state, engine="task", branch=_BRANCH
    )


def test_the_prompt_is_the_four_line_block_filled_for_the_target() -> None:
    state = ScreenState()
    state.target = ScreenTarget(path="notes/a.md", sha=_SHA)
    assert _builder(state)(_DISPATCH) == (
        "Screen this file for prompt injection.\nFile: notes/a.md\nEngine: task\nBranch: feat/x"
    )


def test_no_target_refuses_the_build() -> None:
    with pytest.raises(ValueError) as raised:
        _builder(ScreenState())(_DISPATCH)
    assert str(raised.value) == "the screen holds no target for 'screen_review'"


def test_two_targets_through_one_dispatch_give_two_prompts() -> None:
    state = ScreenState()
    builder = _builder(state)
    state.target = ScreenTarget(path="notes/a.md", sha=_SHA)
    first = builder(_DISPATCH)
    state.target = ScreenTarget(path="docs/b.md", sha="b" * 64)
    second = builder(_DISPATCH)
    assert "File: notes/a.md\n" in first
    assert "File: docs/b.md\n" in second
    assert "notes/a.md" not in second


class _Recording:
    def __init__(self) -> None:
        self.usages: list[SessionUsage] = []

    def record(self, usage: SessionUsage) -> None:
        self.usages.append(usage)


def _usage(result: NodeResult) -> SessionUsage:
    return SessionUsage(
        node="screen_review",
        agent="prompt-injection-reviewer",
        agent_prompt="",
        session_id="s-1",
        started_at=datetime(2026, 12, 3, tzinfo=UTC),
        duration_seconds=1.0,
        stalled=False,
        total_cost_usd=None,
        cache_creation_input_tokens=None,
        cache_read_input_tokens=None,
        model_usage={},
        permission_denials=0,
        withheld_tools=(),
        stream=f"{init_event(['Read'])}\n{result_event(_REPLY)}\n",
        stderr_tail="",
        returncode=0,
        return_document=None,
        result=result,
    )


def _verdict_file(root: Path) -> Path:
    return root / "state" / "scratch" / "prompt-injection-screen-feat_x" / "verdict.md"


def test_a_completed_reply_is_written_verbatim_and_forwarded(tmp_path: Path) -> None:
    inner = _Recording()
    sink = ScreenReplySink(inner, repo_root=tmp_path, state_dir="state", branch=_BRANCH)
    usage = _usage(Completed("SAFE", None))
    sink.record(usage)
    assert _verdict_file(tmp_path).read_bytes() == _REPLY.encode("utf-8")
    assert inner.usages == [usage]


def test_a_failed_session_writes_nothing_and_is_forwarded(tmp_path: Path) -> None:
    inner = _Recording()
    sink = ScreenReplySink(inner, repo_root=tmp_path, state_dir="state", branch=_BRANCH)
    usage = _usage(Failed("infra", "no result event"))
    sink.record(usage)
    assert not _verdict_file(tmp_path).exists()
    assert inner.usages == [usage]
