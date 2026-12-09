### Task 10 — The Run gates function table: resolve, run the round, flip `G`

**Goal:** The `FunctionHost` for the `task_run_gates` graph. Each function keeps GraphScene's function-node contract: one effect, checked before it acts, safe to run again (`.claude/context/devscene-flow-host.md` → `## Errors`). Together they bind the graph's four function names, along with the table of their step-mode outcomes and the row's exempt set.

**Depends on:**
- **Task 2**: graph `task_run_gates`, functions `resolve_gate_round`, `run_gate_round`, `flip_run_gates` and `push_branch`. Their outcomes: `resolve_gate_round` → `run` | `hand_off`; `run_gate_round` → `passed` | `failed` | `in_session` | `interrupted`; `flip_run_gates` → `committed` | `landed_wrong`; `push_branch` → `pushed` | `push_held` | `branch_gone`. Every function may also answer `Failed`, which the graph routes as `error`.
- **Task 4**: `records/ledger.py` → `RUN_GATES_ENTRY = "G"`.
- **Task 6**: `records/gate_lane.py` → `read_gate_lane(…) -> GateLane` and `gate_label(gate_key, gate_round)`.
- **Task 7**: `host/gate_rounds.py` → `resolve_gate_round(repo_root, state_dir, branch, gate_key) -> GateRound(number, arm)`, with `arm` one of `run` / `answer` / `fix`, and `TASK_GATE_KEY = "task"`.
- **Task 9**: `host/gate_round.py` → `run_gate_round(GateRoundRequest, *, clock) -> GateRoundResult(kind, line)`, with `kind` one of `pass` / `fail` / `in_session` / `interrupted`. It raises `GateRoundError`.

**Where this layer stops.** The walk, its signals, its exits and the pause record are **Task 12**'s runner. Task 11 holds this table to the graph (check 11) and its literals to the core. This module decides nothing about hand-off targets: the runner reads `G`'s mark after an `End`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py` (new)
- `devscene-flow-host/tests/test_run_gates.py` (new)

**Work:**

- [ ] **Names and tables.**
  - `Final` names for the four functions and their outcomes: `RUN_OUTCOME = "run"`, `HAND_OFF_OUTCOME = "hand_off"`, `PASSED_OUTCOME = "passed"`, `FAILED_OUTCOME = "failed"`, `IN_SESSION_OUTCOME = "in_session"`, `INTERRUPTED_OUTCOME = "interrupted"`. Import the commit and push outcomes from their defining module, `host/planning_functions.py` → `COMMITTED_OUTCOME`, `LANDED_WRONG_OUTCOME`, `PUSHED_OUTCOME`, `PUSH_HELD_OUTCOME`, `BRANCH_GONE_OUTCOME`, as `host/setup_functions.py` imports them; never retype them. Never take them from `host/entry_loop.py`, which only re-binds two of them (a re-export `mypy` `strict` rejects under `no_implicit_reexport`), or from `host/push_points.py`, which defines none of them. `host/push_points.py` → `push_branch` and `host/commit_points.py` are sources of functions only.
  - `RUN_GATES_FUNCTIONS: Final[Mapping[str, str]]` maps each function to its step-mode outcome, in the shape of `host/setup_functions.py` → `SETUP_FUNCTIONS`.
  - `RUN_GATES_EXEMPT: Final = frozenset({"run_gate_round"})` is the registration Task 8 reads: the gate round is exempt from the boundary time check (decided 2026-12-06).
  - `RunGatesFunctions(repo_root, main_repo, state_dir, branch, narrate, environ)` answers `handles(function)` and `async run(call)` as `SetupFunctions` does. An unknown function is a `ValueError`.
- [ ] **`resolve_gate_round` and `run_gate_round`.**
  - **`resolve_gate_round`** derives the round from the tree on every call (G.0: *"derived from the tree, never carried in memory"*).
    - `run` → narrate `G: round <j> runs its gates` → `Completed("run")`.
    - `answer` → narrate `G: round <j> is pending an answer; the engine session resumes at G.2` → `Completed("hand_off")`.
    - `fix` → narrate `G: round <j>'s test fix plan is in flight; the engine session resumes at G.4` → `Completed("hand_off")`.
  - **`run_gate_round`** derives the round again. An arm other than `run`, met when the walk resumed at `gates` after a park, answers `Completed("interrupted")` so `resolve` re-decides; it never parks on a round it cannot run. Otherwise it calls `run_gate_round` with label `gate_label(TASK_GATE_KEY, j)` and maps `pass`/`fail`/`in_session`/`interrupted` to `passed`/`failed`/`in_session`/`interrupted`. A `GateRoundError` is `Failed("agent", <its message>)`.
- [ ] **`flip_run_gates` and `push_branch`.**
  - **`flip_run_gates`** checks before it acts: the round derived now must read `pass` from `read_gate_lane`. Anything else is `Failed("agent", "flip_run_gates at '<node>': round <j> has no pass verdict")` (`harness-runs/lessons.md` → *"A unit's tick never lands without its work"*).
  - It then flips `RUN_GATES_ENTRY` and commits it exactly as `host/entry_loop.py` → `EntryLoopFunctions._flip` does: `flip_ledger_entry`, `commit_artifact(… "ledger-flip", entry=RUN_GATES_ENTRY, push=False)`, `landed_wrong_reason`, narrating `G: ledger entry G ticked: <sha> <subject>`.
  - Re-run on a `G` already `[x]`, the wrapper's own `already-[x]` answer reads as `committed`, as the existing flip reads it.
  - **`push_branch`** pushes through `host/push_points.py` → `push_branch`, mapping its result as `EntryLoopFunctions` maps it.
- [ ] **The docstring and `tests/test_run_gates.py`.** The docstring gives the rule per function and lists under *"Deliberately not covered"* the gate round's own launch and wait (Task 9's module) and the walk. The tests plant a `git init` worktree and main checkout under `tmp_path`, with a fake launcher planted through Task 9's `tests/fake_launcher.py` → `plant_launcher(main_repo, worktree, state_dir, branch, script)`, a stub commit wrapper and `PD_GATE_POLL_SECS=0`. Cases:
  - each `resolve_gate_round` arm, with its exact narration;
  - `run_gate_round` on each of the four results;
  - a refusal → `Failed("agent", …)`;
  - `run_gate_round` with a `fix` arm → `interrupted`, the launcher never invoked;
  - `flip_run_gates` with no `pass` in the lane → the exact `Failed` text and the ledger untouched;
  - `flip_run_gates` with `pass` → `committed`, the ledger's `G` line `[x]` and the wrapper argv `--artifact ledger-flip --entry G`;
  - `RUN_GATES_FUNCTIONS` holds exactly the four names.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates.py` passes.
- The module imports from defining modules only, never from the package root (`.claude/context/devscene-flow-host.md` → `## The internal layers`).

**Deviations from plan:**
- `host/commit_points.py` → `flip_ledger_entry` refused `G` (`_FLIPPABLE_ENTRIES` lacked it, a `ValueError`), so the flip the plan specifies could not run. Added `RUN_GATES_ENTRY` to `_FLIPPABLE_ENTRIES` and its docstring, and moved the refusal message to `… C2g, C2m, C2f, C or G, not '<id>'`; updated the two literals in `tests/test_commit_points.py` that quote it. These files sit outside Targets but inside this layer.
- The method is `provides(function)`, not `handles`: GraphScene's `FunctionHost` protocol (`graphscene/src/graphscene/model/execution.py` → `FunctionHost`) and `SetupFunctions` both name it `provides`.
- `RunGatesFunctions` takes a seventh keyword, `observations: Observations`, because `push_outcome` (the mapping `EntryLoopFunctions` uses for `push_branch`) records a `silent-failure` observation on a failed push. The runner (Task 12) passes the instance it flushes.
- Only `COMMITTED_OUTCOME`, `PUSHED_OUTCOME` and `PUSH_BRANCH` are imported from `host/planning_functions.py`. `LANDED_WRONG_OUTCOME`, `PUSH_HELD_OUTCOME` and `BRANCH_GONE_OUTCOME` come back from `commit_outcome` / `push_outcome` and are never named here, and `ruff` rejects an unused import.
- **Assumption:** `run_gate_round`'s `failed` is `Completed("failed")` with no detail. The fail line is narrated by Task 9's module, and the runner reads `G`'s mark after `End`. This is reversible by passing `result.line` as the detail.
- The **Verification:** bullet asking for `tests/test_run_gates.py` was run. `push_branch` has no case here, because its mapping is `push_outcome`'s, which `tests/test_planning_functions.py` asserts.
