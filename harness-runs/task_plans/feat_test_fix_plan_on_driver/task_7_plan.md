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

**Work:**

- [ ] **`FixPlanExecutor(inner, *, repo_root, state_dir, branch, memory, documents, narrate)`.** `documents` is `Callable[[str], Mapping[str, object] | None]`, given `NodeSessions.return_document` by Task 12. The round is `j = resolve_gate_round(repo_root, state_dir, branch, TASK_GATE_KEY).number`, derived per dispatch, and `<index>` is `test_fix_plan_path(…, j)`.
  - **Heartbeat.** Before delegating, narrate `[G · test-fix-plan · iter <i>] → test-fix-plan-writer` for a writer node, and `[G · test-fix-plan · arch · iter <i>] → architecture-reviewer` for `gate`, where `<i>` is the dispatch's `iteration` counter. A node or agent outside these is a `ValueError`.
- [ ] **Clear an untracked draft before `write` only.** Before a `write` dispatch, unlink `<index>` when it is a file git does not track (`records/git_tracked.py` → `is_tracked`). Remove `test_fix_findings_dir(…, j)` whole when it is a directory git does not track. Narrate each removal as `G: removed <path>, which git does not track, before the test fix plan's dispatch`.
  - Never touch a tracked path, so answer mode's committed index is kept.
  - Never touch `<test_fix_review_folder>`, whose next free index continues past earlier reviews.
  - This follows `host/stale_review.py` → `clear_stale_review`'s rule, re-stated here because that function takes a `LoopRow`.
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
- [ ] **`tests/test_fix_plan_executor.py`**, over a stub inner executor returning planted `Completed` / `Failed` values, a planted `documents` mapping and a git repository under `tmp_path`:
  - one case per check above, each asserting the exact `Failed` reason;
  - `fixable: 2` → `returned`; `fixable: 0` → `unfixable`;
  - a gate `FAIL` records the repo-relative findings file;
  - an untracked draft index and folder are removed before `write` and narrated;
  - a tracked index is kept before `answer`;
  - each heartbeat line is narrated before the inner call.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_executor.py` passes. Every expected reason and narration line is a literal written from this file, never taken from the module's output.
