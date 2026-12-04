### Task 6 — Add `--remote-skipped` to `devscene-run-driver` and update the flow host's README

**Goal:** The setup session read the launch prompt's remote-job clause and recorded it on the ledger's `remote-skipped:` line. Once that session is gone, the run driver has to be told. Give `devscene-run-driver` an optional `--remote-skipped <ids>` flag, carried into the drive. Then bring `devscene-flow-host/README.md` in line with the driver's new place, its argv, the ledger node and the gate's placement.

**Depends on:**
- **Task 5**: `host/engine_run.py` → `EngineRequest.remote_skipped: tuple[str, ...] = ()`, threaded through `SetupRequest` into `SetupFunctions`. Task 5 also moves the gate: on a drive whose ledger exists, the gate runs before the setup row; otherwise after it.
- **Task 1**: `host/ledger_creation.py` → `REMOTE_SKIPPABLE: Final = ("qa",)`, the ids that seed a `[-]`.

**Where this layer stops.** The watcher that passes `--remote-skipped qa` is **Task 7**'s. It passes the flag exactly when `autonomous-watcher.sh` → `job_qa_remote_skipped task` succeeds, and omits it otherwise. The developer documents under `docs/` are **Task 9**'s.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] `run_driver.py` — the flag:
  - Add `REMOTE_SKIPPED_FLAG: Final = "--remote-skipped"` and `REMOTE_SKIPPED_NONE: Final = "none"`. It is optional and takes one value; a repeat keeps the last, as every flag does.
  - The value `none` is `()`. Otherwise it is split on `,`, and every id must be in `REMOTE_SKIPPABLE`.
  - An empty value is `UsageError("--remote-skipped needs a value")` / `… a non-empty value`, as the required flags word it. An unknown id is `UsageError` worded `unknown --remote-skipped id '<id>' (known: qa)`, the known ids joined from `REMOTE_SKIPPABLE`.
  - `Invocation` gains `remote_skipped: tuple[str, ...]`, and `_drive` passes it to `EngineRequest(remote_skipped=…)`.
  - The module docstring's command line becomes `--engine <engine> --branch --worktree --main-repo --plugin-dir --flows --log --formatter [--plugin-dir-added] [--remote-skipped <ids>] -- <agent_cli> …`. Its narration sentence names the setup row's ledger node.
- [ ] `test_run_driver_command.py` — `parse` cases with literal expectations:
  - absent → `()`;
  - `--remote-skipped qa` → `("qa",)`;
  - `--remote-skipped none` → `()`;
  - `--remote-skipped parity` → exit `2`, with exactly `run-driver: unknown --remote-skipped id 'parity' (known: qa)` on stderr;
  - `--remote-skipped` with no value → the usage fault's exact line.

  Also update the header's rule, and any case that asserts the full flag set.
- [ ] `devscene-flow-host/README.md`:
  - The `devscene-run-driver` paragraph: no longer *"the watcher's middle step between its setup session and its engine session"*, but the watcher's first step on a script-driven launch, before its engine session; its command line gains `[--remote-skipped <ids>]`.
  - **The graph-change gate.**: replace *"after the ledger check and before any row"* with the two placements Task 5 built.
  - The list of what the host commits: add `write_ledger` / `commit_ledger` (the `ledger` artifact) and `mark_screened` / `commit_marked` (`ledger-flip --entry P0`) beside the existing `- graph-hash:` item. Say the gate still records the line on a ledger that has none, such as one an engine session wrote with the pilot off.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_command.py` passes.
- Grep `devscene-flow-host/README.md` for `setup session` and find no line that still describes the watcher launching one.
