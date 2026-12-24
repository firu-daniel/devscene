### Task 7 — Skip an open interactive-test entry when a headless run starts

**Goal:** A run the driver starts never reaches an open `E` or `R4`: its setup row marks the entry skipped and records why, in the commit the setup row already makes.

**Background.** A ledger can have the entry open because a terminal session created it, or because the run copy has `phases.qa` on while the watcher passed no `--remote-skipped qa`. Every drive is a headless run, so the driver decides this without that flag. The setup graph runs on every launch, and its `write_ledger` node goes to `commit_ledger` on both of its outcomes, `written` and `present`; `commit_ledger` treats nothing-to-commit as success and parks when a commit fails. So this needs no new node, graph change or commit kind.

**What readers expect.** `records/ledger.py` → `read_recorded_run_mode` reads the last `- remote-skipped:` line under `## Run mode`, its value ending at the first `(`. `devscene-run-report` renders *"skipped — this run was launched headless …"* when the entry is `[-]`, that line names `qa`, and the `- phases:` line has `qa=true`. The UI-test plan entries `P2` and `RU` are not skipped.

**What this task does not do.** The same module gains the docs phase's helper here, called by Task 9. A ledger with another unowned open entry is Task 13's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ledger_skips.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/tests/test_ledger_skips.py` (new)
- `devscene-flow-host/tests/test_setup_functions.py`

**Work:**

- [ ] `ledger_skips.py` → `skip_interactive_tests(repo_root, state_dir, branch, engine) -> bool`: when the engine's entry (`ledger_creation.SEEDED_BY_REMOTE[engine]["qa"]`) is `[ ]`, rewrite it to `[-]` and make the `- remote-skipped:` value include `qa`: `none` becomes `qa`, another list gains `,qa`, one that has it is unchanged, and the line's trailing comment is kept. With no such line under `## Run mode`, add one there; with no such heading, change the mark alone. An entry already resolved, or absent, changes nothing and returns `False`.
- [ ] `ledger_skips.py` → `skip_docs_phase(repo_root, state_dir, branch, entry) -> bool`: rewrite the docs entry it is given from `[ ]` to `[-]`, and `docs=true` to `docs=false` on the last `- phases:` line under `## Run mode`. It returns whether it changed the file, so a second call is safe.
- [ ] Both write once through `records/atomic_file.py` → `replace_file`, keep every other byte, and raise the ledger readers' `RecordError` for a missing or non-UTF-8 ledger. The docstring states the rule, and that committing is the caller's.
- [ ] `setup_functions.py` → `write_ledger`: once the ledger exists, freshly written or found, call `skip_interactive_tests` for the engine, for `task` and `user_review` alike. The node's outcomes stay as they are. Update the docstring.
- [ ] Tests: each form of the `- remote-skipped:` line, a CRLF ledger, a resolved and an absent entry, and byte-identity of the rest, for both helpers; and in `test_setup_functions.py`, an existing task ledger, an active round's ledger and a freshly created one with the entry open, each skipped with an empty `remote_skipped`, and a second call that changes nothing.

**Verification:**

- `tests/test_ledger_skips.py` and `tests/test_setup_functions.py` pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- After `skip_interactive_tests`, `read_recorded_run_mode` returns `qa` in `remote_skipped` and `read_ledger_entries` returns the entry as `-`.
- A ledger whose entry is already `[-]` or `[x]` is byte-identical after `write_ledger`.

**Deviations from plan:**

- **Assumption:** `skip_docs_phase` leaves `docs=true` as it is when the entry it is given is already resolved or absent, as `skip_interactive_tests` does with its line; reversible, because Task 9 calls it only on an open entry.
- **Assumption:** a `- remote-skipped:` line with an empty value becomes `qa`, and an added line goes after the last `- phases:` line, or after the heading where there is none; reversible, because no ledger the harness writes has either shape.
