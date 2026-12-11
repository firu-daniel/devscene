### Task 13 — The engine hands the Run gates row its agent and session fields

**Goal:** `run_engine`'s Run gates row adapter passes the agent CLI, plugin, session and environment fields the row now needs to dispatch G.2's sessions, as the loop rows' adapter already does.

**Depends on:**
- **Task 12**: `host/run_gates_run.py` → `RunGatesRequest` gains, after `read_process_table` and each with a default, `plugin_dir: Path | None = None`, `plugin_dir_added: bool = False`, `command: tuple[str, ...] = ()`, `shared_args: tuple[str, ...] = ()`, `venv: Path | None = None` and `scratch: Path | None = None`. The names match `host/loop_run.py` → `LoopRequest`; the defaults exist only so Task 12's unit type-checks before this task lands. `run_gates_row` raises `ValueError` naming `plugin_dir` or `scratch` when either is unset, so this task must pass every one of the six.
- **Task 12**: `RunGatesOutcome` gains `session_rows`, typed as `NodeSessions.rows` is and defaulting to `()`, declared last: the drive's `NodeSessions.rows`, or `()`.

**Where this layer stops.** The adapter and its docstring only. The engine's resolved check for the row (`_run_gates_resolved`), its `handed_off`-with-`next_entry` rule, `_held` and the table order are unchanged. A Run gates park holds nothing: its unconsumed pairs stay readable by G.0's lookup at the top level or under `answered/`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] **`_run_gates_row`.**
  - Build `RunGatesRequest` with the six new fields from `EngineRequest`, field for field as `_run_loop_row` builds `LoopRequest`: `plugin_dir=request.plugin_dir`, `plugin_dir_added=request.plugin_dir_added`, `command=request.command`, `shared_args=request.shared_args`, `venv=request.venv` and `scratch=request.scratch`.
  - Return `_RowResult(outcome.kind, outcome.consumed, outcome.session_rows, outcome.next_entry)` in place of today's `()` for the session rows.
- [ ] **Docstring.** Step 6 says the Run gates row now dispatches agent sessions for G.2, and that its `End` with `G` open is still handed off at `G` at once.
- [ ] **`tests/test_engine_run.py`.** The suite already replaces the Run gates runner through `pytest`'s monkeypatch and records the request it is given. Add one case asserting that request's six new fields equal the `EngineRequest`'s values. Add another asserting that a stubbed outcome's `session_rows` reach the engine outcome's `session_rows`. Update any case constructing `RunGatesRequest` or `RunGatesOutcome` by keyword.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes.
