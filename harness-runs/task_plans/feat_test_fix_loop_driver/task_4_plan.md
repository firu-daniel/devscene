### Task 4 — Add `host/fix_loop.py`: row `G.4` per round, its pieces and its boundary rule

**Goal:** One module that turns a gate round number into the unit loop's row `G.4` and hands the Run gates row everything it needs to walk that round's findings.

**Depends on:** Task 3, which gives `LoopRow` the field `park_label`, `entry_loop.py` the function `park_unit(row, entry) -> str`, and `UnitAnswers` the parameter `function_parks: bool = False` and the method `kept(units: Collection[str] | None = None) -> tuple[int, ...]`.

**Where this task stops.** It decides no arm, writes no park and runs no walk. Task 6 routes the `implement` dispatch here, Task 7 the three function nodes, Task 8 builds one `GateFixLoop` per drive, and Task 9 uses `fix_answers` and `open_fix_units` for the held pairs.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_loop.py` (new)
- `devscene-flow-host/tests/test_fix_loop.py` (new)

**Work:**

- [ ] **The row.** `gate_fix_row(j: int) -> LoopRow`, from row `G.4` of `plugin/instructions/unit_loop_core.md` → `## Substitution table`: `row="G"`; `index` is `test_fix_plan_path("{state_dir}", "{branch}", TASK_GATE_KEY, j)` and `detail_file` is `test_fix_findings_dir(…same arguments…) + "finding_{k}.md"`, so the paths have one owner; `word="Finding"`, `heading_in_index=True`, `commit_unit="review_item"`, `findings_folder=None`, `review_first_line="Review the in-progress review item."`, `unit_label="Item {n}"`; `park_label` is `Finding {k} of gate round <j>`; no `ledger_entry`, no `generator`. Import `test_fix_*` names so that no test module ever collects them: the module's own public names do not start with `test`.
- [ ] **The answers.** `fix_answers(pairs, graph, *, repo_root) -> UnitAnswers` builds `UnitAnswers(pairs, graph, "G", repo_root=repo_root, function_parks=True)`. `open_fix_units(repo_root, state_dir, branch, gate_round: GateRound) -> frozenset[str]` is the `park_unit` of every open entry of the round's index when `gate_round.arm` is `fix`, else empty. A pair naming a closed finding is read by no agent, which is why the caller needs this set.
- [ ] **`GateFixLoop`.** Built with `repo_root`, `main_repo`, `state_dir`, `branch`, `observations`, `narrate` and the drive's `UnitAnswers`. One `UnitNotes` and one `FindingsMemory` last the drive; each round's pieces are built on first use and cached by `j`, because `EntryLoopFunctions` keeps its "never ticked" guard in the instance.
  - `functions(j) -> EntryLoopFunctions` over `gate_fix_row(j)`, `commit_wrapper_path(main_repo)` and `push_script_path(main_repo)`, its `on_committed` the answers' `unit_committed`.
  - `prompt(dispatch) -> str`, an `AgentPromptBuilder`: resolves the round with `resolve_gate_round(…, TASK_GATE_KEY)` and delegates to that round's `LoopPromptBuilder`, its `notes` the answers' `notes_for`. An arm other than `fix` is a `ValueError` naming the round.
  - `executor(inner, documents) -> Executor`: on each run resolves the round and delegates to that round's `EntryLoopExecutor` over `inner`. An arm other than `fix` is `Failed("agent", "implement: round <j> has no open finding")` with nothing dispatched.
- [ ] **The boundary.** `FIX_LOOP_NODES`, a frozenset of `pick`, `implement`, `advance`, `commit` and `fix_push`, and `GateFixBoundary(inner: BoundaryRule, *, repo_root, state_dir, branch)`. A pending set with no member in `FIX_LOOP_NODES` is `inner.seconds(pending)`. The lone `pick` call is `UnitBoundary(gate_fix_row(j), …).seconds(pending)` on the `fix` arm and `CALL_SECONDS` otherwise, or when the round cannot be read. Every other loop set is `None`, so PAUSE and the time check wait for the finding's commit. The module docstring states these rules under *"The rule:"* and the **Where this task stops.** items under *"Deliberately not covered"*.
- [ ] **`tests/test_fix_loop.py`**, with its header rule, over a `git init` repository under `tmp_path` (`tests/round_fixtures.py`). An index there carries `## Phase 2 Readiness — Ordered Fix List` with `1. [ ] **Finding 2** — b _(layer: cli)_`-style entries and `### <K>. <title>` headings. Cases:
  - `gate_fix_row(2)` renders the index and detail paths of round 2 as literals;
  - with round 1 complete and round 2 open, the prompt names round 2's finding file, never round 1's;
  - an entry at position 1 with id 2 reads `Item 1` in the heartbeat and `Finding 2 of gate round 1` in `open_fix_units`;
  - an answer naming `Finding 1 of gate round 1` is in that finding's prompt and not in round 2's `Finding 1`;
  - the boundary returns `None` for `implement`, `advance`, `commit` and `fix_push`, the unit's seconds at `pick`, and the inner rule's for `resolve` and `gates`;
  - `prompt` and `executor` on a `run` arm refuse as stated.

**Verification:**

- `tests/test_fix_loop.py` passes, every expected value a literal written from the rules above.
- `fix_loop.py` imports neither `run_gates.py`, `run_gates_run.py`, `gates_dispatch.py` nor `engine_run.py`, which import it.

**Deviations from plan:**

- **Assumption:** a round the executor cannot read (a `RecordError`) is `Failed("agent", <its message>)` with nothing dispatched, as `EntryLoopExecutor` treats an unreadable index; `prompt` lets it propagate. The plan names only the arm other than `fix`. Reversible: one `except` clause.
