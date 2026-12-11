"""`FixPlanPromptBuilder`, the Run gates row's `AgentPromptBuilder` for G.2's dispatch nodes, and
`FixPlanMemory`, one drive's last architecture-gate `FAIL` findings file.

The rule:
- Each prompt is a `gate_templates/` file beside this module, read through `importlib.resources`
  less its one trailing newline, each cut byte for byte from
  `plugin/instructions/plan_orchestration_instructions_core.md` →
  `### G.2 Write and review the test fix plan`. Every dispatch derives the round anew:
  `resolve_gate_round` under `TASK_GATE_KEY`, `j` its number, and `gate_answer_pairs` its pairs.
- `WRITER_AGENT` at `WRITE_NODE` or `ANSWER_NODE` takes `write.md`, at `REVISE_NODE` `revise.md`.
  `<branch>` is the branch; `<log>` `gate_log_path` of `gate_label(TASK_GATE_KEY, j)`;
  `<paths or none>` `earlier_gate_logs` joined by `, `, or `none`; `<test_fix_plan_path>` round
  `j`'s index; `<findings_file>` `FixPlanMemory.findings()`, none recorded at `revise` being a
  `ValueError`. With pairs, `<question_file> + <answer_file>` is each pair as
  `<question> + <answer>`, joined by `; `; with none, `PARK_CLAUSE` is cut from the template.
- `GATE_AGENT` at `GATE_NODE` takes `gate.md`: `<test_fix_plan_path>`, `<test_fix_findings_dir>`,
  `<log>`, `<test_fix_review_folder>` and `<test_fix_review_index>`, the last
  `records/round_files.py` → `next_review_index` over the rendered review folder, never the
  `iteration` counter.
- The tokens are replaced in one pass over the whole text, so a substituted value is never
  rescanned. A dispatch equal to one built before, in the same round with the same recorded
  findings file, returns its earlier text. Any other node, or a node dispatched to another agent,
  is a `ValueError`; a `RecordError` propagates.

Deliberately not covered:
- Reading returns, recording the gate's `FAIL` findings file into `FixPlanMemory`, and narrating
  heartbeats: the Run gates row's executor.
- The parks: `host/gate_parks.py`.
- The clause's answer files: only their paths are passed, their contents never opened here.
"""

import functools
import re
from collections.abc import Mapping
from importlib.resources import files
from pathlib import Path
from typing import Final

from graphscene import Dispatch

from devscene_flow_host.host.gate_rounds import (
    TASK_GATE_KEY,
    GateRound,
    gate_answer_pairs,
    resolve_gate_round,
)
from devscene_flow_host.host.loop_prompts import PARK_PAIR_JOIN, PARK_PAIR_SEPARATOR
from devscene_flow_host.records.gate_lane import earlier_gate_logs, gate_label, gate_log_path
from devscene_flow_host.records.round_files import next_review_index
from devscene_flow_host.records.test_fix_plans import (
    test_fix_findings_dir,
    test_fix_plan_path,
    test_fix_review_folder,
)

GATE_TEMPLATE_DIRECTORY: Final = "gate_templates"
WRITE_TEMPLATE: Final = "write.md"
REVISE_TEMPLATE: Final = "revise.md"
GATE_TEMPLATE: Final = "gate.md"
WRITE_NODE: Final = "write"
ANSWER_NODE: Final = "answer"
REVISE_NODE: Final = "revise"
GATE_NODE: Final = "gate"
WRITER_AGENT: Final = "test-fix-plan-writer"
GATE_AGENT: Final = "architecture-reviewer"
PARK_CLAUSE: Final = " Park answer: <question_file> + <answer_file>."
PARK_PAIRS_TOKEN: Final = "<question_file> + <answer_file>"
NO_EARLIER_LOGS: Final = "none"
EARLIER_LOG_SEPARATOR: Final = ", "


@functools.cache
def gate_template(name: str) -> str:
    resource = files("devscene_flow_host.host") / GATE_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


def _render(template: str, values: Mapping[str, str]) -> str:
    literals = sorted(values, key=len, reverse=True)
    pattern = re.compile("|".join(re.escape(literal) for literal in literals))
    return pattern.sub(lambda match: values[match.group(0)], template)


class FixPlanMemory:
    def __init__(self) -> None:
        self._findings: str | None = None

    def record(self, path: str) -> None:
        self._findings = path

    def findings(self) -> str | None:
        return self._findings


class FixPlanPromptBuilder:
    def __init__(
        self, *, repo_root: Path, state_dir: str, branch: str, memory: FixPlanMemory
    ) -> None:
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._memory = memory
        self._built: list[tuple[tuple[Dispatch, int, str | None], str]] = []

    def __call__(self, dispatch: Dispatch) -> str:
        gate_round = resolve_gate_round(
            self._repo_root, self._state_dir, self._branch, TASK_GATE_KEY
        )
        key = (dispatch, gate_round.number, self._memory.findings())
        for built, text in self._built:
            if built == key:
                return text
        text = self._build(dispatch, gate_round)
        self._built.append((key, text))
        return text

    def _build(self, dispatch: Dispatch, gate_round: GateRound) -> str:
        node, agent = dispatch.node, dispatch.agent
        writer = node in (WRITE_NODE, ANSWER_NODE, REVISE_NODE) and agent == WRITER_AGENT
        gate = node == GATE_NODE and agent == GATE_AGENT
        if not writer and not gate:
            raise ValueError(f"FixPlanPromptBuilder builds no prompt for '{agent}' at '{node}'")
        findings = self._memory.findings()
        if node == REVISE_NODE and findings is None:
            raise ValueError(f"{REVISE_NODE} dispatch has no recorded architecture findings file")
        root, state_dir, branch = self._repo_root, self._state_dir, self._branch
        j = gate_round.number
        log = gate_log_path(state_dir, branch, gate_label(TASK_GATE_KEY, j))
        plan = test_fix_plan_path(state_dir, branch, TASK_GATE_KEY, j)
        if gate:
            folder = test_fix_review_folder(state_dir, branch, TASK_GATE_KEY, j)
            return _render(
                gate_template(GATE_TEMPLATE),
                {
                    "<test_fix_plan_path>": plan,
                    "<test_fix_findings_dir>": test_fix_findings_dir(
                        state_dir, branch, TASK_GATE_KEY, j
                    ),
                    "<log>": log,
                    "<test_fix_review_folder>": folder,
                    "<test_fix_review_index>": str(next_review_index(root / folder)),
                },
            )
        pairs = gate_answer_pairs(root, state_dir, branch, TASK_GATE_KEY, gate_round)
        template = gate_template(REVISE_TEMPLATE if node == REVISE_NODE else WRITE_TEMPLATE)
        values = {"<branch>": branch, "<log>": log, "<test_fix_plan_path>": plan}
        if node == REVISE_NODE and findings is not None:
            values["<findings_file>"] = findings
        else:
            earlier = earlier_gate_logs(root, state_dir, branch, TASK_GATE_KEY, j)
            values["<paths or none>"] = EARLIER_LOG_SEPARATOR.join(earlier) or NO_EARLIER_LOGS
        if pairs:
            values[PARK_PAIRS_TOKEN] = PARK_PAIR_SEPARATOR.join(
                pair.question + PARK_PAIR_JOIN + pair.answer for pair in pairs
            )
        else:
            template = template.replace(PARK_CLAUSE, "")
        return _render(template, values)
