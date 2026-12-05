### Task 12 — Add the canonical loop graph and walk it under GraphScene's run mode

**Goal:** Write the per-entry loop's node block down once, as the canonical shape each phase's item copies into its own graph file. Prove it under GraphScene's run mode, with the real `EntryLoopFunctions`, `FileRunSignals` and `UnitBoundary` and an in-test executor. The proof covers:
- the loop walks every open entry and ends;
- layers run bottom-up with one commit per unit;
- review routes and is capped at 5;
- the dispositioned and already-passing routes take their paths;
- PAUSE and the time check stop only at `pick`;
- the progress guard parks an entry that never ticks.

GraphScene has no include or subgraph construct, and the task prompt decided the loop needs none. So "built once" means this one generator plus the host classes of Tasks 10 and 11.

**Depends on:** Tasks 5, 10 and 11.
- **Task 5:** `host/run_control.py` → `FileRunSignals(repo_root, state_dir, *, budget, boundary)`, with `halted_by` and `time_stop`.
- **Task 10:** `host/entry_loop.py` → `PICK_NODE`; the function names `pick_entry`, `advance_layer`, `commit_entry` and `push_branch`; the outcomes `next`, `done`, `more_layers`, `last_layer`, `committed`, `landed_wrong`, `pushed`, `push_held` and `branch_gone`; the counters `layer` and `iteration`; and `EntryLoopFunctions`, `UnitBoundary`, `UnitNotes` and `LoopRow`.
- **Task 11:** `host/loop_prompts.py` → `EntryLoopExecutor` and `FindingsMemory`. Its heartbeat is not asserted here; Task 11's suite pins it.

**What this task hands on:** Tasks 13 and 14 load this graph through `entry_loop_graph(…)` in their own suites. Each phase's item copies `entry_loop_document(…)`'s output into `cli/templates/scripts/flows/<its flow>.graph.json`, the story index's `## Context` → **The loop's shape**.

### Targets

- `devscene-flow-host/tests/entry_loop_graph.py` (new) — a test-support module
- `devscene-flow-host/tests/test_entry_loop_graph.py` (new)

**Work:**

- [ ] `tests/entry_loop_graph.py` — docstring opening on its rule: this is the canonical per-entry loop block, and a phase's graph copies it.
  - `entry_loop_document(*, review: bool, already_passing_closes: bool) -> dict[str, object]` returns a format-6 graph document, flow `entry_loop`.
  - It declares counters `layer` (cap 20) and `iteration` (cap 5); the function vocabulary of Task 10's four names; and the bindings `<ask>` (interrupt, `resumeOutcome` `answered`), `<escalate>` (stop) and an end binding.
  - `entry_loop_graph(**kwargs) -> FlowGraph` loads it through `graphscene.load_graph`, the public surface.
- [ ] Its nodes, with `start` at `pick`. **Every edge is schema-valid** (`graphscene/src/graphscene/schemas/flow-graph.schema.json` → `ordinaryEdge`): it names at most one counter in `reset`, and every edge with `increment` carries an `onCap`, which the schema's `dependencies` require. So each counter is reset on its own edges: `layer` on `pick`'s `next`, and `iteration` on **every edge into `advance`**, as `cli/templates/scripts/flows/task_plan_writing.graph.json` resets `iteration` on its `PASS` edge. Since every unit reaches `implement` again only through `pick` or `advance`, both counters are 0 at the first `implement` of every unit, and `iteration` is 0 at each layer's first `implement`.
  - **`pick`** (`pick_entry`): `next` → `implement` with `reset` `layer`; `done` → the terminal.
  - **`implement`** (dispatch `layer-implementer`): `implemented` → `review` when `review`, else → `advance` with `reset` `iteration`; `prohibited` → `advance` with `reset` `iteration`; `already_passing` → `advance` with `reset` `iteration` when `already_passing_closes`, else `<escalate>` reason `already_passing`; `blocker` and `error` → `<escalate>`.
  - **`review`**, only when `review` (dispatch `layer-reviewer`): `PASS` → `advance` with `reset` `iteration`; `FAIL` → `implement` with `increment` `iteration` and `onCap` `<escalate>` reason `cap`; `blocker` and `error` → `<escalate>`.
  - **`advance`** (`advance_layer`): `more_layers` → `implement` with `increment` `layer` and `onCap` `<escalate>` reason `cap`, its summary stating that a unit named more layers than the cap; `last_layer` → `commit`. Its edge resets nothing: `iteration` was reset on the way in.
  - **`commit`** (`commit_entry`, `atomicWithPredecessor`): `committed` → `push`.
  - **`push`** (`push_branch`): `pushed` → `pick`.

  Route `landed_wrong`, `push_held` and `branch_gone` as `cli/templates/scripts/flows/task_plan_writing.graph.json` routes them on its commit and push nodes. Every function node routes `error` to `<ask>` resuming at itself (`.claude/context/devscene-flow-host.md` → `## Errors`, check 12 `function-failure-resumes`).
- [ ] `tests/test_entry_loop_graph.py`, opening on its rule. All four variants load, which passes the schema, the vocabulary and the static checks, including check 13 for `commit` and check 3 for the `FAIL` cycle. A test also walks each variant's function nodes and asserts each routes `error` to `<ask>` with `resume` equal to its own id.
- [ ] Run-mode cases. Each plants a run copy under `tmp_path`: a `devscene.config.json` with two `layers`, a story index or review index, detail files, the suite's fake commit wrapper that ticks the entry it is given, and a fake push script answering `pushed`. Each drives `graphscene.start_run` from `pick` with an in-test executor returning scripted outcomes, `EntryLoopFunctions` over a `LoopRow`, `FileRunSignals` with `UnitBoundary`, and `PD_BACKOFF_SECS=0` (`harness-runs/lessons.md` → the test-only backoff override). Expected call orders and walk exits are literals written from the graph above.
  - Two single-layer `Task` entries walk `implement → advance → commit → push` twice and end, with both entries `[x]`.
  - A two-layer `Finding` runs `implement` at layer 0 and then layer 1, with exactly one commit.
  - With review on, a `FAIL` then a `PASS` re-dispatches `implement` once. Five `FAIL`s end in a `Stop` with reason `cap` at `review`.
  - **No counter leaks across units.** With review on and two single-layer entries, the first unit's review answers `FAIL` then `PASS`. The executor records each `Dispatch.counters` it receives, and the second unit's first `implement` dispatch carries `iteration` 0 and `layer` 0.
  - `prohibited` skips `review` and still commits.
  - `already_passing` escalates on the default variant and commits on the closing one.
- [ ] Stop cases, in the same setup:
  - **PAUSE mid-unit.** The executor writes `<stateDir>/PAUSE` while the first entry's `implement` runs. The walk still commits that unit, then returns `Halt("pause", …)` with the walk pending at `pick`. The second entry stays `[ ]`, and `halted_by == "pause"`.
  - **Time.** A `TimeBudget` whose in-test clock leaves less than one unit's seconds still runs the first unit, the first-stopping-point exemption. It then halts at the second `pick` with `halted_by == "budget"`.
  - **No deadline.** The same index with no deadline runs both units.
  - **Never ticks.** A fake wrapper exiting `3` without ticking ends the walk in an `Interrupt` at `pick`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop_graph.py` passes.
- The PAUSE case's second entry is still `[ ]` while the first is `[x]`, with nothing staged in between. This is the story index's third `Top risks:` entry, observed.
- **Deviations from plan:** The PAUSE case's "nothing staged in between" rests on the fake wrapper's call log holding exactly one `--unit` call and on the index text, not on a git index: the planted run copy is not a git repository and the fake wrapper stages nothing, so there is no staging to observe.
