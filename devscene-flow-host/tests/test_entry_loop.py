"""The rule this file exists to enforce: the loop's unit is the readiness index's first `[ ]`
entry, re-read on every call — `first_open_unit` gives it, or `None` when every entry is `[x]`;
`pick_entry` answers `next` for it and `done` once none is open, fails a unit still `[ ]` after
its commit and a layer `devscene.config.json` does not configure, does not fail an entry that
ticked, and calls `on_picked` with the unit's park name on `next` alone; `advance_layer` answers
`more_layers` until the `layer` counter reaches the entry's last layer;
`check_review_limit` asks its callable about the open entry and the `layer` counter, answers
`within` on `None` and `spent` with the detail otherwise, and fails with no callable, with no open
entry and on the callable's `RecordError`; `commit_entry` runs the wrapper's `--unit` call
and narrates `<unit label> committed: <sha>
<subject>` with every drained note appended after `; `, passes `--require-work` when
`UnitNotes.require_work` is true, and answers a wrapper's exit 5 with
`no_work` without tripping `pick`'s guard; on a row with `severity_prefix` it passes `--prefix` for
a Should Fix alone, the finding file's commit type, or `chore` with the line then ending `commit
type not stated: chore`, and fails before the wrapper runs when that file is absent;
`flip_row_entry` fails a row owning no ledger entry and an index keeping a `[ ]` entry without
running the wrapper, and otherwise ticks the row's ledger entry and always makes one
unpushed `ledger-flip` commit, mapped as every commit is; on a row with a review generator an absent
index is the readiness error whatever the generating entry's mark, an index with no entry has no
open unit, `commit_review` commits the index with the generating tick, with or without a
finding in it, and refuses a row with no generator and an absent index, and `PARITY_ROW`'s
`commit_review` passes no `--extra`; on a generator with a meta-review `commit_review` also passes
the meta-review's folder as `--extra`,
`commit_questions` commits the index with that `--extra` and no `--flip`, exit 3 included, and
refuses a row with no question park and an absent index, and `flip_meta_entry` refuses a row
with no meta-review and a generating entry still `[ ]`, and otherwise ticks the meta entry;
`UnitNotes.require_work` is true on a fresh instance,
false after `begin_unit`, true again after each `report_implemented` and false after the
`report_reviewed` that follows it; notes restored from their `state()` through JSON keep the
clauses, in order, and whether the commit needs work, and any other state is a `ValueError` naming
the wrong part; a restored `picked` keeps `pick`'s guard across two instances, and `commit_entry`,
`commit_review` and `commit_questions` each pass on what `leave_out` answers, no flag on `None`,
asked once per commit, never by `pick_entry` and never by a review commit refused for an absent
index;
`UnitBoundary` answers only
at `pick`, with the unit's layer count times the dispatch estimate plus one call allowance, and
the call allowance alone when nothing is open, and at `generate` with one dispatch and one call,
or at `generate` and `answer` with two dispatches and one call on a generator with a meta-review.

Every wrapper is a fake planted under `tmp_path`, as `tests/test_commit_points.py` plants one,
that logs its argv and, on exit 0, ticks the entry its `--id` names in the `--plan` file and
prints a return block; a `--flip` call prints a return block with `ledger_flipped:` for the
entry it names, and a `review_plan_file` call with no `--flip` the same block less that line; on
exit 5 it prints the wrapper's `--require-work` error line; an
`--artifact` call prints only `commit_sha:`, `subject:` and `files_committed:` on exit 0. Every
index and configuration is planted under `tmp_path`. Every expected value is a literal written
from the task plan's rules, never taken from the code under test.

Deliberately not covered:
- `push_branch`, and the commit result mapping's exits: `tests/test_planning_functions.py`, whose
  mapping this module shares, and `tests/test_commit_points.py`.
- A walk over the canonical loop graph: that graph's own suite.
"""

import asyncio
import json
import sys
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed, Dispatch, Failed, NodeResult

from devscene_flow_host.host.entry_loop import (
    EntryLoopFunctions,
    LoopRow,
    MetaReview,
    ReviewGenerator,
    UnitBoundary,
    UnitNotes,
    first_open_unit,
    review_findings_dir,
)
from devscene_flow_host.host.loop_rows import PARITY_ROW
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.readiness import ReadinessEntry

_BRANCH = "feat_x"
_STATE_DIR = "state"
_INDEX_REL = "state/story_plans/feat_x_story_plan.md"
_SHA = "0123456789abcdef0123456789abcdef01234567"
_CONFIG = (
    '{"defaultBranch": "main", "layers": ['
    '{"name": "cli", "path": "cli", "conventions": "c.md"}, '
    '{"name": "plugin", "path": "plugin", "conventions": "p.md"}, '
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
_FINDING_ROW = LoopRow(
    row="C",
    index="{state_dir}/story_plans/{branch}_story_plan.md",
    detail_file="{state_dir}/reviews/finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder="{state_dir}/fixes/item_{n}/",
    review_first_line="Review the in-progress review item.",
    unit_label="Item {n}",
)
_TICK = """import pathlib, re, sys
args = sys.argv[1:]
value = {args[i]: args[i + 1] for i in range(0, len(args) - 1) if args[i].startswith("--")}
here = pathlib.Path(sys.argv[0]).parent
status = int((here / "status.txt").read_text())
if "--artifact" in value:
    if status == 0:
        print("commit_sha: " + (here / "sha.txt").read_text())
        print("subject: " + (here / "subject.txt").read_text())
        print("files_committed: " + (here / "files.txt").read_text())
    sys.exit(status)
if "--flip" in value:
    if status == 0:
        print("commit_sha: " + (here / "sha.txt").read_text())
        print("subject: " + (here / "subject.txt").read_text())
        print("files_committed: " + (here / "files.txt").read_text())
        print("ledger_flipped: - [x] " + value["--flip"] + ". Generated")
    sys.exit(status)
if value.get("--unit") == "review_plan_file":
    if status == 0:
        print("commit_sha: " + (here / "sha.txt").read_text())
        print("subject: " + (here / "subject.txt").read_text())
        print("files_committed: " + (here / "files.txt").read_text())
    sys.exit(status)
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
if status == 5:
    print("error: --require-work: no work file in the stage set — " + value["--plan"]
          + " was the whole diff")
sys.exit(status)
"""


def _plant(
    tmp_path: Path,
    index: str,
    *,
    status: int = 0,
    subject: str = "feat: Task 1 — t",
    files: int = 1,
) -> tuple[Path, Path]:
    root = tmp_path / "repo"
    (root / "state" / "story_plans").mkdir(parents=True, exist_ok=True)
    (root / _INDEX_REL).write_text(index, encoding="utf-8")
    (root / "devscene.config.json").write_text(_CONFIG, encoding="utf-8")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    (bin_dir / "tick.py").write_text(_TICK, encoding="utf-8")
    (bin_dir / "status.txt").write_text(str(status), encoding="utf-8")
    (bin_dir / "sha.txt").write_text(_SHA, encoding="utf-8")
    (bin_dir / "subject.txt").write_text(subject, encoding="utf-8")
    (bin_dir / "files.txt").write_text(str(files), encoding="utf-8")
    wrapper = bin_dir / "commit-on-branch.sh"
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'%s\\n\' "bash $0 $*" >>"$here/calls.log"\n'
        f'exec "{sys.executable}" "$here/tick.py" "$@"\n',
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return root, wrapper


def _index(*entries: str) -> str:
    return "# Story\n\n## Phase 2 Readiness — Ordered Fix List\n\n" + "\n".join(entries) + "\n"


def _functions(
    row: LoopRow,
    root: Path,
    wrapper: Path,
    *,
    narrated: list[str],
    notes: UnitNotes,
    committed: list[str] | None = None,
    picked: list[str] | None = None,
    review_limit: Callable[[ReadinessEntry, int], str | None] | None = None,
    leave_out: Callable[[], str | None] = lambda: None,
    restored_pick: tuple[str, str] | None = None,
) -> EntryLoopFunctions:
    return EntryLoopFunctions(
        row,
        repo_root=root,
        state_dir=_STATE_DIR,
        branch=_BRANCH,
        commit_wrapper=wrapper,
        push_script=wrapper.parent / "push-branch.sh",
        observations=Observations(),
        narrate=narrated.append,
        notes=notes,
        on_committed=(committed if committed is not None else []).append,
        on_picked=(picked if picked is not None else []).append,
        review_limit=review_limit,
        leave_out=leave_out,
        picked=restored_pick,
    )


def _call(node: str, function: str, counters: Mapping[str, int] | None = None) -> Call:
    return Call(
        node, function, MappingProxyType({}), MappingProxyType(dict(counters or {})), (), ()
    )


def _run(functions: EntryLoopFunctions, call: Call) -> NodeResult:
    return asyncio.run(functions.run(call))


def _entry(id: str, *, open: bool, position: int) -> ReadinessEntry:
    return ReadinessEntry(
        word="Task", id=id, open=open, title=f"t{id}", layers=("cli",), position=position
    )


# --- first_open_unit ----------------------------------------------------------------------------


def test_first_open_unit_is_the_first_open_entry() -> None:
    entries = (
        _entry("1", open=False, position=1),
        _entry("2", open=True, position=2),
        _entry("3", open=True, position=3),
    )

    assert first_open_unit(entries) == _entry("2", open=True, position=2)


def test_first_open_unit_is_none_when_every_entry_is_ticked() -> None:
    entries = (_entry("1", open=False, position=1), _entry("2", open=False, position=2))

    assert first_open_unit(entries) is None


# --- pick_entry and its guard -------------------------------------------------------------------


def test_pick_answers_next_then_done_across_a_tick(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"))
    narrated: list[str] = []
    functions = _functions(_TASK_ROW, root, wrapper, narrated=narrated, notes=UnitNotes())

    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")
    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert _run(functions, _call("pick", "pick_entry")) == Completed("done")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit task --plan {_INDEX_REL} --id 1"
    ]


def test_the_guard_fails_a_unit_still_open_after_its_commit(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"), status=3)
    functions = _functions(_TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")
    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert _run(functions, _call("pick", "pick_entry")) == Failed(
        "agent", "Task 1 is still [ ] after its commit: the entry never ticked"
    )


def test_no_guard_fires_after_the_unit_ticked(tmp_path: Path) -> None:
    root, wrapper = _plant(
        tmp_path,
        _index("1. [ ] **Task 1** — t _(layer: cli)_", "2. [ ] **Task 2** — u _(layer: cli)_"),
    )
    functions = _functions(_TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")
    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")


def test_pick_fails_a_layer_the_configuration_lacks(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: web)_"))
    functions = _functions(_TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("pick", "pick_entry")) == Failed(
        "agent",
        "Task 1 in state/story_plans/feat_x_story_plan.md names layer 'web', which "
        "devscene.config.json's layers lack",
    )


_NAMED_ROW = replace(_FINDING_ROW, park_label="Finding {k} of round 7")


def test_on_picked_is_called_on_next_with_the_park_name_and_never_on_done(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Finding 4** — t _(layer: cli)_"))
    picked: list[str] = []
    functions = _functions(_NAMED_ROW, root, wrapper, narrated=[], notes=UnitNotes(), picked=picked)

    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")
    assert picked == ["Finding 4 of round 7"]
    assert _run(functions, _call("advance", "advance_layer", {"layer": 0})) == Completed(
        "last_layer"
    )
    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert _run(functions, _call("pick", "pick_entry")) == Completed("done")
    assert picked == ["Finding 4 of round 7"]


@pytest.mark.parametrize("tag", ["", " _(layer: web)_"])
def test_on_picked_is_not_called_for_an_entry_pick_fails(tmp_path: Path, tag: str) -> None:
    root, wrapper = _plant(tmp_path, _index(f"1. [ ] **Finding 4** — t{tag}"))
    picked: list[str] = []
    functions = _functions(_NAMED_ROW, root, wrapper, narrated=[], notes=UnitNotes(), picked=picked)

    assert isinstance(_run(functions, _call("pick", "pick_entry")), Failed)
    assert picked == []


def test_on_picked_is_not_called_again_for_a_unit_its_commit_never_ticked(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Finding 4** — t _(layer: cli)_"), status=3)
    picked: list[str] = []
    functions = _functions(_NAMED_ROW, root, wrapper, narrated=[], notes=UnitNotes(), picked=picked)

    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")
    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert isinstance(_run(functions, _call("pick", "pick_entry")), Failed)
    assert picked == ["Finding 4 of round 7"]


# --- advance_layer ------------------------------------------------------------------------------


def test_advance_layer_answers_more_layers_then_last_layer_over_two_layers(tmp_path: Path) -> None:
    root, wrapper = _plant(
        tmp_path,
        _index(
            "1. [x] **Finding 1** — a _(layer: cli)_",
            "2. [ ] **Finding 2** — b _(layer: cli, plugin)_",
        ),
    )
    functions = _functions(_FINDING_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("advance", "advance_layer", {"layer": 0})) == Completed(
        "more_layers"
    )
    assert _run(functions, _call("advance", "advance_layer", {"layer": 1})) == Completed(
        "last_layer"
    )


# --- check_review_limit -------------------------------------------------------------------------


def test_check_review_limit_is_within_while_the_limit_has_room(tmp_path: Path) -> None:
    root, wrapper = _plant(
        tmp_path,
        _index(
            "1. [x] **Finding 1** — a _(layer: cli)_",
            "2. [ ] **Finding 2** — b _(layer: cli, plugin)_",
        ),
    )
    asked: list[tuple[str, int]] = []

    def room(entry: ReadinessEntry, layer: int) -> str | None:
        asked.append((entry.id, layer))
        return None

    functions = _functions(
        _FINDING_ROW, root, wrapper, narrated=[], notes=UnitNotes(), review_limit=room
    )

    assert _run(functions, _call("limit", "check_review_limit", {"layer": 1})) == Completed(
        "within"
    )
    assert asked == [("2", 1)]


def test_check_review_limit_is_spent_with_the_callables_detail(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Finding 1** — a _(layer: cli)_"))
    functions = _functions(
        _FINDING_ROW,
        root,
        wrapper,
        narrated=[],
        notes=UnitNotes(),
        review_limit=lambda _entry, _layer: "5 failed reviews of layer cli",
    )

    assert _run(functions, _call("limit", "check_review_limit", {"layer": 0})) == Completed(
        "spent", "5 failed reviews of layer cli"
    )


def test_check_review_limit_fails_a_row_with_no_review_limit(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Finding 1** — a _(layer: cli)_"))
    functions = _functions(_FINDING_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("limit", "check_review_limit", {"layer": 0})) == Failed(
        "agent", "check_review_limit at 'limit': row C has no review limit"
    )


def test_check_review_limit_fails_with_no_open_entry(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [x] **Finding 1** — a _(layer: cli)_"))
    functions = _functions(
        _FINDING_ROW,
        root,
        wrapper,
        narrated=[],
        notes=UnitNotes(),
        review_limit=lambda _entry, _layer: None,
    )

    assert _run(functions, _call("limit", "check_review_limit", {"layer": 0})) == Failed(
        "agent",
        "check_review_limit at 'limit': state/story_plans/feat_x_story_plan.md has no [ ] entry",
    )


def test_check_review_limit_maps_the_callables_record_error(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Finding 1** — a _(layer: cli)_"))

    def unreadable(entry: ReadinessEntry, layer: int) -> str | None:
        raise RecordError("the review count cannot be read")

    functions = _functions(
        _FINDING_ROW, root, wrapper, narrated=[], notes=UnitNotes(), review_limit=unreadable
    )

    assert _run(functions, _call("limit", "check_review_limit", {"layer": 0})) == Failed(
        "agent", "the review count cannot be read"
    )


# --- commit_entry's progress line ---------------------------------------------------------------


def test_the_progress_line_carries_a_drained_note(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"))
    narrated: list[str] = []
    notes = UnitNotes()
    notes.add("dispositioned: refused")
    functions = _functions(_TASK_ROW, root, wrapper, narrated=narrated, notes=notes)

    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert narrated == [f"Task 1 committed: {_SHA} feat: Task 1 — t; dispositioned: refused"]
    assert notes.drain() == ()


def test_a_wrapper_exit_5_is_no_work_and_the_next_pick_redoes_the_unit(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"), status=5)
    narrated: list[str] = []
    notes = UnitNotes()
    functions = _functions(_TASK_ROW, root, wrapper, narrated=narrated, notes=notes)

    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")
    notes.report_implemented()
    notes.add("a flag")
    assert _run(functions, _call("commit", "commit_entry")) == Completed(
        "no_work",
        "commit-on-branch.sh --unit task exited 5: --require-work: no work file in the stage set"
        " — state/story_plans/feat_x_story_plan.md was the whole diff",
    )
    assert narrated == [
        "Task 1 not committed: no work file in the tree — redoing the unit from pick"
    ]
    assert notes.drain() == ()
    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit task --plan {_INDEX_REL} --id 1 --require-work"
    ]


def test_a_commit_with_no_pick_in_this_drive_requires_work(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"))
    functions = _functions(_TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit task --plan {_INDEX_REL} --id 1 --require-work"
    ]


# --- the memory between two calls ---------------------------------------------------------------


def _through_json(notes: UnitNotes) -> UnitNotes:
    return UnitNotes.restored(json.loads(json.dumps(notes.state())))


@pytest.mark.parametrize(
    ("implemented", "flag"),
    [(False, ""), (True, " --require-work")],
    ids=["prohibited", "implemented"],
)
def test_restored_notes_keep_whether_the_commit_needs_work(
    tmp_path: Path, implemented: bool, flag: str
) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"))
    earlier = UnitNotes()
    earlier.begin_unit()
    if implemented:
        earlier.report_implemented()
    functions = _functions(_TASK_ROW, root, wrapper, narrated=[], notes=_through_json(earlier))

    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit task --plan {_INDEX_REL} --id 1{flag}"
    ]


def test_restored_clauses_close_the_progress_line_in_their_order(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"))
    earlier = UnitNotes()
    earlier.add("b flag")
    earlier.add("dispositioned: refused")
    notes = _through_json(earlier)
    notes.add("a flag")
    narrated: list[str] = []
    functions = _functions(_TASK_ROW, root, wrapper, narrated=narrated, notes=notes)

    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert narrated == [
        f"Task 1 committed: {_SHA} feat: Task 1 — t; b flag; dispositioned: refused; a flag"
    ]


def test_the_notes_state_is_its_literal() -> None:
    notes = UnitNotes()
    notes.begin_unit()
    notes.add("a flag")

    assert notes.state() == {"clauses": ["a flag"], "without_work": True}


@pytest.mark.parametrize(
    ("state", "message"),
    [
        (None, "the unit notes' keys are not clauses and without_work"),
        ({"clauses": []}, "the unit notes' keys are not clauses and without_work"),
        (
            {"clauses": [], "without_work": True, "more": 1},
            "the unit notes' keys are not clauses and without_work",
        ),
        (
            {"clauses": "a", "without_work": True},
            "the unit notes' clauses is not a list of strings",
        ),
        (
            {"clauses": [True], "without_work": True},
            "the unit notes' clauses is not a list of strings",
        ),
        ({"clauses": [], "without_work": 1}, "the unit notes' without_work is not a boolean"),
    ],
)
def test_a_notes_state_of_another_shape_is_a_value_error(state: object, message: str) -> None:
    with pytest.raises(ValueError) as caught:
        UnitNotes.restored(state)
    assert str(caught.value) == message


def test_a_restored_pick_keeps_the_never_ticked_guard(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"), status=3)
    first = _functions(_TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes())
    assert first.picked is None
    assert _run(first, _call("pick", "pick_entry")) == Completed("next")
    assert first.picked == ("Task", "1")
    second = _functions(
        _TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes(), restored_pick=("Task", "1")
    )

    assert _run(second, _call("commit", "commit_entry")) == Completed("committed")
    assert _run(second, _call("pick", "pick_entry")) == Failed(
        "agent", "Task 1 is still [ ] after its commit: the entry never ticked"
    )


def test_a_restored_pick_with_no_commit_since_is_picked_again(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"))
    functions = _functions(
        _TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes(), restored_pick=("Task", "1")
    )

    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")


def test_commit_entry_asks_for_the_leave_out_list_once_and_passes_it_on(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"))
    asked: list[str] = []

    def leave_out() -> str:
        asked.append("asked")
        return "state/left"

    functions = _functions(
        _TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes(), leave_out=leave_out
    )

    assert _run(functions, _call("pick", "pick_entry")) == Completed("next")
    assert asked == []
    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert asked == ["asked"]
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit task --plan {_INDEX_REL} --id 1"
        " --leave-out state/left"
    ]


@pytest.mark.parametrize(
    ("answer", "flag"), [(None, ""), ("state/left", " --leave-out state/left")]
)
def test_a_review_rows_commit_entry_passes_on_the_leave_out_answer(
    tmp_path: Path, answer: str | None, flag: str
) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Finding 1** — t _(layer: cli)_"))
    asked: list[str] = []

    def leave_out() -> str | None:
        asked.append("asked")
        return answer

    functions = _functions(
        _FINDING_ROW, root, wrapper, narrated=[], notes=UnitNotes(), leave_out=leave_out
    )

    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert asked == ["asked"]
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_item --plan {_INDEX_REL} --id 1"
        f" --findings state/fixes/item_1/{flag} --require-work"
    ]


# --- commit_entry's severity prefix -------------------------------------------------------------

_SEVERITY_ROW = replace(_FINDING_ROW, severity_prefix=True)
_SEVERITY_SECTIONS = (
    "## Must Fix\n\n### 1. a\n\n## Should Fix\n\n### 2. b\n\n## Nice to Have\n\n### 3. c\n\n"
)


def _plant_finding(tmp_path: Path, finding_id: str, detail: str | None) -> tuple[Path, Path]:
    root, wrapper = _plant(
        tmp_path,
        _SEVERITY_SECTIONS + _index(f"1. [ ] **Finding {finding_id}** — t _(layer: cli)_"),
        subject="s",
    )
    if detail is not None:
        path = root / "state" / "reviews" / f"finding_{finding_id}.md"
        path.parent.mkdir()
        path.write_text(detail, encoding="utf-8")
    return root, wrapper


@pytest.mark.parametrize(
    ("finding_id", "detail", "prefix", "clause"),
    [
        ("1", "**Commit type:** refactor\n", "", ""),
        ("2", "**Commit type:** refactor\n", " --prefix refactor", ""),
        ("2", "**Commit type:** chore\n", " --prefix chore", ""),
        ("2", "### 2. b\n", " --prefix chore", "; commit type not stated: chore"),
        ("3", "**Commit type:** chore\n", "", ""),
    ],
)
def test_a_severity_row_passes_a_prefix_for_a_should_fix_alone(
    tmp_path: Path, finding_id: str, detail: str, prefix: str, clause: str
) -> None:
    root, wrapper = _plant_finding(tmp_path, finding_id, detail)
    narrated: list[str] = []
    notes = UnitNotes()
    notes.add("a flag")
    functions = _functions(_SEVERITY_ROW, root, wrapper, narrated=narrated, notes=notes)

    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_item --plan {_INDEX_REL} --id {finding_id}"
        f" --findings state/fixes/item_1/{prefix} --require-work"
    ]
    assert narrated == [f"Item 1 committed: {_SHA} s; a flag{clause}"]


def test_a_row_without_severity_prefix_passes_no_prefix_for_a_should_fix(tmp_path: Path) -> None:
    root, wrapper = _plant_finding(tmp_path, "2", "**Commit type:** refactor\n")
    narrated: list[str] = []
    functions = _functions(_FINDING_ROW, root, wrapper, narrated=narrated, notes=UnitNotes())

    assert _run(functions, _call("commit", "commit_entry")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_item --plan {_INDEX_REL} --id 2"
        " --findings state/fixes/item_1/ --require-work"
    ]
    assert narrated == [f"Item 1 committed: {_SHA} s"]


def test_a_should_fix_with_no_finding_file_fails_before_the_wrapper_runs(tmp_path: Path) -> None:
    root, wrapper = _plant_finding(tmp_path, "2", None)
    functions = _functions(_SEVERITY_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("commit", "commit_entry")) == Failed(
        "agent", f"the finding file '{root}/state/reviews/finding_2.md' does not exist"
    )
    assert not (wrapper.parent / "calls.log").exists()


# --- flip_row_entry -----------------------------------------------------------------------------

_LEDGER_REL = "state/flow_progress/feat_x_progress.md"
_OWNING_ROW = replace(_TASK_ROW, ledger_entry="A")
_ALL_TICKED = _index("1. [x] **Task 1** — t _(layer: cli)_")


def _plant_ledger(root: Path, mark: str) -> Path:
    ledger = root / _LEDGER_REL
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(f"# Progress\n\n- [{mark}] A. Implementation\n", encoding="utf-8")
    return ledger


def test_flip_fails_a_row_that_owns_no_ledger_entry(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    _plant_ledger(root, " ")
    functions = _functions(_TASK_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("flip", "flip_row_entry")) == Failed(
        "agent", "flip_row_entry at 'flip': row A owns no ledger entry"
    )
    assert not (wrapper.parent / "calls.log").exists()


def test_flip_fails_while_the_index_keeps_an_open_entry(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli)_"))
    ledger = _plant_ledger(root, " ")
    functions = _functions(_OWNING_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("flip", "flip_row_entry")) == Failed(
        "agent",
        "flip_row_entry at 'flip': state/story_plans/feat_x_story_plan.md keeps a [ ] entry",
    )
    assert not (wrapper.parent / "calls.log").exists()
    assert ledger.read_text(encoding="utf-8") == "# Progress\n\n- [ ] A. Implementation\n"


def test_flip_ticks_the_open_entry_and_commits_it_unpushed(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, subject="chore: ledger A")
    ledger = _plant_ledger(root, " ")
    narrated: list[str] = []
    functions = _functions(_OWNING_ROW, root, wrapper, narrated=narrated, notes=UnitNotes())

    assert _run(functions, _call("flip", "flip_row_entry")) == Completed("committed")
    assert ledger.read_text(encoding="utf-8") == "# Progress\n\n- [x] A. Implementation\n"
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --artifact ledger-flip --entry A"
    ]
    assert narrated == [f"A: ledger entry A ticked: {_SHA} chore: ledger A"]


def test_flip_of_a_ticked_entry_still_calls_the_wrapper(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, status=3)
    ledger = _plant_ledger(root, "x")
    narrated: list[str] = []
    functions = _functions(_OWNING_ROW, root, wrapper, narrated=narrated, notes=UnitNotes())

    assert _run(functions, _call("flip", "flip_row_entry")) == Completed("committed")
    assert ledger.read_text(encoding="utf-8") == "# Progress\n\n- [x] A. Implementation\n"
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --artifact ledger-flip --entry A"
    ]
    assert narrated == ["A: ledger entry A ticked: not reported"]


def test_a_flip_commit_that_landed_wrong_is_landed_wrong(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, files=0)
    _plant_ledger(root, " ")
    narrated: list[str] = []
    functions = _functions(_OWNING_ROW, root, wrapper, narrated=narrated, notes=UnitNotes())

    assert _run(functions, _call("flip", "flip_row_entry")) == Completed(
        "landed_wrong", f"commit_sha: {_SHA} — files_committed: 0"
    )
    assert narrated == []


# --- a row with a review generator --------------------------------------------------------------

_REVIEW_REL = "state/reviews/feat_x_architecture_review.md"
_REVIEW_ROW = LoopRow(
    row="A2",
    index="{state_dir}/reviews/{branch}_architecture_review.md",
    detail_file="{state_dir}/reviews/{branch}_architecture_review/finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Finding {k}",
    ledger_entry="A2f",
    generator=ReviewGenerator(
        agent="architecture-reviewer",
        step="arch-review",
        label="the architecture review",
        review_entry="A2g",
        tokens=(("review_file", "{state_dir}/reviews/{branch}_architecture_review.md"),),
    ),
)


def _plant_review_ledger(root: Path, generated: str) -> Path:
    ledger = root / _LEDGER_REL
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(
        f"# Progress\n\n- [{generated}] A2g. Architecture review\n- [ ] A2f. Architecture fixes\n",
        encoding="utf-8",
    )
    return ledger


def _plant_review_index(root: Path, entry: str = "1. [ ] **Finding 1** — f _(layer: cli)_") -> None:
    review = root / _REVIEW_REL
    review.parent.mkdir(parents=True, exist_ok=True)
    review.write_text(_index(entry), encoding="utf-8")


def test_a_clean_pass_with_the_generating_entry_ticked_is_done_and_flips_the_fix_entry(
    tmp_path: Path,
) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, subject="chore: ledger A2f")
    ledger = _plant_review_ledger(root, "x")
    _plant_review_index(root, "No findings.")
    narrated: list[str] = []
    functions = _functions(_REVIEW_ROW, root, wrapper, narrated=narrated, notes=UnitNotes())

    assert _run(functions, _call("pick", "pick_entry")) == Completed("done")
    assert _run(functions, _call("flip", "flip_row_entry")) == Completed("committed")
    assert ledger.read_text(encoding="utf-8") == (
        "# Progress\n\n- [x] A2g. Architecture review\n- [x] A2f. Architecture fixes\n"
    )
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --artifact ledger-flip --entry A2f"
    ]
    assert narrated == [f"A2: ledger entry A2f ticked: {_SHA} chore: ledger A2f"]


def test_an_absent_index_before_the_generating_entry_ticks_is_the_readiness_error(
    tmp_path: Path,
) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    _plant_review_ledger(root, " ")
    functions = _functions(_REVIEW_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("pick", "pick_entry")) == Failed(
        "agent", f"the readiness index '{root / _REVIEW_REL}' does not exist"
    )


def test_an_absent_index_after_the_generating_entry_ticks_is_the_readiness_error(
    tmp_path: Path,
) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    _plant_review_ledger(root, "x")
    functions = _functions(_REVIEW_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("pick", "pick_entry")) == Failed(
        "agent", f"the readiness index '{root / _REVIEW_REL}' does not exist"
    )


def test_commit_review_commits_an_index_with_no_entry_with_the_generating_tick(
    tmp_path: Path,
) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, subject="chore: architecture review")
    _plant_review_ledger(root, " ")
    _plant_review_index(root, "No findings.")
    committed: list[str] = []
    functions = _functions(
        _REVIEW_ROW, root, wrapper, narrated=[], notes=UnitNotes(), committed=committed
    )

    assert _run(functions, _call("commit_review", "commit_review")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_plan_file --plan {_REVIEW_REL} --flip A2g"
    ]
    assert committed == ["the architecture review"]


def test_commit_review_commits_the_index_with_the_generating_tick(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, subject="chore: architecture review")
    _plant_review_ledger(root, " ")
    _plant_review_index(root)
    narrated: list[str] = []
    committed: list[str] = []
    functions = _functions(
        _REVIEW_ROW, root, wrapper, narrated=narrated, notes=UnitNotes(), committed=committed
    )

    assert _run(functions, _call("commit_review", "commit_review")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_plan_file --plan {_REVIEW_REL} --flip A2g"
    ]
    assert narrated == [
        f"A2: the architecture review committed with A2g ticked: {_SHA} chore: architecture review"
    ]
    assert committed == ["the architecture review"]


def test_commit_review_fails_when_the_review_wrote_no_index(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    _plant_review_ledger(root, " ")
    functions = _functions(_REVIEW_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("commit_review", "commit_review")) == Failed(
        "agent",
        "commit_review at 'commit_review': the review wrote no "
        "state/reviews/feat_x_architecture_review.md",
    )
    assert not (wrapper.parent / "calls.log").exists()


def test_commit_review_fails_a_row_with_no_generator(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    functions = _functions(_OWNING_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("commit_review", "commit_review")) == Failed(
        "agent", "commit_review at 'commit_review': row A has no review generator"
    )
    assert not (wrapper.parent / "calls.log").exists()


_PARITY_REL = "state/business_parity_branch_reviews/feat_x_parity_review.md"


def test_the_parity_row_commit_review_carries_no_extra(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    review = root / _PARITY_REL
    review.parent.mkdir(parents=True, exist_ok=True)
    review.write_text(_index("1. [ ] **Finding 1** — f _(layer: cli)_"), encoding="utf-8")
    functions = _functions(PARITY_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("commit_review", "commit_review")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_plan_file --plan {_PARITY_REL} --flip A1.5g"
    ]


# --- a review generator with a meta-review and a question park ---------------------------------

_CODE_REVIEW_REL = "state/reviews/feat_x_code_review.md"
_META_FOLDER_REL = "state/reviews/feat_x_code_review_meta/"
_META_ROW = LoopRow(
    row="B",
    index="{state_dir}/reviews/{branch}_code_review.md",
    detail_file="{state_dir}/reviews/{branch}_code_review/finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Finding {k}",
    ledger_entry="C",
    generator=ReviewGenerator(
        agent="branch-reviewer",
        step="code-review",
        label="the code review",
        review_entry="Bg",
        tokens=(("review_file", "{state_dir}/reviews/{branch}_code_review.md"),),
        phase="B",
        meta=MetaReview(
            agent="review-plan-reviewer",
            step="meta-review",
            entry="Bm",
            folder="{state_dir}/reviews/{branch}_code_review_meta/",
            tokens=(("meta_folder", "{state_dir}/reviews/{branch}_code_review_meta/"),),
        ),
        questions_origin="code-review",
        review_noun="code-review",
    ),
)
_META_LEDGER_OPEN = (
    "# Progress\n\n- [ ] Bg. Code review\n- [ ] Bm. Meta-review\n- [ ] C. Code review fixes\n"
)


def _plant_meta_ledger(root: Path, generated: str) -> Path:
    ledger = root / _LEDGER_REL
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(
        f"# Progress\n\n- [{generated}] Bg. Code review\n- [ ] Bm. Meta-review\n"
        "- [ ] C. Code review fixes\n",
        encoding="utf-8",
    )
    return ledger


def _plant_code_review_index(root: Path) -> None:
    review = root / _CODE_REVIEW_REL
    review.parent.mkdir(parents=True, exist_ok=True)
    review.write_text(_index("1. [ ] **Finding 1** — f _(layer: cli)_"), encoding="utf-8")


def test_review_findings_dir_is_the_index_less_its_suffix() -> None:
    assert review_findings_dir(_CODE_REVIEW_REL) == "state/reviews/feat_x_code_review/"


def test_commit_review_on_a_meta_row_carries_the_meta_folder_and_the_generating_tick(
    tmp_path: Path,
) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, subject="chore: code review")
    _plant_meta_ledger(root, " ")
    _plant_code_review_index(root)
    narrated: list[str] = []
    functions = _functions(_META_ROW, root, wrapper, narrated=narrated, notes=UnitNotes())

    assert _run(functions, _call("commit_review", "commit_review")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_plan_file --plan {_CODE_REVIEW_REL}"
        f" --extra {_META_FOLDER_REL} --flip Bg"
    ]
    assert narrated == [f"B: the code review committed with Bg ticked: {_SHA} chore: code review"]


def test_commit_questions_commits_the_index_with_no_tick(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, subject="chore: code review")
    ledger = _plant_meta_ledger(root, " ")
    _plant_code_review_index(root)
    narrated: list[str] = []
    committed: list[str] = []
    functions = _functions(
        _META_ROW, root, wrapper, narrated=narrated, notes=UnitNotes(), committed=committed
    )

    assert _run(functions, _call("park_commit", "commit_questions")) == Completed("committed")
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_plan_file --plan {_CODE_REVIEW_REL}"
        f" --extra {_META_FOLDER_REL}"
    ]
    assert narrated == [
        f"B: the code review committed before its questions park: {_SHA} chore: code review"
    ]
    assert committed == ["the code review"]
    assert ledger.read_text(encoding="utf-8") == _META_LEDGER_OPEN


def test_commit_questions_exit_3_is_committed(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, status=3)
    _plant_meta_ledger(root, " ")
    _plant_code_review_index(root)
    narrated: list[str] = []
    functions = _functions(_META_ROW, root, wrapper, narrated=narrated, notes=UnitNotes())

    assert _run(functions, _call("park_commit", "commit_questions")) == Completed("committed")
    assert narrated == ["B: the code review committed before its questions park: not reported"]


def test_commit_questions_refuses_a_row_with_no_question_park(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    _plant_review_ledger(root, " ")
    _plant_review_index(root)
    functions = _functions(_REVIEW_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("park_commit", "commit_questions")) == Failed(
        "agent", "commit_questions at 'park_commit': row A2 has no question park"
    )
    assert not (wrapper.parent / "calls.log").exists()


def test_commit_questions_refuses_an_absent_index(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    _plant_meta_ledger(root, " ")
    functions = _functions(_META_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("park_commit", "commit_questions")) == Failed(
        "agent",
        "commit_questions at 'park_commit': no state/reviews/feat_x_code_review.md to commit",
    )
    assert not (wrapper.parent / "calls.log").exists()


@pytest.mark.parametrize(
    ("answer", "flag"), [(None, ""), ("state/left", " --leave-out state/left")]
)
@pytest.mark.parametrize(
    ("function", "flip"), [("commit_review", " --flip Bg"), ("commit_questions", "")]
)
def test_a_reviews_own_commit_asks_for_the_leave_out_list_once_and_passes_it_on(
    tmp_path: Path, function: str, flip: str, answer: str | None, flag: str
) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    _plant_meta_ledger(root, " ")
    asked: list[str] = []

    def leave_out() -> str | None:
        asked.append("asked")
        return answer

    functions = _functions(
        _META_ROW, root, wrapper, narrated=[], notes=UnitNotes(), leave_out=leave_out
    )

    assert isinstance(_run(functions, _call("node", function)), Failed)
    assert asked == []
    _plant_code_review_index(root)
    assert _run(functions, _call("node", function)) == Completed("committed")
    assert asked == ["asked"]
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --unit review_plan_file --plan {_CODE_REVIEW_REL}{flag}"
        f" --extra {_META_FOLDER_REL}{flip}"
    ]


def test_flip_meta_entry_refuses_a_row_with_no_meta_review(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    _plant_review_ledger(root, "x")
    functions = _functions(_REVIEW_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("meta_flip", "flip_meta_entry")) == Failed(
        "agent", "flip_meta_entry at 'meta_flip': row A2 has no meta-review"
    )
    assert not (wrapper.parent / "calls.log").exists()


def test_flip_meta_entry_refuses_while_the_generating_entry_is_open(tmp_path: Path) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED)
    ledger = _plant_meta_ledger(root, " ")
    functions = _functions(_META_ROW, root, wrapper, narrated=[], notes=UnitNotes())

    assert _run(functions, _call("meta_flip", "flip_meta_entry")) == Failed(
        "agent", "flip_meta_entry at 'meta_flip': Bg is still [ ]"
    )
    assert not (wrapper.parent / "calls.log").exists()
    assert ledger.read_text(encoding="utf-8") == _META_LEDGER_OPEN


def test_flip_meta_entry_ticks_the_meta_entry_once_the_generating_entry_is_ticked(
    tmp_path: Path,
) -> None:
    root, wrapper = _plant(tmp_path, _ALL_TICKED, subject="chore: ledger Bm")
    ledger = _plant_meta_ledger(root, "x")
    narrated: list[str] = []
    committed: list[str] = []
    functions = _functions(
        _META_ROW, root, wrapper, narrated=narrated, notes=UnitNotes(), committed=committed
    )

    assert _run(functions, _call("meta_flip", "flip_meta_entry")) == Completed("committed")
    assert ledger.read_text(encoding="utf-8") == (
        "# Progress\n\n- [x] Bg. Code review\n- [x] Bm. Meta-review\n- [ ] C. Code review fixes\n"
    )
    assert (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines() == [
        f"bash {wrapper} --repo {root} --artifact ledger-flip --entry Bm"
    ]
    assert narrated == [f"B: ledger entry Bm ticked: {_SHA} chore: ledger Bm"]
    assert committed == []


# --- UnitNotes ----------------------------------------------------------------------------------


def test_a_fresh_unit_notes_requires_work() -> None:
    assert UnitNotes().require_work is True


def test_begin_unit_drops_the_requirement_and_an_implemented_layer_restores_it() -> None:
    notes = UnitNotes()
    notes.add("stale")

    notes.begin_unit()
    assert notes.require_work is False
    assert notes.drain() == ()
    notes.report_implemented()
    assert notes.require_work is True
    notes.begin_unit()
    assert notes.require_work is False


def test_a_passed_review_settles_the_work_until_another_layer_is_implemented() -> None:
    notes = UnitNotes()
    notes.begin_unit()
    notes.report_implemented()

    notes.report_reviewed()
    assert notes.require_work is False
    notes.report_implemented()
    assert notes.require_work is True


# --- UnitBoundary -------------------------------------------------------------------------------


def _boundary(root: Path, row: LoopRow = _TASK_ROW) -> UnitBoundary:
    return UnitBoundary(row, repo_root=root, state_dir=_STATE_DIR, branch=_BRANCH)


def test_the_boundary_answers_none_away_from_pick(tmp_path: Path) -> None:
    root, _ = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli, plugin)_"))
    implement = Dispatch(
        "implement", "layer-implementer", None, MappingProxyType({}), None, None, (), ()
    )

    assert _boundary(root).seconds([implement]) is None
    assert _boundary(root).seconds([_call("commit", "commit_entry")]) is None


def test_the_boundary_budgets_a_two_layer_unit_at_pick(tmp_path: Path) -> None:
    root, _ = _plant(tmp_path, _index("1. [ ] **Task 1** — t _(layer: cli, plugin)_"))

    assert _boundary(root).seconds([_call("pick", "pick_entry")]) == 2 * 960 + 60


def test_the_boundary_is_one_call_with_nothing_open(tmp_path: Path) -> None:
    root, _ = _plant(tmp_path, _index("1. [x] **Task 1** — t _(layer: cli)_"))

    assert _boundary(root).seconds([_call("pick", "pick_entry")]) == 60


def test_the_boundary_budgets_the_reviewer_at_generate(tmp_path: Path) -> None:
    root, _ = _plant(tmp_path, _ALL_TICKED)
    generate = Dispatch(
        "generate", "architecture-reviewer", None, MappingProxyType({}), None, None, (), ()
    )

    assert _boundary(root, _REVIEW_ROW).seconds([generate]) == 960 + 60


def test_the_boundary_budgets_the_writer_and_the_meta_review_at_generate_and_answer(
    tmp_path: Path,
) -> None:
    root, _ = _plant(tmp_path, _ALL_TICKED)
    generate = Dispatch(
        "generate", "branch-reviewer", None, MappingProxyType({}), None, None, (), ()
    )
    answer = Dispatch("answer", "branch-reviewer", None, MappingProxyType({}), None, None, (), ())

    assert _boundary(root, _META_ROW).seconds([generate]) == 2 * 960 + 60
    assert _boundary(root, _META_ROW).seconds([answer]) == 2 * 960 + 60
