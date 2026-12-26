"""The `task_run_gates` graph's function nodes as one GraphScene `FunctionHost`,
`RunGatesFunctions`, with `RUN_GATES_FUNCTIONS`, the table of their step-mode outcomes, and
`RUN_GATES_EXEMPT`, the functions exempt from the boundary time check.

The rule: each function runs one effect, checks before it acts, and is safe to run again. The round
is derived from the tree by `host/gate_rounds.py` → `resolve_gate_round` with the constructor's
`gate_key` on every call, never carried in memory (G.0); every gate label, test fix plan path and
review folder is that key's.
- The constructor's `gate_key` and `entry` are `TASK_GATE_KEY` and `RUN_GATES_ENTRY` for the task
  engine, their defaults; a user-review round `<n>` passes `review_gate_key(<n>)`,
  `USER_REVIEW_RUN_GATES_ENTRY` and a `fix_loop`. Every narrated line keeps its `G:` prefix for a
  round, since the user-review core keeps the `G` phase tag
  (`plugin/instructions/user_review_fixes_instructions_core.md` → `## Phase G — Run gates`).
- `resolve_gate_round` has no effect. Arm `run` narrates `G: round <j> runs its gates` and answers
  `Completed(RUN_OUTCOME)`; `answer` narrates `G: round <j> is pending an answer; the driver writes
  its test fix plan in answer mode` and answers `Completed(ANSWER_OUTCOME)`; `fix` narrates
  `FIX_LINE`, for every gate key, and answers `Completed(FIX_OUTCOME)`.
- `run_gate_round` answers `Completed(INTERRUPTED_OUTCOME)` without launching on an arm other than
  `run`, so `resolve` re-decides. Otherwise it runs `host/gate_round.py` → `run_gate_round` with
  label `gate_label(gate_key, j)` and the constructor's `read_process_table` (by default
  `gate_round.read_process_table`, the real `ps` read), mapping `pass` / `fail` / `interrupted` to
  `PASSED_OUTCOME` / `FAILED_OUTCOME` / `INTERRUPTED_OUTCOME`, except that a `fail` at round
  `MAX_GATE_ROUNDS` or later narrates `G: round <j> failed at the round cap of <cap>; the run
  parks` and answers `Completed(ROUND_CAP_OUTCOME)`.
- The constructor's `terminal`, given in a run typed in a terminal alone, is asked for the round's
  `TerminalRound` by its label, once per `run_gate_round` call and before anything else the call
  does, on any arm. `GateRoundRunning` then propagates.
- `pick_entry`, `check_review_limit`, `advance_layer` and `commit_entry` on the `fix` arm run
  through the constructor's `fix_loop`, as `GateFixLoop.functions(j).run(call)`; without one each
  is `Failed("agent", "<function> at '<node>': no fix loop was given")`, before any effect. On any
  other arm the round has no open finding: `pick_entry` is `Completed(DONE_OUTCOME)`, which ends
  the loop; `commit_entry` is `Completed(NO_WORK_OUTCOME)`, so an answered commit park whose commit
  had already ticked the last finding goes on through `pick`; `check_review_limit` and
  `advance_layer` are `Failed("agent", "<function> at '<node>': round <j> has no open finding")`.
- A `pick_entry` the loop would answer `done` on the `fix` arm is `Failed("agent", "pick_entry at
  '<node>': <index> has an open entry its readiness list does not hold")`: the arm matches an open
  entry by `has_open_entry`, the loop by the stricter `read_readiness`, and `done` would send the
  walk `resolve` → `pick` → `resolve` for ever.
- `commit_test_fix_plan` is `plan_orchestration_instructions_core.md` → `### G.3 Commit the test
  fix plan`, over the round `j` resolved once, before any effect. When round `j`'s index is not a
  file and round `j − 1`'s is tracked and unmodified, round `j − 1`'s commit already landed — a
  committed plan with no open entry reads complete unless it is pending an answer, when the round
  is still `j` and its index is a file — and no wrapper runs. Otherwise a missing index is
  `Failed("agent", "commit_test_fix_plan at '<node>': round <j> has no test fix plan at <path>")`
  before any effect, and an existing one is committed by `commit_review_file` with `plan` the
  index, `extra` `test_fix_review_folder(…, j)` always, `leave_out` the answer of the constructor's
  `leave_out`, asked right before the wrapper call and `None` by default, and no flip, mapped by
  `commit_outcome` over `landed_wrong_reason` with no flip. The wrapper's nothing-to-commit exit is
  the commit already landed when the index is tracked and unmodified, and otherwise
  `Completed(LANDED_WRONG_OUTCOME, …)`. A landed index's text — read from the working file, which
  every landed path leaves equal to the commit — with no readiness entry and no `Park answer
  consumed:` line answers `Completed(UNFIXABLE_OUTCOME)`, any other `Completed(COMMITTED_OUTCOME)`;
  either narrates `G: round <j>'s test fix plan committed: <sha> <subject>`, `<sha>` `not
  reported` when none was printed, then calls the constructor's `on_plan_committed` once.
- `flip_run_gates` is `Failed("agent", "flip_run_gates at '<node>': round <j> has no pass
  verdict")` unless the round's lane reads `pass`, before any effect. Then it flips `entry` with
  `flip_ledger_entry` and always makes the unpushed `ledger-flip` commit with `--entry <entry>`,
  mapped by `commit_outcome` over `landed_wrong_reason` with no flip, as `host/entry_loop.py` →
  `EntryLoopFunctions._flip` does; an entry already `[x]` reaches the commit and reads
  `committed`. A `committed` outcome narrates `G: ledger entry <entry> ticked: <sha> <subject>`,
  `<sha>` `not reported` when the call printed none.
- `push_branch` runs `host/push_points.py` → `push_branch` mapped by `push_outcome`; a refused
  push's `PushPointError` propagates.
- A `GateRoundError`, another `CommitPointError` or a `RecordError` is mapped by `commit_failure`:
  a wrapper ref lock is `Failed("infra", …)`, the rest `Failed("agent", <its message>)`.
- The commit wrapper, the push script and the launcher come from the main checkout; the one script
  run from the run copy is `host/gate_round.py`'s. An unknown function raises `ValueError`.

Deliberately not covered:
- The gate round's own launch and wait: `host/gate_round.py`'s.
- The loop's own picking, advancing and committing: `host/entry_loop.py`'s, per round through
  `host/fix_loop.py`.
- The walk, its signals, its exits, the pause record, its dispatches, parks and answer pairs: the
  row runner's.
- An `End` with the entry still open, which is a fault: `host/engine_run.py`'s.
- Reading `RUN_GATES_EXEMPT`: the boundary rule's.
"""

import asyncio
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    commit_artifact,
    commit_review_file,
    commit_wrapper_path,
    flip_ledger_entry,
    landed_wrong_reason,
)
from devscene_flow_host.host.entry_loop import (
    ADVANCE_LAYER,
    CHECK_REVIEW_LIMIT,
    COMMIT_ENTRY,
    DONE_OUTCOME,
    NO_WORK_OUTCOME,
    PICK_ENTRY,
)
from devscene_flow_host.host.entry_loop import FUNCTIONS as LOOP_FUNCTIONS
from devscene_flow_host.host.fix_loop import FIX_ARM, GateFixLoop
from devscene_flow_host.host.gate_round import (
    GateRoundError,
    GateRoundKind,
    GateRoundRequest,
    ProcessTableReader,
    TerminalRound,
    read_process_table,
    run_gate_round,
)
from devscene_flow_host.host.gate_rounds import (
    MAX_GATE_ROUNDS,
    TASK_GATE_KEY,
    GateRound,
    resolve_gate_round,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    LANDED_WRONG_OUTCOME,
    PUSH_BRANCH,
    PUSHED_OUTCOME,
    commit_failure,
    commit_outcome,
    push_outcome,
)
from devscene_flow_host.host.push_points import PushPointError, push_branch, push_script_path
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.gate_lane import gate_label, read_gate_lane
from devscene_flow_host.records.git_tracked import is_tracked
from devscene_flow_host.records.ledger import RUN_GATES_ENTRY
from devscene_flow_host.records.test_fix_plans import (
    has_any_entry,
    has_park_answer_consumed,
    read_index_text,
    test_fix_plan_path,
    test_fix_review_folder,
)
from devscene_flow_host.records.worktree_status import modified_tracked_paths

RESOLVE_GATE_ROUND: Final = "resolve_gate_round"
RUN_GATE_ROUND: Final = "run_gate_round"
FLIP_RUN_GATES: Final = "flip_run_gates"
COMMIT_TEST_FIX_PLAN: Final = "commit_test_fix_plan"
RUN_OUTCOME: Final = "run"
ANSWER_OUTCOME: Final = "answer"
FIX_OUTCOME: Final = "fix"
PASSED_OUTCOME: Final = "passed"
FAILED_OUTCOME: Final = "failed"
ROUND_CAP_OUTCOME: Final = "round_cap"
INTERRUPTED_OUTCOME: Final = "interrupted"
UNFIXABLE_OUTCOME: Final = "unfixable"
RUN_GATES_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        RESOLVE_GATE_ROUND: RUN_OUTCOME,
        RUN_GATE_ROUND: PASSED_OUTCOME,
        FLIP_RUN_GATES: COMMITTED_OUTCOME,
        PUSH_BRANCH: PUSHED_OUTCOME,
        COMMIT_TEST_FIX_PLAN: COMMITTED_OUTCOME,
        PICK_ENTRY: LOOP_FUNCTIONS[PICK_ENTRY],
        ADVANCE_LAYER: LOOP_FUNCTIONS[ADVANCE_LAYER],
        COMMIT_ENTRY: LOOP_FUNCTIONS[COMMIT_ENTRY],
        CHECK_REVIEW_LIMIT: LOOP_FUNCTIONS[CHECK_REVIEW_LIMIT],
    }
)
RUN_GATES_EXEMPT: Final = frozenset({RUN_GATE_ROUND})
RUN_LINE: Final = "G: round {j} runs its gates"
ANSWER_LINE: Final = (
    "G: round {j} is pending an answer; the driver writes its test fix plan in answer mode"
)
FIX_LINE: Final = "G: round {j}'s test fix plan has open findings; the driver fixes them"
ROUND_CAP_LINE: Final = "G: round {j} failed at the round cap of {cap}; the run parks"
TICKED_LINE: Final = "G: ledger entry {entry} ticked: {sha} {subject}"
COMMITTED_PLAN_LINE: Final = "G: round {j}'s test fix plan committed: {sha} {subject}"
NO_PASS_ERROR: Final = "{function} at '{node}': round {j} has no pass verdict"
NO_PLAN_ERROR: Final = "{function} at '{node}': round {j} has no test fix plan at {path}"
NO_FIX_LOOP_ERROR: Final = "{function} at '{node}': no fix loop was given"
NO_OPEN_FINDING_ERROR: Final = "{function} at '{node}': round {j} has no open finding"
UNLISTED_ENTRY_ERROR: Final = (
    "{function} at '{node}': {path} has an open entry its readiness list does not hold"
)
NOT_LANDED_REASON: Final = (
    "{path}: the wrapper reported nothing to commit, but the index is not committed"
)
_FIX_LOOP_FUNCTIONS: Final = frozenset(
    {PICK_ENTRY, CHECK_REVIEW_LIMIT, ADVANCE_LAYER, COMMIT_ENTRY}
)
_LEDGER_FLIP_ARTIFACT: Final = "ledger-flip"
_NOT_REPORTED: Final = "not reported"
_ROUND_OUTCOMES: Final[Mapping[GateRoundKind, str]] = MappingProxyType(
    {
        "pass": PASSED_OUTCOME,
        "fail": FAILED_OUTCOME,
        "interrupted": INTERRUPTED_OUTCOME,
    }
)


class RunGatesFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        narrate: Callable[[str], None],
        environ: Mapping[str, str],
        observations: Observations,
        read_process_table: ProcessTableReader = read_process_table,
        on_plan_committed: Callable[[], None] = lambda: None,
        fix_loop: GateFixLoop | None = None,
        gate_key: str = TASK_GATE_KEY,
        entry: str = RUN_GATES_ENTRY,
        leave_out: Callable[[], str | None] = lambda: None,
        terminal: Callable[[str], TerminalRound] | None = None,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._narrate = narrate
        self._environ = environ
        self._observations = observations
        self._read_process_table = read_process_table
        self._on_plan_committed = on_plan_committed
        self._fix_loop = fix_loop
        self._gate_key = gate_key
        self._entry = entry
        self._leave_out = leave_out
        self._terminal = terminal

    def provides(self, function: str) -> bool:
        return function in RUN_GATES_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in RUN_GATES_FUNCTIONS:
            raise ValueError(f"RunGatesFunctions provides no function '{call.function}'")
        try:
            return await self._run(call)
        except PushPointError:
            raise
        except GateRoundError as error:
            return Failed("agent", str(error))
        except (CommitPointError, RecordError) as error:
            return commit_failure(error)

    async def _run(self, call: Call) -> NodeResult:
        if call.function == PUSH_BRANCH:
            pushed = await push_branch(push_script_path(self._main_repo), self._repo_root)
            return push_outcome(pushed, self._observations)
        gate_round = await asyncio.to_thread(
            resolve_gate_round, self._repo_root, self._state_dir, self._branch, self._gate_key
        )
        if call.function == RESOLVE_GATE_ROUND:
            return self._resolve(gate_round)
        if call.function == RUN_GATE_ROUND:
            return await self._run_round(gate_round)
        if call.function == COMMIT_TEST_FIX_PLAN:
            return await self._commit_plan(call, gate_round)
        if call.function in _FIX_LOOP_FUNCTIONS:
            return await self._fix(call, gate_round)
        return await self._flip(call, gate_round)

    def _resolve(self, gate_round: GateRound) -> NodeResult:
        j = gate_round.number
        if gate_round.arm == "run":
            self._narrate(RUN_LINE.format(j=j))
            return Completed(RUN_OUTCOME)
        if gate_round.arm == "answer":
            self._narrate(ANSWER_LINE.format(j=j))
            return Completed(ANSWER_OUTCOME)
        self._narrate(FIX_LINE.format(j=j))
        return Completed(FIX_OUTCOME)

    async def _fix(self, call: Call, gate_round: GateRound) -> NodeResult:
        j = gate_round.number
        if gate_round.arm != FIX_ARM:
            if call.function == PICK_ENTRY:
                return Completed(DONE_OUTCOME)
            if call.function == COMMIT_ENTRY:
                return Completed(NO_WORK_OUTCOME)
            return Failed(
                "agent", NO_OPEN_FINDING_ERROR.format(function=call.function, node=call.node, j=j)
            )
        if self._fix_loop is None:
            return Failed("agent", NO_FIX_LOOP_ERROR.format(function=call.function, node=call.node))
        result = await self._fix_loop.functions(j).run(call)
        if call.function == PICK_ENTRY and result == Completed(DONE_OUTCOME):
            path = test_fix_plan_path(self._state_dir, self._branch, self._gate_key, j)
            return Failed(
                "agent",
                UNLISTED_ENTRY_ERROR.format(function=call.function, node=call.node, path=path),
            )
        return result

    async def _run_round(self, gate_round: GateRound) -> NodeResult:
        label = gate_label(self._gate_key, gate_round.number)
        terminal = None if self._terminal is None else self._terminal(label)
        if gate_round.arm != "run":
            return Completed(INTERRUPTED_OUTCOME)
        result = await run_gate_round(
            GateRoundRequest(
                main_repo=self._main_repo,
                worktree=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                label=label,
                gate_round=gate_round.number,
                narrate=self._narrate,
                environ=self._environ,
            ),
            read_process_table=self._read_process_table,
            terminal=terminal,
        )
        if result.kind == "fail" and gate_round.number >= MAX_GATE_ROUNDS:
            self._narrate(ROUND_CAP_LINE.format(j=gate_round.number, cap=MAX_GATE_ROUNDS))
            return Completed(ROUND_CAP_OUTCOME)
        return Completed(_ROUND_OUTCOMES[result.kind])

    def _unmodified_tracked(self, rel: str) -> bool:
        return is_tracked(self._repo_root, rel) and not modified_tracked_paths(
            self._repo_root, [rel]
        )

    async def _commit_plan(self, call: Call, gate_round: GateRound) -> NodeResult:
        j = gate_round.number
        plan = test_fix_plan_path(self._state_dir, self._branch, self._gate_key, j)
        if not (self._repo_root / plan).is_file():
            previous = test_fix_plan_path(self._state_dir, self._branch, self._gate_key, j - 1)
            if j > 1 and await asyncio.to_thread(self._unmodified_tracked, previous):
                return await self._landed(j - 1, previous, None, None)
            return Failed(
                "agent",
                NO_PLAN_ERROR.format(function=COMMIT_TEST_FIX_PLAN, node=call.node, j=j, path=plan),
            )
        result = await commit_review_file(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            plan=plan,
            flip=None,
            extra=test_fix_review_folder(self._state_dir, self._branch, self._gate_key, j),
            leave_out=self._leave_out(),
        )
        if not result.committed and not await asyncio.to_thread(self._unmodified_tracked, plan):
            return Completed(LANDED_WRONG_OUTCOME, NOT_LANDED_REASON.format(path=plan))
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome != COMMITTED_OUTCOME:
            return outcome
        return await self._landed(j, plan, result.commit_sha, result.subject)

    async def _landed(self, j: int, plan: str, sha: str | None, subject: str | None) -> NodeResult:
        text = await asyncio.to_thread(read_index_text, self._repo_root, plan)
        unfixable = not has_any_entry(text) and not has_park_answer_consumed(text)
        line = COMMITTED_PLAN_LINE.format(j=j, sha=sha or _NOT_REPORTED, subject=subject or "")
        self._narrate(line.rstrip())
        self._on_plan_committed()
        return Completed(UNFIXABLE_OUTCOME if unfixable else COMMITTED_OUTCOME)

    async def _flip(self, call: Call, gate_round: GateRound) -> NodeResult:
        lane = read_gate_lane(
            self._repo_root,
            self._state_dir,
            self._branch,
            gate_label(self._gate_key, gate_round.number),
            now=time.time(),
        )
        if lane.kind != "pass":
            return Failed(
                "agent",
                NO_PASS_ERROR.format(function=FLIP_RUN_GATES, node=call.node, j=gate_round.number),
            )
        await asyncio.to_thread(
            flip_ledger_entry, self._repo_root, self._state_dir, self._branch, self._entry
        )
        result = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            _LEDGER_FLIP_ARTIFACT,
            entry=self._entry,
            push=False,
        )
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome == COMMITTED_OUTCOME:
            line = TICKED_LINE.format(
                entry=self._entry,
                sha=result.commit_sha or _NOT_REPORTED,
                subject=result.subject or "",
            )
            self._narrate(line.rstrip())
        return outcome
