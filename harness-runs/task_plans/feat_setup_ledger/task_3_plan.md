### Task 3 — Add the `write_ledger` and `commit_ledger` setup functions

**Goal:** Give the setup graph's function table the two ledger nodes' functions: `write_ledger` creates the ledger through Task 1's module, and `commit_ledger` commits it. Each is one effect, checked before it acts and safe to run again (`.claude/context/devscene-flow-host.md` → `## Errors`, the function-node contract). They are two nodes because the commit can be checked on its own.

**Depends on:** Task 1, which provides `host/ledger_creation.py` → `create_ledger(repo_root, state_dir, branch, engine, *, phases, remote_skipped, digest) -> bool`: `True` written, `False` already present and untouched. It raises `RecordError` for an unresolvable phase.

**Where this layer stops.**
- **Task 4** adds the graph nodes. The outcomes this task declares are the ones the graph routes: `write_ledger` → `written` / `present`, and `commit_ledger` → `committed` / `landed_wrong`.
- **Task 5** threads `graph_files` and `remote_skipped` from the drive into `SetupFunctions`. Until then `setup_run.py` constructs `SetupFunctions` without them. That is safe because no shipped node calls `write_ledger` before Task 4, and an empty `graph_files` is refused rather than hashed.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/tests/test_setup_functions.py`
- `devscene-flow-host/tests/core_agreement.py`

**Work:**

- [ ] `setup_functions.py` — constants and constructor:
  - Add `WRITE_LEDGER: Final = "write_ledger"`, `COMMIT_LEDGER: Final = "commit_ledger"` and `WRITTEN_OUTCOME: Final = "written"`. Add the rows `WRITE_LEDGER: WRITTEN_OUTCOME` and `COMMIT_LEDGER: COMMITTED_OUTCOME` (from `host/planning_functions.py`) to `SETUP_FUNCTIONS`, beside `CHECK_TASK_PROMPT` and `**SCREEN_FUNCTIONS`.
  - `SetupFunctions.__init__` gains `graph_files: Sequence[tuple[str, Path]] = ()` and `remote_skipped: Sequence[str] = ()`, both keyword-only.
- [ ] `setup_functions.py` — `write_ledger`:
  - When `records/ledger.py` → `ledger_path(...)` exists it answers `Completed(PRESENT_OUTCOME)`, reading nothing else and computing no digest.
  - Otherwise an empty `graph_files` is a `RecordError` worded `no graph files to hash for the ledger's graph-hash line`.
  - Otherwise it calls `create_ledger(repo_root, state_dir, branch, engine, phases=read_config(repo_root).phases, remote_skipped=..., digest=read_graph_hash(graph_files))` and answers `Completed(WRITTEN_OUTCOME)`. The configuration is the worktree's, as the engine session reads it.
- [ ] `setup_functions.py` — `commit_ledger` and errors:
  - `commit_ledger` is one `commit_artifact(commit_wrapper_path(main_repo), repo_root, "ledger", push=False)` call, the wrapper argv `--artifact ledger` with no `--push`, with subject `chore: Add flow-progress ledger for <branch>`. Its one effect is the commit. A commit and its push stay two nodes (the task prompt's `## Decided` → **Function nodes**), so the push is left to the planning row's existing drive-start publish (`[plan-drive] publish: pushed`). The precedent is `host/screen_functions.py` → `_commit_screened`, which also passes `push=False`. A non-`None` `landed_wrong_reason(result, flip=None)` answers `Completed(LANDED_WRONG_OUTCOME, reason)`. Anything else answers `Completed(COMMITTED_OUTCOME)`, including exit 3 (nothing to commit), which is what makes a re-run safe.
  - Around both new functions, `CommitRefLockError` is `Failed("infra", …)` and is caught first. Any other `CommitPointError`, and a `RecordError`, is `Failed("agent", …)`, as `host/screen_functions.py` → `ScreenFunctions.run` maps them.
  - Update the docstring's *"The rule:"* for both functions. Its *"Deliberately not covered"* names Task 4's routing, the drive's plumbing, and the ledger commit's push. That push is the planning row's drive-start publish, not this node's. A drive whose setup row parks leaves the commit local until a later drive's publish.
- [ ] `test_setup_functions.py` — cases with records planted under `tmp_path` and the existing planted commit-wrapper pattern of this suite or `tests/test_screen_functions.py`:
  - `write_ledger` on an absent ledger writes it and answers `written`. Assert the `- graph-hash:` value equals `read_graph_hash` over the same planted graph files, as the suite's other digests are taken (`tests/drive_scripts.py` → `run_digest`).
  - `write_ledger` with a ledger present answers `present`, file byte-identical.
  - With no `graph_files` it is `Failed("agent")` carrying the exact message.
  - `remote_skipped=("qa",)` with `qa` on seeds `E` only.
  - `commit_ledger` passes the wrapper exactly `--repo <root> --artifact ledger`, with no `--push`, and maps exit 3 to `committed` and exit 4 to `Failed("infra")`.
- [ ] `core_agreement.py` — add `COMMIT_LEDGER: LANDED_WRONG_OUTCOME` to `_OWED_PARK`, so check 14 holds the graph's `commit_ledger` node to a `landed_wrong` park resuming at itself, and name it in the module docstring's check-14 paragraph.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_functions.py` passes.
- `core_agreement.py`'s `_OWED_PARK` names `COMMIT_LEDGER`, imported from `host/setup_functions.py` rather than retyped. Against the unchanged graph, check 14 owes nothing for it until Task 4 adds the node.
