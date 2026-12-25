### Task 4 — Let the setup row and the documents row stop for an agent and go on

**Goal:** Make `run_setup`, `run_single_row` and `run_catalog_row` run with a `TerminalDrive`, so that each can end at an agent it needs and continue at that agent's return, while a request without one behaves byte for byte as today.

**Depends on:** Task 3, which provides `TerminalDrive` with `wrap(executor)`, `limits`, `signals`, `counter`, `resumes(flow)`, `row_state()` and `hold(flow, state)`; `TerminalExecutor(contracts, prompt_builder, usage_sink, cwd, drive)`; `TerminalSessions`, a `NodeSessions` subclass; and the exception `AgentsNeeded`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_run.py`
- `devscene-flow-host/tests/test_terminal_rows.py` (new)

**Work:**

- [ ] Add `terminal: TerminalDrive | None = None` to `SetupRequest` and `RowRequest`. With `None`, no line of either runner behaves differently.
- [ ] `run_single_row`: with a `terminal`, build `TerminalSessions`, pass the executor, limits, signals and counter through its wrappers, and, when `terminal.resumes(graph.flow)` holds and the saved step is a `Dispatch` or a `DispatchSet`, continue that walk with `outcome=None` in place of starting it. The checks for an unanswered park stay first. A held push still raises `HeldPushError` in the same call, before another agent is handed out.
- [ ] `run_setup`: the same, ahead of the `restart` branch, so a resumed setup row never starts its graph again. Its executor is a `TerminalExecutor` in place of `ClaudeExecutor`, with the same `ScreenPromptBuilder` and the same `ScreenReplySink` over the sessions, so the screen's reply reaches the verdict file by the code a headless run uses.
- [ ] What the rows hold in memory survives a call. When `AgentsNeeded` passes, `run_setup` calls `hold` with `ScreenState`'s `target`, `safe` and `passed`, and `run_catalog_row` with `CatalogState`'s `target`, each as plain JSON values; the exception then goes on. On a resumed row the state is rebuilt from `row_state()` before anything runs. A state that does not decode is a `ValueError` naming the flow. When the setup row passes, it hands `terminal` the SHA-256 the screen passed for the checklist, for Task 5's check.
- [ ] `catalog_run.py` → `_executor`: with a `terminal`, `DocsDocumentsExecutor` wraps a `TerminalExecutor` in place of `ClaudeExecutor`, with the same `CatalogPromptBuilder`. No agent flag, MCP file or session environment is built, since no session is launched. Update the three module docstrings' rules.

**Verification:**

- `test_terminal_rows.py`, over the real docs graphs and the real `plugin/` prompt blocks, with planted records under `tmp_path`:
  - the setup row hands out `prompt-injection-reviewer` with the prompt `ScreenPromptBuilder` builds. A new drive with a `SAFE` return passes the row, and the script was called with the same arguments as in a headless drive;
  - a document is written, reviewed `FAIL`, revised and reviewed `PASS` over four calls, and the progress record on disk after each call equals the one a headless drive leaves at that point;
  - an edit to the checklist between two calls does not change the target of the agent already out;
  - three unusable returns from `docs-writer` leave the entry open and put the document back, as today.
- The existing suites of the three modules pass with no expected value changed.
