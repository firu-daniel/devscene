### Task 7 — `FixPlanExecutor`: read the writer's and the gate's returns into the graph's outcomes, narrate G.2's heartbeats, clear an untracked draft

**Goal:** Wrap the run gates row's inner executor. The wrapper narrates each G.2 dispatch's heartbeat and removes a draft that git does not track before the first writer dispatch. It turns `test-fix-plan-writer`'s `returned` into `returned` or `unfixable` after checking the index it names, and records the gate's `FAIL` findings file for the revision prompt.

**Depends on:**
- **Task 1**'s graph:
  - the writer nodes `write`, `answer` and `revise` declare outcomes `returned`, `unfixable`, `questions`, `blocker` and `error`;
  - the gate node `gate` declares `PASS`, `FAIL`, `blocker` and `error`;
  - their heartbeats are `[G · test-fix-plan · iter {iteration}] → test-fix-plan-writer` and `[G · test-fix-plan · arch · iter {iteration}] → architecture-reviewer`.
- **Task 6**'s `host/fix_plan_prompts.py`:
  - `WRITE_NODE`, `ANSWER_NODE`, `REVISE_NODE`, `GATE_NODE`, `WRITER_AGENT` and `GATE_AGENT`;
  - `FixPlanMemory`, with `record(path: str)` and `findings() -> str | None`, the same instance the builder reads.
- **Task 4**'s `records/test_fix_plans.py` → `test_fix_plan_path(state_dir, branch, gate_key, j)` and `test_fix_findings_dir(…)`, repo-relative.

**Where this layer stops.** A `graphscene.Executor` wrapper only. It routes nothing itself: the graph routes the outcomes. It writes no park: Task 9 composes the parks for the `questions` / `blocker` / `error` / `cap` / `unfixable` stops, and Task 12 writes them. It reads each return through the `documents` callable, as `host/loop_prompts.py` → `EntryLoopExecutor` reads one, with the field names `plugin/schemas/test-fix-plan-writer.return.json` and `plugin/schemas/architecture-reviewer.return.json` declare (`harness-runs/lessons.md` → *"Before code consumes a field of another component's type, read how that type's existing consumers use it"*).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_executor.py` (new)
- `devscene-flow-host/tests/test_fix_plan_executor.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/stale_review.py`
- `devscene-flow-host/tests/test_stale_review.py`

**Work:**

- [ ] **`FixPlanExecutor(inner, *, repo_root, state_dir, branch, memory, documents, narrate)`.** `documents` is `Callable[[str], Mapping[str, object] | None]`, given `NodeSessions.return_document` by Task 12. The round is `j = resolve_gate_round(repo_root, state_dir, branch, TASK_GATE_KEY).number`, derived per dispatch, and `<index>` is `test_fix_plan_path(…, j)`.
  - **Heartbeat.** Before delegating, narrate `[G · test-fix-plan · iter <i>] → test-fix-plan-writer` for a writer node, and `[G · test-fix-plan · arch · iter <i>] → architecture-reviewer` for `gate`, where `<i>` is the dispatch's `iteration` counter. A node or agent outside these is a `ValueError`.
- [ ] **Clear an untracked draft before `write` only, through the rule's one body in `host/stale_review.py`.** The removal rule already has a home (`.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"*). So this task splits a path-level function out of `clear_stale_review` and does not copy it.
  - **In `host/stale_review.py`,** add `clear_untracked(repo_root: Path, index: str, folder: str, *, row: str, label: str, narrate: Callable[[str], None]) -> tuple[str, ...]`. It carries the existing rule and narration unchanged: unlink `index` when it is a file `is_tracked` says git does not track, remove `folder` whole when it is a directory git does not track, never touch a tracked path, narrate each removal as `<row>: removed <path>, which git does not track, before <label>'s dispatch`, and return the removed paths, index first.
  - `clear_stale_review` keeps its signature and its no-`generator` early return. It derives `index` through `loop_path`, `folder` through `review_findings_dir(index)`, and passes `row.row` and `generator.label`, delegating to `clear_untracked`. Its behaviour and its existing `tests/test_stale_review.py` cases stay as they are.
  - The module docstring's *"The rule:"* names `clear_untracked` as the rule's body and `clear_stale_review` as its `LoopRow` caller.
  - Add one `tests/test_stale_review.py` case that calls `clear_untracked` directly with an index and folder no `LoopRow` renders (for example `state/test_fix_plans/b_task_round_1.md` and `state/test_fix_plans/b_task_round_1/`), `row="G"` and `label="the test fix plan"`. It asserts both removals and the exact narration literal `G: removed state/test_fix_plans/b_task_round_1.md, which git does not track, before the test fix plan's dispatch`, written from this file.
  - **In `FixPlanExecutor`,** before a `write` dispatch, call `host/stale_review.py` → `clear_untracked(repo_root, <index>, test_fix_findings_dir(…, j), row="G", label="the test fix plan", narrate=narrate)`. It holds no unlink, `rmtree` or `is_tracked` body of its own.
  - `answer` and `revise` never call it, so answer mode's committed index is kept. `clear_untracked` also never touches a tracked path.
  - `<test_fix_review_folder>` is never passed, so its next free index continues past earlier reviews.
- [ ] **A writer's `Completed("returned")`**, read from `documents(<node>)`:
  - no string `fix_plan_file` is `Failed("infra", "returned carries no fix_plan_file")`;
  - one that, made repo-relative under `repo_root`, is not `<index>` is `Failed("agent", "test-fix-plan-writer returned names <path>, not <index>")`;
  - `<index>` not a file is `Failed("agent", "test-fix-plan-writer returned named <index> but wrote no file")`;
  - no integer `fixable` is `Failed("infra", "returned carries no fixable")`;
  - `fixable` `0` is `Completed("unfixable", <detail>)`; otherwise it passes unchanged.
  - `questions` and `blocker` pass unchanged; Task 9 reads their fields for the park.
- [ ] **The gate's returns.**
  - A `Completed("FAIL")` whose document carries no non-blank string `findings_file` is `Failed("infra", "FAIL carries no findings_file")`. Otherwise it records that path, made repo-relative, into `memory` and passes unchanged.
  - `PASS` and `blocker` pass unchanged.
  - Every `Failed` passes unchanged.
  - The module docstring's *"The rule:"* states all of this, and *"Deliberately not covered"* names routing, parks and prompts.
- [ ] **`tests/test_fix_plan_executor.py`**, over a stub inner executor returning planted `Completed` / `Failed` values, a planted `documents` mapping and a git repository under `tmp_path`.
  - **Header.** The module docstring opens *"The rule this file exists to enforce"* (`.claude/context/conventions.md` → `## The testing bar`). It states the rule: a writer's `returned` becomes `returned` or `unfixable` only after its `fix_plan_file` names this round's index and that file exists, a gate `FAIL` is recorded only with its findings file, each G.2 dispatch narrates its heartbeat first, and an untracked draft is cleared before `write` alone. It names what it deliberately does not cover: routing, parks and prompts, and the removal rule's own cases, which `tests/test_stale_review.py` owns.
  - **Cases:**
    - one case per check above, each asserting the exact `Failed` reason;
    - `fixable: 2` → `returned`; `fixable: 0` → `unfixable`;
    - a gate `FAIL` records the repo-relative findings file;
    - an untracked draft index and folder are removed before `write`, not before `answer`, and narrated;
    - a tracked index is kept before `answer`;
    - each heartbeat line is narrated before the inner call.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_executor.py` passes. Every expected reason and narration line is a literal written from this file, never taken from the module's output.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_stale_review.py` passes: its existing cases unchanged, and the new `clear_untracked` case.
- `git grep -n -F "which git does not track" -- devscene-flow-host/src` reports hits in `host/stale_review.py` only.

**Deviations from plan:**
- **Assumption:** before `write`, `clear_untracked`'s removal lines are narrated before the heartbeat, so the heartbeat sits directly above the dispatch. The plan does not fix this order, and swapping two calls reverses it.
- **Assumption:** a `RecordError` from `resolve_gate_round` propagates and is not turned into a `Failed`, as it does in `FixPlanPromptBuilder` and `clear_untracked`. Wrapping it is a one-line change if Task 12 wants it.
- **Assumption:** a blank `fix_plan_file` counts as a missing one, matching `EntryLoopExecutor`'s `index_path` check. `Completed("unfixable")` carries the inner result's `detail`. Both are local and easy to undo.
