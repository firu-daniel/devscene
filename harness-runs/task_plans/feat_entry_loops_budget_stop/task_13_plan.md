### Task 13 — Decide where a loop row's drive enters

**Goal:** Decide, at the start of each drive of a loop row, whether to run nothing, continue the saved walk or start the loop again at `pick`. The resume rule is the run-phases research's: a live walk is never continued across drives. A crash or kill inside a unit therefore re-runs the whole unit, with the drive start's restore having removed what it left. Two exceptions come first:
- an unanswered park stays parked and runs nothing (`harness-runs/lessons.md` → *"A park is left only by its answer"*);
- an answered function-node park re-runs that node alone, so a failed commit is retried without re-running the unit (*"A failed deterministic step … parks so that answering it re-runs that step alone"*).

Both are checked before the index is read as finished (*"A resume decision checks the saved walk for a parked step before it reads the ledger as 'all done'"*).

**Depends on:** Tasks 8, 10 and 12.
- **Task 8:** `records/readiness.py` → `read_readiness`.
- **Task 10:** `host/entry_loop.py` → `first_open_unit(entries) -> ReadinessEntry | None`, `LoopRow`, `loop_path` and `PICK_NODE`.
- **Task 12:** `tests/entry_loop_graph.py` → `entry_loop_graph(…)`, the graph this task's suite decides over.

**What this task hands on:** Task 14 calls `decide_loop_entry` after the drive start and acts on its four results: run nothing for `LoopDone` and `LoopStillParked`, `continue_run` for `ContinueLoop`, `start_run` at `entry` for `StartLoop`. It passes `answered_function_park`'s answer as `prepare_drive`'s `keep_walk`, as `run_planning` does.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py` (new)
- `devscene-flow-host/tests/test_loop_entry.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` and `devscene-flow-host/src/devscene_flow_host/host/call_failures.py` — only if the third Work bullet's widening is needed

**Work:**

- [ ] `host/loop_entry.py` — docstring with *"The rule:"*, citing `docs/run-phases-graph-research/README.md` → **Resume, one rule.**, and *"Deliberately not covered"*. That list names: delivering an answered escalation's text to the unit's implementer, which is the row's item; pins; and the restore itself (`host/drive_start.py`). Frozen results: `LoopDone`, `LoopStillParked(node: str)`, `ContinueLoop(outcome: str)` and `StartLoop(entry: str)`, plus the alias `LoopEntry` over the four.
- [ ] `decide_loop_entry(walker, repo_root, state_dir, branch, row) -> LoopEntry`, in this order:
  1. An open question (`records/clarifications.py` → `read_open_questions`) whose origin is one of `walker.graph`'s node ids is `LoopStillParked` naming that node. The origin is read as `host/call_failures.py` → `function_origin` reads a pair's origin.
  2. `host/planning_entry.py` → `answered_function_park(walker, repo_root, state_dir, branch)` holding is `ContinueLoop` with the saved `Interrupt`'s `resume_outcome`.
  3. No open entry in the rendered index is `LoopDone`.
  4. Otherwise `StartLoop(PICK_NODE)`, whatever the saved walk holds; a saved walk the store cannot read counts as none.

  `loop_resolved(…)` is `True` exactly when the result is `LoopDone`, and writes nothing.
- [ ] Reuse, never copy: if `answered_function_park` or `function_origin` needs widening to serve a non-planning graph, widen it in its own module and keep the planning suites' expectations unchanged. A second copy here is a defect (`.claude/context/conventions.md` → *"Before adding a copy of anything, grep for it."*).
- [ ] `tests/test_loop_entry.py`, opening on its rule. It plants the run copy, the index and the clarifications under `tmp_path` and opens a walker over `entry_loop_graph(review=False, already_passing_closes=False)` with `host/walking.py` → `open_walker`. Cases:
  - no saved walk with an open entry is `StartLoop("pick")`;
  - every entry `[x]` is `LoopDone`;
  - a saved walk pending at `implement` mid-unit is still `StartLoop("pick")`;
  - an open question raised by `implement` is `LoopStillParked("implement")`, even with every entry `[x]`;
  - a saved `Interrupt` at `commit` whose question is answered is `ContinueLoop("answered")`, even with every entry `[x]`;
  - the same `Interrupt` unanswered is `LoopStillParked("commit")`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_entry.py` passes.
- The two "even with every entry `[x]`" cases hold: the park is checked before the index.
