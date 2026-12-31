"""The rule this file exists to enforce: the canonical per-entry loop graph of
`tests/entry_loop_graph.py` loads in all eight variants and routes every function node's `error`
to `<ask>` resuming at itself; the shipped
`cli/templates/scripts/flows/task_implementation.graph.json` is its `closes_row` variant with its
own `flow` and `description`; the shipped `task_parity_review.graph.json` and
`task_architecture_review.graph.json` are its `closes_row` variant with `generator` set to their
reviewer's agent, heartbeat and promptSource, written here as literals, and `generator` without
`closes_row` is refused; no generator graph has a `pass_flip` node, and `PASS` reaches
`commit_review`; the shipped `task_branch_review.graph.json` is its `closes_row` variant
with `generator` and `meta_review` set to its writer's and meta-reviewer's three values, written
here as literals, loads through `graphscene.load_graph`, and `meta_review` without `generator` is
refused, and still equals that variant with `verdicts` and `meta_cap_summary` at their defaults;
the shipped `task_skeptic_review.graph.json` is that variant with `verdicts=True`, its writer's and
meta-reviewer's three values and its `meta_cap_summary`, written here as literals, and `verdicts`
or `meta_cap_summary` without `meta_review` is refused; the shipped
`user_review_fixes.graph.json` is the `limited` variant with `review` and `closes_row`, and
`user_review_interactive_test_fixes.graph.json` the same without `closes_row`; the
`limited` variant without `closes_row` declares `check_review_limit` after `push_branch`, and
`limited` without `review` is refused; and, walked under GraphScene's run mode
with the real `EntryLoopFunctions`, `EntryLoopExecutor`, `FileRunSignals` and `UnitBoundary`, it
walks every open entry and ends, runs a unit's layers bottom-up with one commit per unit, caps
review at 5, leaks no counter across units, takes the dispositioned and already-passing routes,
stops for PAUSE and the time check only at `pick` after a whole unit, and parks an entry that
never ticks; a commit park answered over a fresh host set, in a tree that lost the unit's work,
is refused by `--require-work` with the entry still `[ ]`, redoes the unit from `pick` and lands
its work and tick in one commit; a redo whose implementer returns `prohibited` commits with its
`dispositioned:` clause; a second refusal in a row stops with reason `no_work`; a unit whose
implementer returns `park_point_landed` skips review, commits without `--require-work` and ticks
on every variant, its narration ending `; park point landed: <cause>`, while an `implemented` unit
with no work file is still refused and redone from `pick`; the
`closes_row` variant ticks the row's ledger entry `A` once no entry is open, then pushes and ends;
the `generator` variant, on a `PASS` over an index with no entry, commits the review with its
tick and closes the row with no `implement`; and the `limited` variant, over a planted
`review_limit`, stops with reason `cap` before any agent when the first layer's limit is spent and
before the implementer runs again when a failed review spends it, and with room left walks review,
fix and commit over two layers.

Each run case plants a run copy under `tmp_path`: a `devscene.config.json` with two layers, a
readiness index carrying the `### <id>. ` headings a finding row reads, detail files, a fake
commit wrapper that ticks the entry its `--id` names and removes the work file it committed (or,
given status 3, exits 3 without ticking; given `--require-work` with no work file, prints the
wrapper's `--require-work` error line and exits 5 without ticking; given `--artifact`, prints
only `commit_sha:`, `subject:` and `files_committed: 1`; given `--flip`, ticks that ledger entry
and prints the same lines with `ledger_flipped:`), a flow-progress ledger with `A` open and a fake
push script answering `pushed`. The inner executor returns scripted outcomes per agent, writes the
work file `work.txt` at the planted root on each `implemented` unless told not to, and is wrapped in
`EntryLoopExecutor`. Every case sets `PD_BACKOFF_SECS=0`. Every expected call
order and exit is a literal written from the graph in the task plan, never taken from the output of
the code under test.

Deliberately not covered:
- `EntryLoopExecutor`'s heartbeat wording and prompts: `tests/test_loop_prompts.py`.
- The drive's entry, resume and the row runner's exits: their own suites.
"""

import asyncio
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

import pytest
from graphscene import (
    BindingEdge,
    Call,
    Completed,
    Dispatch,
    DispatchNode,
    End,
    FileStateStore,
    FunctionNode,
    Halt,
    Interrupt,
    Launch,
    NodeResult,
    RouteEdge,
    RunExit,
    Stop,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.call_failures import FAILURE_OUTCOME
from devscene_flow_host.host.entry_loop import (
    EntryLoopFunctions,
    LoopRow,
    ReviewGenerator,
    UnitBoundary,
    UnitNotes,
)
from devscene_flow_host.host.loop_prompts import EntryLoopExecutor, FindingsMemory
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_control import FileRunSignals, planning_limits
from devscene_flow_host.host.time_budget import TimeBudget
from devscene_flow_host.records.readiness import ReadinessEntry
from entry_loop_graph import entry_loop_document, entry_loop_graph

_BRANCH = "feat_x"
_STATE_DIR = "state"
_INDEX_REL = "state/story_plans/feat_x_story_plan.md"
_SHA = "0123456789abcdef0123456789abcdef01234567"
_SUBJECT = "feat: Task 1 — t"
_CONFIG = (
    '{"defaultBranch": "main", "layers": ['
    '{"name": "cli", "path": "cli", "conventions": "c.md"}, '
    '{"name": "general", "path": ".", "conventions": "g.md"}]}\n'
)
_TASK_ROW = LoopRow(
    row="A",
    index="{state_dir}/story_plans/{branch}_story_plan.md",
    detail_file="{state_dir}/task_plans/{branch}/task_{k}_plan.md",
    word="Task",
    heading_in_index=False,
    commit_unit="task",
    findings_folder=None,
    review_first_line="Review the in-progress task.",
    unit_label="Task {k}",
)
_REVIEWED_TASK_ROW = LoopRow(
    row="A",
    index="{state_dir}/story_plans/{branch}_story_plan.md",
    detail_file="{state_dir}/task_plans/{branch}/task_{k}_plan.md",
    word="Task",
    heading_in_index=False,
    commit_unit="task",
    findings_folder="{state_dir}/task_reviews/{branch}/task_{k}/",
    review_first_line="Review the in-progress task.",
    unit_label="Task {k}",
)
_FINDING_ROW = LoopRow(
    row="C",
    index="{state_dir}/story_plans/{branch}_story_plan.md",
    detail_file="{state_dir}/reviews/finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Finding {k}",
)
_OWNING_TASK_ROW = replace(_TASK_ROW, ledger_entry="A")
_REVIEW_ROW = replace(
    _FINDING_ROW,
    row="A2",
    ledger_entry="A2f",
    generator=ReviewGenerator(
        agent="architecture-reviewer",
        step="arch-review",
        label="the architecture review",
        review_entry="A2g",
        tokens=(),
    ),
)
_LEDGER_REL = "state/flow_progress/feat_x_progress.md"
_FLOWS = Path(__file__).resolve().parents[2] / "cli/templates/scripts/flows"
_SHIPPED = _FLOWS / "task_implementation.graph.json"
_GENERATORS = {
    "task_parity_review": (
        "business-parity-reviewer",
        "[A1.5 · parity-review · iter {iteration}] → business-parity-reviewer",
        "instructions/plan_orchestration_instructions_core.md → ## Phase A1.5 — Business-parity"
        " review of the implemented branch → ### A1.5.1 Generate the parity review",
    ),
    "task_architecture_review": (
        "architecture-reviewer",
        "[A2 · arch-review · iter {iteration}] → architecture-reviewer",
        "instructions/plan_orchestration_instructions_core.md → ## Phase A2 — Architecture review"
        " of the implemented branch → ### A2.1 Generate the architecture review",
    ),
}
_META_REVIEWED = {
    "task_branch_review": (
        (
            "branch-reviewer",
            "[B · review-plan · iter {iteration}] → branch-reviewer",
            "instructions/plan_orchestration_instructions_core.md → ## Phase B — End-of-branch"
            " general review → ### B.1 Generate the review plan",
        ),
        (
            "review-plan-reviewer",
            "[B · meta-review · iter {iteration}] → review-plan-reviewer",
            "instructions/plan_orchestration_instructions_core.md → ## Phase B — End-of-branch"
            " general review → ### B.2 Meta-review the review plan",
        ),
    ),
}
_SKEPTIC_GENERATOR = (
    "skeptic-reviewer",
    "[C2 · skeptic-review · iter {iteration}] → skeptic-reviewer",
    "instructions/plan_orchestration_instructions_core.md → ## Phase C2 — Adversarial skeptic"
    " review of the implemented branch → ### C2.1 Generate the skeptic review",
)
_SKEPTIC_META_REVIEW = (
    "review-plan-reviewer",
    "[C2 · meta-review · iter {iteration}] → review-plan-reviewer",
    "instructions/plan_orchestration_instructions_core.md → ## Phase C2 — Adversarial skeptic"
    " review of the implemented branch → ### C2.2 Meta-review the skeptic review",
)
_SKEPTIC_META_CAP_SUMMARY = "the skeptic review did not pass its meta-review in {cap} iterations"
_WORK = "work.txt"
_TWO_TASKS = (
    "1. [ ] **Task 1** — t _(layer: cli)_",
    "2. [ ] **Task 2** — u _(layer: cli)_",
)
_TICK = """import pathlib, re, sys
args = sys.argv[1:]
value = {args[i]: args[i + 1] for i in range(0, len(args) - 1) if args[i].startswith("--")}
here = pathlib.Path(sys.argv[0]).parent
status = int((here / "status.txt").read_text())
if "--artifact" in value:
    print("commit_sha: " + (here / "sha.txt").read_text())
    print("subject: " + (here / "subject.txt").read_text())
    print("files_committed: 1")
    sys.exit(0)
if "--flip" in value:
    ledger = pathlib.Path(value["--repo"]) / "state/flow_progress/feat_x_progress.md"
    lines = ledger.read_text().split("\\n")
    at = next(i for i, l in enumerate(lines) if l.startswith("- [ ] " + value["--flip"] + "."))
    lines[at] = lines[at].replace("- [ ] ", "- [x] ", 1)
    ledger.write_text("\\n".join(lines))
    print("commit_sha: " + (here / "sha.txt").read_text())
    print("subject: " + (here / "subject.txt").read_text())
    print("files_committed: 1")
    print("ledger_flipped: " + lines[at])
    sys.exit(0)
work = pathlib.Path(value["--repo"]) / "work.txt"
if "--require-work" in args and not work.exists():
    print("error: --require-work: no work file in the stage set — " + value["--plan"]
          + " was the whole diff")
    sys.exit(5)
if status == 0:
    plan = pathlib.Path(value["--repo"]) / value["--plan"]
    lines = plan.read_text().split("\\n")
    id = re.escape(value["--id"])
    pattern = re.compile(r"([0-9]+\\. )\\[ \\]( \\*\\*[A-Za-z]+ " + id + r"\\*\\* — )")
    for index, line in enumerate(lines):
        if pattern.match(line):
            lines[index] = pattern.sub(r"\\1[x]\\2", line, count=1)
            flipped = lines[index]
            break
    plan.write_text("\\n".join(lines))
    print("commit_sha: " + (here / "sha.txt").read_text())
    print("subject: " + (here / "subject.txt").read_text())
    print("plan_flipped: " + flipped)
    work.unlink(missing_ok=True)
sys.exit(status)
"""


def _index(*entries: str) -> str:
    return (
        "# Story\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        + "\n".join(entries)
        + "\n\n## Must Fix\n\n### 1. a\n\n### 2. b\n"
    )


@dataclass(frozen=True)
class _Copy:
    root: Path
    wrapper: Path
    push: Path

    def index(self) -> str:
        return (self.root / _INDEX_REL).read_text(encoding="utf-8")

    def ledger(self) -> str:
        return (self.root / _LEDGER_REL).read_text(encoding="utf-8")

    def commits(self) -> list[str]:
        log = self.wrapper.parent / "calls.log"
        return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _plant(tmp_path: Path, *entries: str, status: int = 0) -> _Copy:
    root = tmp_path / "repo"
    (root / "state" / "story_plans").mkdir(parents=True)
    (root / _INDEX_REL).write_text(_index(*entries), encoding="utf-8")
    (root / "devscene.config.json").write_text(_CONFIG, encoding="utf-8")
    ledger = root / _LEDGER_REL
    ledger.parent.mkdir(parents=True)
    ledger.write_text("# Progress\n\n- [ ] A. Implementation\n", encoding="utf-8")
    tasks = root / "state" / "task_plans" / _BRANCH
    tasks.mkdir(parents=True)
    reviews = root / "state" / "reviews"
    reviews.mkdir(parents=True)
    for k in ("1", "2"):
        (tasks / f"task_{k}_plan.md").write_text(f"### Task {k} — t\n", encoding="utf-8")
        (reviews / f"finding_{k}.md").write_text(f"### Finding {k}\n", encoding="utf-8")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "tick.py").write_text(_TICK, encoding="utf-8")
    (bin_dir / "status.txt").write_text(str(status), encoding="utf-8")
    (bin_dir / "sha.txt").write_text(_SHA, encoding="utf-8")
    (bin_dir / "subject.txt").write_text(_SUBJECT, encoding="utf-8")
    wrapper = bin_dir / "commit-on-branch.sh"
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'%s\\n\' "bash $0 $*" >>"$here/calls.log"\n'
        f'exec "{sys.executable}" "$here/tick.py" "$@"\n',
        encoding="utf-8",
    )
    push = bin_dir / "push-branch.sh"
    push.write_text(
        "#!/usr/bin/env bash\nprintf '%s\\n' 'push-branch.sh: pushed feat_x to origin'\n",
        encoding="utf-8",
    )
    return _Copy(root, wrapper, push)


class _NoPredicates:
    def answer(self, predicate: str, node: str) -> bool | None:
        return None


class _Counter:
    def __init__(self) -> None:
        self._total = 0

    def total(self) -> int:
        return self._total

    def increment(self) -> int:
        self._total += 1
        return self._total


class _Sink:
    def record(self, launch: Launch) -> None:
        pass


@dataclass
class _Scripted:
    """Answers each agent's dispatches from its script, in order, logging each node to `trail`;
    `during` runs inside each dispatch before it answers; an `implemented` answer writes `work`
    when it is set."""

    script: Mapping[str, Sequence[NodeResult]]
    trail: list[str]
    during: Callable[[Dispatch], None] = lambda dispatch: None
    work: Path | None = None
    dispatched: list[Dispatch] = field(default_factory=list)

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self.trail.append(dispatch.node)
        self.dispatched.append(dispatch)
        self.during(dispatch)
        answered = sum(1 for d in self.dispatched if d.agent == dispatch.agent)
        result = self.script[dispatch.agent][answered - 1]
        if self.work is not None and result == Completed("implemented"):
            self.work.write_text("work\n", encoding="utf-8")
        return result


class _Logged:
    def __init__(self, inner: EntryLoopFunctions, trail: list[str]) -> None:
        self._inner = inner
        self._trail = trail

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        self._trail.append(call.node)
        return await self._inner.run(call)


@dataclass
class _Walked:
    exit: RunExit
    trail: list[str]
    dispatched: list[Dispatch]
    signals: FileRunSignals
    walker: Walker
    narrated: list[str]


def _walk(
    tmp_path: Path,
    copy: _Copy,
    row: LoopRow,
    script: Mapping[str, Sequence[NodeResult]],
    *,
    review: bool,
    already_passing_closes: bool = False,
    closes_row: bool = False,
    generator: tuple[str, str, str] | None = None,
    budget: TimeBudget | None = None,
    during: Callable[[Dispatch], None] = lambda dispatch: None,
    documents: Mapping[str, Mapping[str, object]] | None = None,
    writes_work: bool = True,
    resume: str | None = None,
    limited: bool = False,
    review_limit: Callable[[ReadinessEntry, int], str | None] | None = None,
) -> _Walked:
    trail: list[str] = []
    narrated: list[str] = []
    notes = UnitNotes()
    graph = entry_loop_graph(
        review=review,
        already_passing_closes=already_passing_closes,
        closes_row=closes_row,
        generator=generator,
        limited=limited,
    )
    walker = Walker(graph, FileStateStore(tmp_path / "walk.json"), _NoPredicates())
    inner = _Scripted(script, trail, during, copy.root / _WORK if writes_work else None)
    executor = EntryLoopExecutor(
        inner,
        row=row,
        repo_root=copy.root,
        state_dir=_STATE_DIR,
        branch=_BRANCH,
        notes=notes,
        findings=FindingsMemory(),
        documents=lambda node: (documents or {}).get(node),
        narrate=narrated.append,
    )
    functions = EntryLoopFunctions(
        row,
        repo_root=copy.root,
        state_dir=_STATE_DIR,
        branch=_BRANCH,
        commit_wrapper=copy.wrapper,
        push_script=copy.push,
        observations=Observations(),
        narrate=narrated.append,
        notes=notes,
        review_limit=review_limit,
    )
    signals = FileRunSignals(
        copy.root,
        _STATE_DIR,
        budget=budget,
        boundary=UnitBoundary(row, repo_root=copy.root, state_dir=_STATE_DIR, branch=_BRANCH),
    )
    logged = _Logged(functions, trail)
    if resume is None:
        exit_ = asyncio.run(
            start_run(
                walker,
                executor,
                signals=signals,
                counter=_Counter(),
                sink=_Sink(),
                limits=planning_limits(),
                failure_outcome=FAILURE_OUTCOME,
                functions=logged,
            )
        )
    else:
        exit_ = asyncio.run(
            continue_run(
                walker,
                executor,
                signals=signals,
                counter=_Counter(),
                sink=_Sink(),
                limits=planning_limits(),
                failure_outcome=FAILURE_OUTCOME,
                outcome=resume,
                functions=logged,
            )
        )
    return _Walked(exit_, trail, inner.dispatched, signals, walker, narrated)


@pytest.fixture(autouse=True)
def _no_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _done(result: RunExit) -> None:
    assert isinstance(result, End), result
    assert result.node == "loop_end"


_ONE_UNIT = ["pick", "implement", "advance", "commit", "push"]


# --- loading ------------------------------------------------------------------------------------

_VARIANTS = [
    (review, closes, closes_row)
    for review in (False, True)
    for closes in (False, True)
    for closes_row in (False, True)
]


@pytest.mark.parametrize(("review", "closes", "closes_row"), _VARIANTS)
def test_every_variant_loads(review: bool, closes: bool, closes_row: bool) -> None:
    graph = entry_loop_graph(review=review, already_passing_closes=closes, closes_row=closes_row)

    assert graph.start == "pick"
    assert ("review" in graph.nodes) is review
    assert ("close" in graph.nodes) is closes_row
    assert ("close_push" in graph.nodes) is closes_row


@pytest.mark.parametrize(("review", "closes", "closes_row"), _VARIANTS)
def test_every_function_node_parks_its_error_at_itself(
    review: bool, closes: bool, closes_row: bool
) -> None:
    graph = entry_loop_graph(review=review, already_passing_closes=closes, closes_row=closes_row)
    functions = {i: n for i, n in graph.nodes.items() if isinstance(n, FunctionNode)}

    closing = ["close", "close_push"] if closes_row else []
    assert sorted(functions) == sorted(["advance", "commit", "pick", "push", *closing])
    for node_id, node in functions.items():
        edge = node.outcomes["error"]
        assert isinstance(edge, BindingEdge), node_id
        assert (edge.binding, edge.resume) == ("<ask>", node_id)


def test_the_shipped_task_implementation_graph_is_the_closing_variant() -> None:
    shipped = json.loads(_SHIPPED.read_text(encoding="utf-8"))
    expected = entry_loop_document(review=False, already_passing_closes=False, closes_row=True)
    expected["flow"] = shipped["flow"]
    expected["description"] = shipped["description"]

    assert shipped["flow"] == "task_implementation"
    assert shipped == expected


@pytest.mark.parametrize("flow", sorted(_GENERATORS))
def test_a_shipped_review_graph_is_the_generating_variant(flow: str) -> None:
    shipped = json.loads((_FLOWS / f"{flow}.graph.json").read_text(encoding="utf-8"))
    generator = _GENERATORS[flow]
    expected = entry_loop_document(
        review=False, already_passing_closes=False, closes_row=True, generator=generator
    )
    expected["flow"] = shipped["flow"]
    expected["description"] = shipped["description"]

    assert shipped["flow"] == flow
    assert shipped == expected
    graph = entry_loop_graph(
        review=False, already_passing_closes=False, closes_row=True, generator=generator
    )
    assert graph.start == "generate"
    assert "pass_flip" not in graph.nodes
    assert shipped["nodes"]["generate"]["outcomes"]["PASS"] == {"to": "commit_review"}


def test_a_generator_without_closes_row_is_refused() -> None:
    with pytest.raises(ValueError, match="generator needs closes_row"):
        entry_loop_document(
            review=False, already_passing_closes=False, generator=_GENERATORS["task_parity_review"]
        )


@pytest.mark.parametrize("flow", sorted(_META_REVIEWED))
def test_a_shipped_meta_reviewed_graph_is_the_meta_review_variant(flow: str) -> None:
    shipped = json.loads((_FLOWS / f"{flow}.graph.json").read_text(encoding="utf-8"))
    generator, meta_review = _META_REVIEWED[flow]
    expected = entry_loop_document(
        review=False,
        already_passing_closes=False,
        closes_row=True,
        generator=generator,
        meta_review=meta_review,
    )
    expected["flow"] = shipped["flow"]
    expected["description"] = shipped["description"]

    assert shipped["flow"] == flow
    assert shipped == expected


def test_the_meta_review_variant_loads() -> None:
    generator, meta_review = _META_REVIEWED["task_branch_review"]

    graph = entry_loop_graph(
        review=False,
        already_passing_closes=False,
        closes_row=True,
        generator=generator,
        meta_review=meta_review,
    )

    assert graph.start == "generate"
    assert "pass_flip" not in graph.nodes
    assert "answer" in graph.nodes
    meta = graph.nodes["meta"]
    assert isinstance(meta, DispatchNode)
    passed = meta.outcomes["PASS"]
    assert isinstance(passed, RouteEdge) and passed.to == "commit_review"


def test_a_meta_review_without_a_generator_is_refused() -> None:
    _, meta_review = _META_REVIEWED["task_branch_review"]

    with pytest.raises(ValueError, match="meta_review needs generator"):
        entry_loop_document(
            review=False, already_passing_closes=False, closes_row=True, meta_review=meta_review
        )


def test_the_branch_review_graph_is_the_variant_at_the_new_defaults() -> None:
    shipped = json.loads((_FLOWS / "task_branch_review.graph.json").read_text(encoding="utf-8"))
    generator, meta_review = _META_REVIEWED["task_branch_review"]
    expected = entry_loop_document(
        review=False,
        already_passing_closes=False,
        closes_row=True,
        generator=generator,
        meta_review=meta_review,
        verdicts=False,
        meta_cap_summary=None,
    )
    expected["flow"] = shipped["flow"]
    expected["description"] = shipped["description"]

    assert shipped == expected


def test_the_shipped_skeptic_review_graph_is_the_clean_pass_variant() -> None:
    path = _FLOWS / "task_skeptic_review.graph.json"
    shipped = json.loads(path.read_text(encoding="utf-8"))
    expected = entry_loop_document(
        review=False,
        already_passing_closes=False,
        closes_row=True,
        generator=_SKEPTIC_GENERATOR,
        meta_review=_SKEPTIC_META_REVIEW,
        meta_cap_summary=_SKEPTIC_META_CAP_SUMMARY,
        verdicts=True,
    )
    expected["flow"] = shipped["flow"]
    expected["description"] = shipped["description"]

    assert shipped["flow"] == "task_skeptic_review"
    assert shipped == expected
    assert json.dumps(shipped, ensure_ascii=False) == json.dumps(expected, ensure_ascii=False)
    graph = entry_loop_graph(
        review=False,
        already_passing_closes=False,
        closes_row=True,
        generator=_SKEPTIC_GENERATOR,
        meta_review=_SKEPTIC_META_REVIEW,
        meta_cap_summary=_SKEPTIC_META_CAP_SUMMARY,
        verdicts=True,
    )
    assert graph.start == "generate"
    assert "pass_flip" not in graph.nodes
    for node in ("generate", "answer"):
        assert shipped["nodes"][node]["outcomes"]["PASS"] == {"to": "commit_review"}


def test_verdicts_without_a_meta_review_is_refused() -> None:
    with pytest.raises(ValueError, match="verdicts needs meta_review"):
        entry_loop_document(
            review=False,
            already_passing_closes=False,
            closes_row=True,
            generator=_SKEPTIC_GENERATOR,
            verdicts=True,
        )


def test_a_meta_cap_summary_without_a_meta_review_is_refused() -> None:
    with pytest.raises(ValueError, match="meta_cap_summary needs meta_review"):
        entry_loop_document(
            review=False,
            already_passing_closes=False,
            closes_row=True,
            generator=_SKEPTIC_GENERATOR,
            meta_cap_summary=_SKEPTIC_META_CAP_SUMMARY,
        )


@pytest.mark.parametrize(
    ("flow", "closes_row"),
    [("user_review_fixes", True), ("user_review_interactive_test_fixes", False)],
)
def test_a_shipped_reviewed_fixes_graph_is_the_limited_variant(flow: str, closes_row: bool) -> None:
    path = _FLOWS / f"{flow}.graph.json"
    shipped = json.loads(path.read_text(encoding="utf-8"))
    expected = entry_loop_document(
        review=True, already_passing_closes=False, closes_row=closes_row, limited=True
    )
    expected["flow"] = shipped["flow"]
    expected["description"] = shipped["description"]

    assert shipped["flow"] == flow
    assert shipped == expected
    assert json.dumps(shipped, ensure_ascii=False) == json.dumps(expected, ensure_ascii=False)


def test_the_limited_variant_loads_and_parks_its_error_at_the_limit() -> None:
    graph = entry_loop_graph(
        review=True, already_passing_closes=False, closes_row=True, limited=True
    )

    assert graph.start == "pick"
    limit = graph.nodes["limit"]
    assert isinstance(limit, FunctionNode)
    error = limit.outcomes["error"]
    assert isinstance(error, BindingEdge)
    assert (error.binding, error.resume) == ("<ask>", "limit")


def test_an_unclosed_limited_variant_checks_the_limit_after_the_push() -> None:
    document = entry_loop_document(review=True, already_passing_closes=True, limited=True)
    nodes = document["nodes"]
    assert isinstance(nodes, dict)
    vocabulary = document["vocabulary"]
    assert isinstance(vocabulary, dict)

    assert list(nodes) == [
        "pick",
        "limit",
        "implement",
        "review",
        "advance",
        "commit",
        "push",
        "loop_end",
    ]
    assert list(vocabulary["functions"]) == [
        "pick_entry",
        "advance_layer",
        "commit_entry",
        "push_branch",
        "check_review_limit",
    ]
    assert nodes["limit"]["outcomes"] == {
        "within": {"to": "implement"},
        "spent": {
            "binding": "<escalate>",
            "reason": "cap",
            "summary": "the layer's review limit is spent",
        },
        "error": {"binding": "<ask>", "resume": "limit"},
    }
    assert nodes["pick"]["outcomes"]["done"] == {"to": "loop_end"}


def test_limited_without_review_is_refused() -> None:
    with pytest.raises(ValueError, match="limited needs review"):
        entry_loop_document(review=False, already_passing_closes=False, limited=True)


# --- run mode -----------------------------------------------------------------------------------


def test_two_single_layer_tasks_each_commit_and_the_loop_ends(tmp_path: Path) -> None:
    copy = _plant(tmp_path, *_TWO_TASKS)
    implemented = [Completed("implemented"), Completed("implemented")]

    walked = _walk(tmp_path, copy, _TASK_ROW, {"layer-implementer": implemented}, review=False)

    _done(walked.exit)
    assert walked.trail == [*_ONE_UNIT, *_ONE_UNIT, "pick"]
    assert copy.index() == _index(
        "1. [x] **Task 1** — t _(layer: cli)_", "2. [x] **Task 2** — u _(layer: cli)_"
    )
    assert len(copy.commits()) == 2


def test_a_two_layer_finding_runs_each_layer_and_commits_once(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Finding 1** — a _(layer: cli, general)_")
    implemented = [Completed("implemented"), Completed("implemented")]

    walked = _walk(tmp_path, copy, _FINDING_ROW, {"layer-implementer": implemented}, review=False)

    _done(walked.exit)
    assert walked.trail == [
        "pick",
        "implement",
        "advance",
        "implement",
        "advance",
        "commit",
        "push",
        "pick",
    ]
    assert [d.counters["layer"] for d in walked.dispatched] == [0, 1]
    assert copy.commits() == [
        f"bash {copy.wrapper} --repo {copy.root} --unit review_item --plan {_INDEX_REL} --id 1"
        " --require-work"
    ]


def test_a_review_fail_then_pass_redispatches_implement_once(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")
    script: dict[str, list[NodeResult]] = {
        "layer-implementer": [Completed("implemented"), Completed("implemented")],
        "layer-reviewer": [Completed("FAIL", "state/r1.md"), Completed("PASS")],
    }

    walked = _walk(tmp_path, copy, _REVIEWED_TASK_ROW, script, review=True)

    _done(walked.exit)
    assert walked.trail == [
        "pick",
        "implement",
        "review",
        "implement",
        "review",
        "advance",
        "commit",
        "push",
        "pick",
    ]


def test_five_review_fails_stop_at_the_cap(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")
    script: dict[str, list[NodeResult]] = {
        "layer-implementer": [Completed("implemented")] * 5,
        "layer-reviewer": [Completed("FAIL", "state/r.md")] * 5,
    }

    walked = _walk(tmp_path, copy, _REVIEWED_TASK_ROW, script, review=True)

    assert isinstance(walked.exit, Stop), walked.exit
    assert (walked.exit.node, walked.exit.reason) == ("review", "cap")
    assert walked.trail == ["pick", *["implement", "review"] * 5]
    assert copy.commits() == []


def test_no_counter_leaks_into_the_next_unit(tmp_path: Path) -> None:
    copy = _plant(tmp_path, *_TWO_TASKS)
    script: dict[str, list[NodeResult]] = {
        "layer-implementer": [Completed("implemented")] * 3,
        "layer-reviewer": [Completed("FAIL", "state/r1.md"), Completed("PASS"), Completed("PASS")],
    }

    walked = _walk(tmp_path, copy, _REVIEWED_TASK_ROW, script, review=True)

    _done(walked.exit)
    implements = [d for d in walked.dispatched if d.node == "implement"]
    assert [dict(d.counters) for d in implements] == [
        {"layer": 0, "iteration": 0, "redo": 0},
        {"layer": 0, "iteration": 1, "redo": 0},
        {"layer": 0, "iteration": 0, "redo": 0},
    ]


def test_prohibited_skips_review_and_still_commits(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")

    walked = _walk(
        tmp_path,
        copy,
        _REVIEWED_TASK_ROW,
        {"layer-implementer": [Completed("prohibited")], "layer-reviewer": []},
        review=True,
        documents={"implement": {"cause": "refused"}},
    )

    _done(walked.exit)
    assert walked.trail == [*_ONE_UNIT, "pick"]
    assert walked.narrated == [
        "[A · Task 1 · cli · iter 0] → layer-implementer",
        f"Task 1 committed: {_SHA} {_SUBJECT}; dispositioned: refused",
    ]
    assert copy.commits() == [
        f"bash {copy.wrapper} --repo {copy.root} --unit task --plan {_INDEX_REL} --id 1"
        " --findings state/task_reviews/feat_x/task_1/"
    ]


def test_already_passing_escalates_on_the_default_variant(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Finding 1** — a _(layer: cli)_")

    walked = _walk(
        tmp_path,
        copy,
        _FINDING_ROW,
        {"layer-implementer": [Completed("already_passing")]},
        review=False,
    )

    assert isinstance(walked.exit, Stop), walked.exit
    assert (walked.exit.node, walked.exit.reason) == ("implement", "already_passing")
    assert copy.commits() == []


def test_already_passing_commits_on_the_closing_variant(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Finding 1** — a _(layer: cli)_")

    walked = _walk(
        tmp_path,
        copy,
        _FINDING_ROW,
        {"layer-implementer": [Completed("already_passing")]},
        review=False,
        already_passing_closes=True,
    )

    _done(walked.exit)
    assert walked.trail == [*_ONE_UNIT, "pick"]
    assert copy.index() == _index("1. [x] **Finding 1** — a _(layer: cli)_")


_PARK_CAUSE = "abc1234 chore: Lock the Python workspace"


def test_a_landed_park_point_skips_review_and_commits_without_require_work(
    tmp_path: Path,
) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")

    walked = _walk(
        tmp_path,
        copy,
        _REVIEWED_TASK_ROW,
        {"layer-implementer": [Completed("park_point_landed")], "layer-reviewer": []},
        review=True,
        documents={"implement": {"cause": _PARK_CAUSE}},
        writes_work=False,
    )

    _done(walked.exit)
    assert walked.trail == [*_ONE_UNIT, "pick"]
    assert [d.agent for d in walked.dispatched] == ["layer-implementer"]
    assert walked.narrated == [
        "[A · Task 1 · cli · iter 0] → layer-implementer",
        f"Task 1 committed: {_SHA} {_SUBJECT}; park point landed: {_PARK_CAUSE}",
    ]
    assert copy.commits() == [
        f"bash {copy.wrapper} --repo {copy.root} --unit task --plan {_INDEX_REL} --id 1"
        " --findings state/task_reviews/feat_x/task_1/"
    ]
    assert copy.index() == _index("1. [x] **Task 1** — t _(layer: cli)_")


def test_a_landed_park_point_commits_on_the_default_variant(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Finding 1** — a _(layer: cli)_")

    walked = _walk(
        tmp_path,
        copy,
        _FINDING_ROW,
        {"layer-implementer": [Completed("park_point_landed")]},
        review=False,
        documents={"implement": {"cause": _PARK_CAUSE}},
        writes_work=False,
    )

    _done(walked.exit)
    assert walked.trail == [*_ONE_UNIT, "pick"]
    assert copy.commits() == [
        f"bash {copy.wrapper} --repo {copy.root} --unit review_item --plan {_INDEX_REL} --id 1"
    ]
    assert copy.index() == _index("1. [x] **Finding 1** — a _(layer: cli)_")


def test_an_implemented_unit_with_no_work_file_is_still_refused(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")
    script: dict[str, list[NodeResult]] = {
        "layer-implementer": [Completed("implemented"), Completed("park_point_landed")],
        "layer-reviewer": [Completed("PASS")],
    }

    walked = _walk(
        tmp_path,
        copy,
        _REVIEWED_TASK_ROW,
        script,
        review=True,
        documents={"implement": {"cause": _PARK_CAUSE}},
        writes_work=False,
    )

    _done(walked.exit)
    assert walked.trail == [
        "pick",
        "implement",
        "review",
        "advance",
        "commit",
        *_ONE_UNIT,
        "pick",
    ]
    call = (
        f"bash {copy.wrapper} --repo {copy.root} --unit task --plan {_INDEX_REL} --id 1"
        " --findings state/task_reviews/feat_x/task_1/"
    )
    assert copy.commits() == [f"{call} --require-work", call]
    assert walked.narrated[2] == (
        "Task 1 not committed: no work file in the tree — redoing the unit from pick"
    )


def test_a_closing_walk_over_a_ticked_index_flips_the_ledger_and_ends(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [x] **Task 1** — t _(layer: cli)_")

    walked = _walk(
        tmp_path, copy, _OWNING_TASK_ROW, {"layer-implementer": []}, review=False, closes_row=True
    )

    _done(walked.exit)
    assert walked.trail == ["pick", "close", "close_push"]
    assert copy.commits() == [
        f"bash {copy.wrapper} --repo {copy.root} --artifact ledger-flip --entry A"
    ]
    assert copy.ledger() == "# Progress\n\n- [x] A. Implementation\n"
    assert walked.narrated == [f"A: ledger entry A ticked: {_SHA} {_SUBJECT}"]


def test_a_closing_walk_runs_both_tasks_then_the_flip(tmp_path: Path) -> None:
    copy = _plant(tmp_path, *_TWO_TASKS)
    implemented = [Completed("implemented"), Completed("implemented")]

    walked = _walk(
        tmp_path,
        copy,
        _OWNING_TASK_ROW,
        {"layer-implementer": implemented},
        review=False,
        closes_row=True,
    )

    _done(walked.exit)
    assert walked.trail == [*_ONE_UNIT, *_ONE_UNIT, "pick", "close", "close_push"]
    call = f"bash {copy.wrapper} --repo {copy.root} --unit task --plan {_INDEX_REL}"
    assert copy.commits() == [
        f"{call} --id 1 --require-work",
        f"{call} --id 2 --require-work",
        f"bash {copy.wrapper} --repo {copy.root} --artifact ledger-flip --entry A",
    ]
    assert copy.index() == _index(
        "1. [x] **Task 1** — t _(layer: cli)_", "2. [x] **Task 2** — u _(layer: cli)_"
    )
    assert copy.ledger() == "# Progress\n\n- [x] A. Implementation\n"


def test_a_generated_pass_commits_the_review_and_closes_the_row(tmp_path: Path) -> None:
    copy = _plant(tmp_path)
    (copy.root / _LEDGER_REL).write_text(
        "# Progress\n\n- [ ] A2g. Generate\n- [ ] A2f. Fix\n", encoding="utf-8"
    )

    walked = _walk(
        tmp_path,
        copy,
        _REVIEW_ROW,
        {"architecture-reviewer": [Completed("PASS", _INDEX_REL)]},
        review=False,
        closes_row=True,
        generator=_GENERATORS["task_architecture_review"],
    )

    _done(walked.exit)
    assert walked.trail == [
        "generate",
        "commit_review",
        "review_push",
        "pick",
        "close",
        "close_push",
    ]
    assert copy.commits() == [
        f"bash {copy.wrapper} --repo {copy.root} --unit review_plan_file --plan {_INDEX_REL}"
        " --flip A2g",
        f"bash {copy.wrapper} --repo {copy.root} --artifact ledger-flip --entry A2f",
    ]
    assert copy.ledger() == "# Progress\n\n- [x] A2g. Generate\n- [x] A2f. Fix\n"


# --- the review limit ---------------------------------------------------------------------------


def test_a_limit_spent_at_the_first_layer_stops_before_any_agent(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")

    walked = _walk(
        tmp_path,
        copy,
        _REVIEWED_TASK_ROW,
        {"layer-implementer": [], "layer-reviewer": []},
        review=True,
        closes_row=True,
        limited=True,
        review_limit=lambda _entry, _layer: "5 failed reviews of layer cli",
    )

    assert isinstance(walked.exit, Stop), walked.exit
    assert (walked.exit.node, walked.exit.reason) == ("limit", "cap")
    assert walked.trail == ["pick", "limit"]
    assert walked.dispatched == []
    assert copy.commits() == []


def test_a_limit_a_failed_review_spends_stops_before_the_implementer(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")
    answers: list[str | None] = [None, "1 failed review of layer cli"]
    script: dict[str, list[NodeResult]] = {
        "layer-implementer": [Completed("implemented")],
        "layer-reviewer": [Completed("FAIL", "state/r1.md")],
    }

    walked = _walk(
        tmp_path,
        copy,
        _REVIEWED_TASK_ROW,
        script,
        review=True,
        closes_row=True,
        limited=True,
        review_limit=lambda _entry, _layer: answers.pop(0),
    )

    assert isinstance(walked.exit, Stop), walked.exit
    assert (walked.exit.node, walked.exit.reason) == ("limit", "cap")
    assert walked.trail == ["pick", "limit", "implement", "review", "limit"]
    assert copy.commits() == []
    assert copy.index() == _index("1. [ ] **Task 1** — t _(layer: cli)_")


def test_a_limit_with_room_walks_review_fix_and_commit_over_two_layers(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli, general)_")
    asked: list[tuple[str, int]] = []
    script: dict[str, list[NodeResult]] = {
        "layer-implementer": [Completed("implemented")] * 3,
        "layer-reviewer": [Completed("FAIL", "state/r1.md"), Completed("PASS"), Completed("PASS")],
    }

    def room(entry: ReadinessEntry, layer: int) -> str | None:
        asked.append((entry.id, layer))
        return None

    walked = _walk(
        tmp_path,
        copy,
        replace(_REVIEWED_TASK_ROW, ledger_entry="A"),
        script,
        review=True,
        closes_row=True,
        limited=True,
        review_limit=room,
    )

    _done(walked.exit)
    layer_pass = ["limit", "implement", "review"]
    assert walked.trail == [
        "pick",
        *layer_pass,
        *layer_pass,
        "advance",
        *layer_pass,
        "advance",
        "commit",
        "push",
        "pick",
        "close",
        "close_push",
    ]
    assert asked == [("1", 0), ("1", 0), ("1", 1)]
    assert copy.commits() == [
        f"bash {copy.wrapper} --repo {copy.root} --unit task --plan {_INDEX_REL} --id 1"
        " --findings state/task_reviews/feat_x/task_1/ --require-work",
        f"bash {copy.wrapper} --repo {copy.root} --artifact ledger-flip --entry A",
    ]
    assert copy.index() == _index("1. [x] **Task 1** — t _(layer: cli, general)_")


# --- stops --------------------------------------------------------------------------------------


def test_a_pause_mid_unit_waits_for_the_commit_and_halts_at_pick(tmp_path: Path) -> None:
    copy = _plant(tmp_path, *_TWO_TASKS)
    pause = copy.root / _STATE_DIR / "PAUSE"

    def write_pause(dispatch: Dispatch) -> None:
        pause.write_text("", encoding="utf-8")

    walked = _walk(
        tmp_path,
        copy,
        _TASK_ROW,
        {"layer-implementer": [Completed("implemented")]},
        review=False,
        during=write_pause,
    )

    assert isinstance(walked.exit, Halt), walked.exit
    assert walked.exit.reason == "pause"
    assert walked.signals.halted_by == "pause"
    assert walked.trail == _ONE_UNIT
    pending = walked.walker.current()
    assert isinstance(pending, Call) and pending.node == "pick", pending
    assert copy.index() == _index(
        "1. [x] **Task 1** — t _(layer: cli)_", "2. [ ] **Task 2** — u _(layer: cli)_"
    )
    assert len(copy.commits()) == 1


def test_a_short_deadline_runs_the_first_unit_then_halts_at_pick(tmp_path: Path) -> None:
    copy = _plant(tmp_path, *_TWO_TASKS)
    budget = TimeBudget(1500, clock=lambda: 1000.0)

    walked = _walk(
        tmp_path,
        copy,
        _TASK_ROW,
        {"layer-implementer": [Completed("implemented")]},
        review=False,
        budget=budget,
    )

    assert isinstance(walked.exit, Halt), walked.exit
    assert walked.signals.halted_by == "budget"
    assert walked.trail == _ONE_UNIT
    pending = walked.walker.current()
    assert isinstance(pending, Call) and pending.node == "pick", pending
    assert copy.index() == _index(
        "1. [x] **Task 1** — t _(layer: cli)_", "2. [ ] **Task 2** — u _(layer: cli)_"
    )


def test_no_deadline_runs_every_unit(tmp_path: Path) -> None:
    copy = _plant(tmp_path, *_TWO_TASKS)

    walked = _walk(
        tmp_path,
        copy,
        _TASK_ROW,
        {"layer-implementer": [Completed("implemented")] * 2},
        review=False,
        budget=TimeBudget(None, clock=lambda: 1000.0),
    )

    _done(walked.exit)
    assert walked.signals.halted_by is None
    assert walked.trail == [*_ONE_UNIT, *_ONE_UNIT, "pick"]


def test_an_entry_that_never_ticks_parks_at_pick(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_", status=3)

    walked = _walk(
        tmp_path, copy, _TASK_ROW, {"layer-implementer": [Completed("implemented")]}, review=False
    )

    assert isinstance(walked.exit, Interrupt), walked.exit
    assert (walked.exit.node, walked.exit.binding, walked.exit.resume) == ("pick", "<ask>", "pick")
    assert walked.trail == [*_ONE_UNIT, "pick"]
    assert copy.index() == _index("1. [ ] **Task 1** — t _(layer: cli)_")


# --- a resumed commit park in a tree without the unit's work -------------------------------------


def test_an_answered_commit_park_without_the_work_redoes_the_unit(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_", status=1)
    implemented: dict[str, list[NodeResult]] = {"layer-implementer": [Completed("implemented")]}
    first = _walk(tmp_path, copy, _TASK_ROW, implemented, review=False)

    assert isinstance(first.exit, Interrupt), first.exit
    assert (first.exit.node, first.exit.binding, first.exit.resume) == ("commit", "<ask>", "commit")
    (copy.root / _WORK).unlink()
    (copy.wrapper.parent / "status.txt").write_text("0", encoding="utf-8")
    seen_at_redo: list[str] = []

    resumed = _walk(
        tmp_path,
        copy,
        _TASK_ROW,
        implemented,
        review=False,
        during=lambda dispatch: seen_at_redo.append(copy.index()),
        resume="answered",
    )

    _done(resumed.exit)
    assert resumed.trail == ["commit", "pick", "implement", "advance", "commit", "push", "pick"]
    call = f"bash {copy.wrapper} --repo {copy.root} --unit task --plan {_INDEX_REL} --id 1"
    assert copy.commits() == [f"{call} --require-work"] * 3
    assert seen_at_redo == [_index("1. [ ] **Task 1** — t _(layer: cli)_")]
    assert resumed.narrated == [
        "Task 1 not committed: no work file in the tree — redoing the unit from pick",
        "[A · Task 1 · cli · iter 0] → layer-implementer",
        f"Task 1 committed: {_SHA} {_SUBJECT}",
    ]
    assert copy.index() == _index("1. [x] **Task 1** — t _(layer: cli)_")


def test_a_second_no_work_refusal_in_a_row_stops(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")

    walked = _walk(
        tmp_path,
        copy,
        _TASK_ROW,
        {"layer-implementer": [Completed("implemented")] * 2},
        review=False,
        writes_work=False,
    )

    assert isinstance(walked.exit, Stop), walked.exit
    assert (walked.exit.node, walked.exit.reason) == ("commit", "no_work")
    assert walked.trail == ["pick", "implement", "advance", "commit"] * 2
    assert copy.index() == _index("1. [ ] **Task 1** — t _(layer: cli)_")


def test_a_redo_after_no_work_keeps_its_dispositioned_clause(tmp_path: Path) -> None:
    copy = _plant(tmp_path, "1. [ ] **Task 1** — t _(layer: cli)_")
    script: dict[str, list[NodeResult]] = {
        "layer-implementer": [Completed("implemented"), Completed("prohibited")]
    }

    walked = _walk(
        tmp_path,
        copy,
        _TASK_ROW,
        script,
        review=False,
        documents={"implement": {"cause": "tool-layer guard refused the write"}},
        writes_work=False,
    )

    _done(walked.exit)
    assert walked.trail == ["pick", "implement", "advance", "commit", *_ONE_UNIT, "pick"]
    call = f"bash {copy.wrapper} --repo {copy.root} --unit task --plan {_INDEX_REL} --id 1"
    assert copy.commits() == [f"{call} --require-work", call]
    assert walked.narrated == [
        "[A · Task 1 · cli · iter 0] → layer-implementer",
        "Task 1 not committed: no work file in the tree — redoing the unit from pick",
        "[A · Task 1 · cli · iter 0] → layer-implementer",
        f"Task 1 committed: {_SHA} {_SUBJECT}; dispositioned: tool-layer guard refused the write",
    ]
    assert copy.index() == _index("1. [x] **Task 1** — t _(layer: cli)_")
