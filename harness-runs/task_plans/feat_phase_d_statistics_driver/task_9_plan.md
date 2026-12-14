### Task 9 — Extract what two row runners share into `host/row_walk.py`

**Goal:** Move the pieces of the Run gates row's runner that the statistics row also needs into one module, so the new runner adds no second copy. Behaviour does not change.

**Where this task stops.** It adds no row. Task 11 is the second user. `host/setup_run.py` keeps its own park, whose text choice differs; only its pending-node read moves.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/row_walk.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/tests/test_row_walk.py` (new)

**Work:**

- [ ] **`row_walk.py`** holds four names, each moved from `run_gates_run.py` with its behaviour kept, under a docstring stating its rule and *"Deliberately not covered"*:
  - `KillSwitchSignals(inner, main_repo)`, today `_Signals`: `FileRunSignals` with the main checkout's kill switch also read as STOP, passing `halted_by`, `time_stop` and `pause_requested` through.
  - `open_park_nodes(graph, repo_root, state_dir, branch) -> tuple[str, ...]`, today `_open_park_nodes`: the graph's nodes with an open question raised by `<flow> <node>` plus `RAISED_BY_SUFFIX`, in order and without duplicates.
  - `async park_once(*, graph, node, title, body, repo_root, state_dir, branch, narrate, already_parked)`, today `_park`: writes one park raised by `<flow> <node>`, then narrates `PARKED_LINE`. When that raiser's question is already open it narrates `already_parked` and writes nothing.
  - `async pending_node(walker) -> str` and `NO_NODE`, today `_pending_node`: the saved `Call` or `Dispatch`'s node, else `none`.
- [ ] **The two callers.** `run_gates_run.py` uses all four and keeps no copy; its `ALREADY_PARKED_NARRATION` text stays its own and is passed in. `setup_run.py` imports `pending_node` and `NO_NODE` and drops its duplicates.
- [ ] **`test_row_walk.py`**, over records planted under `tmp_path`:
  - STOP is requested with the main checkout's kill switch present and no run-copy `STOP`, and not with neither;
  - an open question is found by its exact raiser, and one raised by another flow with the same node id is not;
  - a second `park_once` for the same node writes no second file and narrates the text it was given;
  - `pending_node` answers the node of a saved call, and `none` for a fresh walk.

**Verification:**

- `tests/test_row_walk.py` passes, and `bash scripts/python-service.sh --package devscene-flow-host typecheck` is clean.
- `git grep -n -e "class _Signals" -e "def _open_park_nodes" -e "def _pending_node" -- devscene-flow-host/src` prints nothing.
- The diff of `run_gates_run.py` and `setup_run.py` only removes the moved code and changes the calls; their module docstrings name the new owner where they described a moved piece.

**Deviations from plan:**

- The plan has `setup_run.py` import `NO_NODE` as well as `pending_node`. Its only use of `NO_NODE` was inside the moved function, so the import would be unused and fail `ruff` (`F401`). It imports `pending_node` alone.
- The plan's `git grep` check was to print nothing. It prints one line, `host/loop_run.py` → `async def _pending_nodes(`, because `def _pending_node` is a prefix of that name. That function predates this task, answers a set of nodes and is not one of the moved pieces, so it stays. None of the three moved definitions is left in `run_gates_run.py` or `setup_run.py`.
- **Assumption:** `park_once` narrates `already_parked` exactly as given, so the caller formats the node into it; reversible, since `run_gates_run.py` is its only caller until Task 11.
- `run_gates_run.py` keeps a `_park` that only binds the request's fields and its already-parked text to `park_once`, because three exits call it; it holds no copy of the moved logic.
