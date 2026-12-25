### Task 4 — Let the setup row and the documents row stop for an agent and go on

**Goal:** Make `run_setup`, `run_single_row` and `run_catalog_row` run with a `TerminalDrive`, so that each can end at an agent it needs and continue at that agent's return, while a request without one behaves byte for byte as today.

**Depends on:** Task 3, which provides `TerminalDrive` with `wrap(executor)`, `limits`, `signals`, `counter`, `resumes(flow)`, `row_state()` and `hold(flow, state, *, checklist)`, which writes the record; `TerminalExecutor(contracts, prompt_builder, usage_sink, cwd, drive)`; `TerminalSessions`, a `NodeSessions` subclass; and the exception `AgentsNeeded`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_run.py`
- `devscene-flow-host/tests/test_terminal_rows.py` (new)

**Work:**

- [ ] Add `terminal: TerminalDrive | None = None` to `SetupRequest` and `RowRequest`, and `screened_checklist: str | None = None` to `SetupOutcome` and `RowRequest`: the SHA-256 of the checklist the run may commit. Task 7 has `run_engine` alone move it from the one to the other. With no `terminal`, no line of either runner behaves differently and both `screened_checklist` values stay `None`.
- [ ] `run_single_row`: with a `terminal`, build `TerminalSessions`, pass the executor, limits, signals and counter through its wrappers, and, when `terminal.resumes(graph.flow)` holds and the saved step is a `Dispatch` or a `DispatchSet`, continue that walk with `outcome=None` in place of starting it. The checks for an unanswered park stay first. A held push still raises `HeldPushError` in the same call, before another agent is handed out.
- [ ] `run_setup`: the same, ahead of the `restart` branch, so a resumed setup row never starts its graph again. Its executor is a `TerminalExecutor` in place of `ClaudeExecutor`, with the same `ScreenPromptBuilder` and the same `ScreenReplySink` over the sessions, so the screen's reply reaches the verdict file by the code a headless run uses.
- [ ] What the rows hold in memory survives a call. When `AgentsNeeded` passes, `run_setup` calls `hold` with `ScreenState`'s `target`, `safe` and `passed` and `checklist=None`, and `run_catalog_row` with `CatalogState`'s `target` and `checklist=request.screened_checklist`, each state as plain JSON values; the exception then goes on. On a resumed row the state is rebuilt from `row_state()` before anything runs. A state that does not decode is a `ValueError` naming the flow. When the setup row passes with a `terminal`, its outcome's `screened_checklist` is the SHA-256 the screen passed for the checklist. No row leaves it on the `TerminalDrive`.
- [ ] `catalog_run.py` → `_executor`: with a `terminal`, `DocsDocumentsExecutor` wraps a `TerminalExecutor` in place of `ClaudeExecutor`, with the same `CatalogPromptBuilder`. No agent flag, MCP file or session environment is built, since no session is launched. Update the three module docstrings' rules.

**Verification:**

- `test_terminal_rows.py`, over the real docs graphs and the real `plugin/` prompt blocks, with planted records under `tmp_path`:
  - the setup row hands out `prompt-injection-reviewer` with the prompt `ScreenPromptBuilder` builds. A new drive with a `SAFE` return passes the row, and the script was called with the same arguments as in a headless drive;
  - a document is written, reviewed `FAIL`, revised and reviewed `PASS` over four calls, and the progress record on disk after each call equals the one a headless drive leaves at that point;
  - an edit to the checklist between two calls does not change the target of the agent already out;
  - three unusable returns from `docs-writer` leave the entry open and put the document back, as today.
- `test_terminal_rows.py` also asserts that the passed setup row's `screened_checklist` is the planted checklist's digest, a literal, and has a case for a setup request and a row request without a `terminal`: `screened_checklist` is `None`, and nothing is written under `terminal_runs/`.
- `git diff` shows every new branch in the three modules behind `terminal is not None`, and no change to an existing test file.

**Deviations from plan:**

- Added to `run_setup`, with a `terminal` only: a file that changed while its reviewer was out is screened again (`_EditAwareFunctions`). `prompt-injection-screen.sh verdict` hashes the file when it runs, so an edit made in that window would have passed, and been committed, with no reviewer having read it. That breaks the story's rule that a checklist edit is screened first. The script and `screen_functions.py` are unchanged.
- **Assumption:** when a run passed more than one version of the checklist, `screened_checklist` is the digest of the file on disk if the screen passed it, else one of the passed digests; reversible, since every one of them passed the screen and an unscreened edit matches none.
- **Assumption:** the undecodable-state message is one constant, `single_row.py` → `BAD_ROW_STATE`, used by both rows; reversible, a text only.
- **Assumption:** the rows narrate through the request's own `narrate`, so whoever builds a request with a `terminal` gives it `TerminalDrive.narrate` behind its narrator, as Task 3's note states; reversible, since only Task 9 builds a drive.
