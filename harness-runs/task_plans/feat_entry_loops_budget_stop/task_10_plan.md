### Task 10 — Add the loop row's function host, its progress guard and `UnitBoundary`

**Goal:** Build, once, the host side of the per-entry loop that every unit-loop row walks:
- `LoopRow`, the row's parameters;
- `EntryLoopFunctions`, the GraphScene `FunctionHost` for the loop's four function nodes (`pick_entry`, `advance_layer`, `commit_entry`, `push_branch`), with `pick`'s progress guard;
- `UnitBoundary`, the loop's `BoundaryRule`, which makes `pick` the loop's only stopping point and budgets the whole unit there;
- `UnitNotes`, the clauses a unit's progress line carries.

The unit is always the committed index's first `[ ]` entry, re-read on every call: the walk holds no copy of it.

**Depends on:** Tasks 4, 8 and 9.
- **Task 4:** `host/time_budget.py` → `BoundaryRule` (`seconds(pending) -> float | None`), `DISPATCH_SECONDS` and `CALL_SECONDS`.
- **Task 8:** `records/readiness.py` → `read_readiness(path) -> tuple[ReadinessEntry, ...]`, with fields `word`, `id`, `open`, `title`, `layers` and `position`; and `records/config.py` → `HarnessConfig.layers`, a tuple of `LayerConfig(name, path, conventions)`.
- **Task 9:** `host/commit_points.py` → `commit_unit(wrapper, worktree, unit, *, plan, unit_id, findings=None) -> CommitResult` and `unit_landed_wrong_reason(result, *, word, unit_id)`.

**What this task hands on.**
- **Tasks 11 and 13** choose the unit through `first_open_unit`, never a copy of it.
- **Task 11** builds the dispatch prompts from `LoopRow` and `loop_path`, and appends clauses to the `UnitNotes` this module defines.
- **Task 12's** canonical graph binds exactly the function names and outcomes below, and uses `PICK_NODE` as its `pick` node's id.
- **Tasks 13–15** take a `LoopRow`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py`
- `devscene-flow-host/tests/test_entry_loop.py` (new)

**Work:**

- [ ] `host/entry_loop.py` — docstring with *"The rule:"* and *"Deliberately not covered"*.
  - `Final`s: `PICK_NODE = "pick"`, `LAYER_COUNTER = "layer"`, `ITERATION_COUNTER = "iteration"`; the function names `PICK_ENTRY = "pick_entry"`, `ADVANCE_LAYER = "advance_layer"`, `COMMIT_ENTRY = "commit_entry"` (and `PUSH_BRANCH` imported from `planning_functions`); and the outcomes `NEXT_OUTCOME = "next"`, `DONE_OUTCOME = "done"`, `MORE_LAYERS_OUTCOME = "more_layers"`, `LAST_LAYER_OUTCOME = "last_layer"` (the commit and push outcomes imported from `planning_functions`).
  - `@dataclass(frozen=True) class LoopRow`, whose fields come from `plugin/instructions/unit_loop_core.md` → `## Substitution table`'s columns:
    - `row: str`, e.g. `"A"`;
    - `index: str` and `detail_file: str`, path templates over `{state_dir}`, `{branch}` and `{k}`;
    - `word: Literal["Task", "Finding", "Test"]`;
    - `heading_in_index: bool` — `False` reads the detail file's first `### ` line, `True` the index's `### <k>. ` line;
    - `commit_unit: Literal["task", "review_item"]`;
    - `findings_folder: str | None`, a template over `{state_dir}`, `{branch}`, `{k}` and `{n}`; `None` when per-unit review is off;
    - `review_first_line: str`;
    - `unit_label: str`, e.g. `"Task {k}"` or `"Item {n}"`;
    - `implementer_extras: str`, default `""`.

    `loop_path(template, *, state_dir, branch, k="", n="") -> str` renders a template. `k` is the entry's `id`; `n` is its `position`, the walk position the substitution table's `item_<N>` counts.
  - `first_open_unit(entries: tuple[ReadinessEntry, ...]) -> ReadinessEntry | None` returns the first entry with `open`, `None` when every entry is `[x]`. It is the one place the loop's unit is chosen; `pick_entry`, `UnitBoundary` and Task 13's `decide_loop_entry` all call it. The name is deliberately not `first_open_entry`, which `host/phases.py` already uses for the ledger. It lives here, in `host`, because which entry the walk runs next is a decision, and a `records` reader decides nothing (`.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`).
- [ ] `EntryLoopFunctions(row, *, repo_root, state_dir, branch, commit_wrapper, push_script, observations, narrate, notes: UnitNotes)` — `provides(name)` and `async run(call)`; `FUNCTIONS` maps each name to its step-mode outcome. Each function reads the index's first open entry; an unreadable index is `Failed("agent", <the RecordError's message>)`.
  - **`pick_entry`.** It answers `done` when no entry is open. The guard comes next: when `commit_entry` has completed since `pick_entry` last answered `next`, and the first open entry is still that same entry, it returns `Failed("agent", "<unit label> is still [ ] after its commit: the entry never ticked")`. An entry with no layer tag, or one naming a layer absent from `HarnessConfig.layers`, is `Failed("agent", …)` naming it. Otherwise it remembers the entry and answers `next`. The memory is the instance's, one drive long.
  - **`advance_layer`.** It answers `more_layers` when `call.counters[LAYER_COUNTER] + 1 < len(entry.layers)`, else `last_layer`.
- [ ] **`commit_entry`** runs `commit_unit(commit_wrapper, repo_root, row.commit_unit, plan=<rendered index>, unit_id=entry.id, findings=<rendered findings folder or None>)`, and marks the guard's "committed since `pick`" after any completed result.
  - **Narration.** It narrates the progress line of `unit_loop_core.md` → step 6: `<unit label> committed: <sha> <subject>`. It appends, each verbatim after `; `, a `plan_flipped: already-[x]: …` report, the `staged:` and `index_sync:` lines, then every clause `notes.drain()` returns.
  - **`push_branch`** runs as `PlanningFunctions`'s does.
  - **Shared mapping.** Do not copy the result mapping. Move `PlanningFunctions`'s mapping of a commit's result or error — infra for `CommitRefLockError`, agent for any other `CommitPointError` or `RecordError`, `landed_wrong`, else `committed` — into a module-level function in `planning_functions.py`. Move its push mapping into another. Both classes call them; `PlanningFunctions`' behaviour is unchanged.
  - **`UnitNotes`.** `add(clause: str)` and `drain() -> tuple[str, ...]`, in insertion order; `drain` empties it.
- [ ] **`UnitBoundary(row, *, repo_root, state_dir, branch)`** implements `BoundaryRule`. `seconds(pending)` is `None` unless `pending` is exactly one `Call` at `PICK_NODE`, so PAUSE and the time check wait for the unit's commit. At `pick` it is:
  - `len(entry.layers) * DISPATCH_SECONDS * (2 if row.findings_folder is not None else 1) + CALL_SECONDS` for the first open entry;
  - `CALL_SECONDS` when none is open, or when the index cannot be read, since `pick_entry` then reports it.
- [ ] `tests/test_entry_loop.py`, opening on its rule. It plants an index, a `devscene.config.json` with `layers` and a fake commit wrapper under `tmp_path` (the `_plant_wrapper` pattern of `tests/test_commit_points.py`; the fake ticks the entry line it is given). It calls each function with hand-built `graphscene.Call` values. Cases:
  - `first_open_unit` returning the first open entry, and `None` when every entry is `[x]`;
  - `next` and then `done` across a tick;
  - the guard firing on a fake wrapper that exits `3` without ticking;
  - no guard after a tick;
  - `advance_layer` over a two-layer `Finding` at counter 0 and counter 1;
  - an unknown layer;
  - the progress line with a drained note;
  - `UnitBoundary` answering `None` for an `implement` dispatch and for a `commit` call, `2 * 960 + 60` at `pick` for a two-layer entry with review off, and `60` with nothing open.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop.py` passes.
- `grep -n "CommitRefLockError" devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` prints nothing: the mapping lives once, in `planning_functions.py`.

**Deviations from plan:**
- The shared commit mapping is two module-level functions in `planning_functions.py`, `commit_failure(error)` (infra for `CommitRefLockError`, agent otherwise) and `commit_outcome(landed_wrong_reason)` (`landed_wrong` or `committed`), because `PlanningFunctions` catches errors around the whole call (the ledger flip's `RecordError` included) while the landed-wrong reason differs per caller (`landed_wrong_reason` vs `unit_landed_wrong_reason`). The push mapping is `push_outcome(pushed, observations)`. `PushPointError` is still re-raised by each caller before `commit_failure`.
- `host/commit_points.py` (outside the targets, same layer): `_ALREADY_FLIPPED_PREFIX` renamed to the public `ALREADY_FLIPPED_PREFIX` so `entry_loop.py` imports the literal instead of restating it, per `.claude/context/devscene-flow-host.md` → `## Shared code and constants`.
- `FUNCTIONS` step-mode outcomes: `pick_entry` → `next`, `advance_layer` → `last_layer`, `commit_entry` → `committed`, `push_branch` → `pushed`; the plan named no `advance_layer` step-mode outcome.
- `commit_entry` narrates and drains `UnitNotes` only on a `committed` outcome; a `landed_wrong` result keeps the notes for the retried commit. An unprinted `commit_sha:` renders as `not reported`.
- `advance_layer` and `commit_entry` with no open entry answer `Failed("agent", "<function> at '<node>': <index> has no [ ] entry")`; an entry with no layer tag fails as `"<unit label> in <index> carries no layer tag"`.
- `tests/test_planning_functions.py` was not run: this unit edited `planning_functions.py` but not that test file (`unit_loop_core.md` → `## The test-run rule` point 1). `PlanningFunctions`' unchanged behaviour rests on reading the refactor and on the whole-tree `bash scripts/typecheck.sh` PASS; deferred to the Run gates phase, whose suite runs that file.
