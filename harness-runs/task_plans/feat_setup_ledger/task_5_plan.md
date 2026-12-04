### Task 5 — Wire the ledger node into the drive and run the graph-change gate before the setup row on a resume

**Goal:** Hand the setup graph's ledger node what it needs: the gate's own graph-file list, so the hash it writes is the gate's digest, and the run's remote-skipped ids. Then move the graph-change gate so that, on a drive whose ledger already exists, it runs **before** the setup row. A changed setup graph then parks on the graph-change question before the screen dispatches anything.

**Depends on:**
- **Task 4**: the shipped `cli/templates/scripts/flows/task_setup.graph.json` now walks `check_task_prompt → write_ledger → commit_ledger → screen … → commit_rescreened → mark_screened → commit_marked → setup_done`.
- **Task 3**: `SetupFunctions(..., graph_files: Sequence[tuple[str, Path]] = (), remote_skipped: Sequence[str] = ())`. With empty `graph_files`, `write_ledger` fails with `RecordError` (`no graph files to hash for the ledger's graph-hash line`); `commit_ledger` calls `--artifact ledger`, with no `--push`.
- **Task 2**: `mark_screened` flips `P0` to `[x]`, and `commit_marked` commits it with `--artifact ledger-flip --entry P0`.

**Where this layer stops.** `EngineRequest.remote_skipped` gets a default of `()` here. **Task 6** fills it from the driver's new `--remote-skipped` flag and updates `devscene-flow-host/README.md`. The driver's end-to-end suites, `tests/test_run_driver_walk.py` and `tests/test_run_driver_command.py`, are also **Task 6**'s. They run `main` over the real graph, so their wrapper-call lists and log order move with this task and Task 4. They stay red until Task 6 and are not this task's to run or fix. The watcher that passes the flag is **Task 7**'s.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/planning_run.py`
- `devscene-flow-host/tests/test_setup_run.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_planning_run.py`

**Work:**

- [ ] `setup_run.py`:
  - `SetupRequest` gains `graph_files: tuple[tuple[str, Path], ...]` (required) and `remote_skipped: tuple[str, ...] = ()`. `run_setup` passes both to `SetupFunctions`.
  - Docstring: *"Deliberately not covered: The ledger and pins: the engine's, after setup"* becomes pins only; the ledger is now the setup row's own `write_ledger` node.
- [ ] `engine_run.py`:
  - `EngineRequest` gains `remote_skipped: tuple[str, ...] = ()`. Each `SetupRequest` is built with `graph_files=request.graph_files` and `remote_skipped=request.remote_skipped`.
  - The drive order becomes: the kill-switch, `STOP` and branch checks as today; then, **when `records/ledger.py` → `ledger_path(worktree, state_dir, branch)` is a file**, the gate (`check_graphs`, unchanged), whose `parked` is `park` and `stop` is `graph_stop`, running no setup row; then the setup rows; then `require_ledger`; then, **only when the gate has not run in this drive**, the gate; then the rows.
  - On a fresh drive that second gate run finds the digest `write_ledger` recorded and is `unchanged`.
  - `consumed` keeps the order in which the steps ran.
  - Rewrite the module docstring's steps 3–5 and its `consumed` sentence to this order.
- [ ] `planning_run.py` and `test_planning_run.py`:
  - `SETUP_CREATES_LEDGER` becomes `"the setup graph's write_ledger node creates it"`.
  - The one literal `test_planning_run.py` asserts for it (*"…; the setup session creates it"*) moves with it, written as a literal.
- [ ] `test_setup_run.py`, against the real graph, extending the suite's planted wrapper, prompt and config. Cases:
  - **Fresh walk.** No ledger: the ledger is written with the §1.3 header line `# Flow progress — <branch>   (engine: task)`, `P0` `[ ]` before the screen, and a `- graph-hash:` line equal to the digest of the `graph_files` handed in. The wrapper log shows `--artifact ledger` with no `--push`. With the screen clear, `P0` ends `[x]` and the log shows `--artifact ledger-flip --entry P0`.
  - **Resume.** A ledger present is left byte-identical apart from the `P0` mark.
  - **Remote skip.** `remote_skipped=("qa",)` with `qa` on seeds `E` only.
  - **Missing prompt.** It still parks at `check_task_prompt` with no ledger written.
  - **Failing write.** A `write_ledger` failure (an unresolvable phase planted in the config) parks raised by `task_setup write_ledger`, through `call_failures.function_failure_park`.
  - Update the header's rule to match.
- [ ] `test_engine_run.py`:
  - **Fresh drive.** No ledger: the setup row writes it, the gate is `unchanged`, and the wrapper log carries no `--artifact graph-hash` call.
  - **Resume with a changed digest.** It returns `park` with **no** `[setup-drive]` narration and no screen call, which shows the gate ran before the setup row.
  - **Resume with no recorded line.** A ledger without `- graph-hash:` is recorded and committed as `graph-hash`, then the setup row runs.
  - **The missing-ledger message.** The case asserting the refusal now asserts `…; the setup graph's write_ledger node creates it`. If the real graph can no longer reach it, use a planted setup graph without the ledger nodes, or name the refusal under the header's *"Deliberately not covered"* with its reason.
  - The header's rule restates the new order.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_run.py`, `… test tests/test_engine_run.py` and `… test tests/test_planning_run.py` pass, each as its own plain command.
- In the fresh-drive case, one git log shows exactly one ledger-creation commit (`chore: Add flow-progress ledger for <branch>`) and no `chore: Record graph hash for <branch>` commit. That is the story index's second risk: a first drive must never park on a false graph change.

**Deviations from plan:**
- The git-log check runs against `test_engine_run.py`'s planted wrapper, not the real `commit-on-branch.sh`. No suite in this package runs the real wrapper. The old planted wrapper exited 1 on every call, so the setup row's new `commit_ledger` node would have parked every passing drive. The replacement `_WRAPPER` commits the ledger in the fixture repo under the subjects copied as literals from `unit-commit-lib.sh` → `ucl_artifact` (`ledger`, `ledger-flip`, `graph-hash`), and exits 3 when nothing is staged. `test_a_fresh_drive_writes_the_ledger_once_and_the_gate_finds_it_unchanged` asserts the full `git log --format=%s`. That evidence shows the drive's commit calls, not the real wrapper's subject table.
- The fresh-drive case runs with `table=()`, so no planning row starts a node session (the suite runs none). The hand-off is `P1`, the written ledger's first open entry.
- The missing-ledger case's planted setup graph removes `mark_screened` and `commit_marked` as well as `write_ledger` and `commit_ledger`. `mark_screened_entry` raises `RecordError` on a missing ledger, so with only the ledger nodes removed the row would park at `mark_screened` before `require_ledger` is reached.
- On a resume, `commit_ledger` and `commit_marked` call the wrapper on every drive, even when there is nothing new to commit (exit 3). The engine suite's resolved-row case now asserts `ledger` and `ledger-flip --entry P0` wrapper calls where it previously asserted none.
