### Task 1 — Add `host/ledger_creation.py`, the §1.3 task-ledger template and its creating write

**Goal:** Give the flow host one module that owns the task engine's ledger template, the `[-]` seeding rule and the single write that creates the ledger. The template is `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, **Task engine** fenced block. A test holds the module's copy byte-equal to that block, so the ledger the driver writes and the one the engine session writes cannot drift apart.

**Where this layer stops.** This module renders and writes; it commits nothing, reads no configuration and computes no digest. Its caller passes in the phases, the remote-skipped ids and the digest. That caller is **Task 3**'s `write_ledger` function in `host/setup_functions.py`, which reads `records/config.py` → `read_config(repo_root).phases` and computes `records/graph_hash.py` → `read_graph_hash(graph_files)`. Task 3 also owns the commit. **Task 6** reads `REMOTE_SKIPPABLE` from here to validate the driver's `--remote-skipped` value.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ledger_creation.py` (new)
- `devscene-flow-host/tests/test_ledger_creation.py` (new)

**Work:**

- [ ] `ledger_creation.py` — the constants, each `Final`, keyed by engine with a `task` row only, so the engine stays a parameter:
  - `LEDGER_TEMPLATES: Mapping[str, str]`: `task` → the §1.3 task-engine fenced block, every line verbatim. That includes its `<branch>` and `<true|false>` placeholders, its remote-skipped placeholder (`<phase ids this run's execution environment cannot run — today only `qa` — comma-separated, or `none`>`) and both parenthetical comments. Lines are joined by `\n` with one trailing `\n`.
  - `SEEDED_BY_PHASE`: `task` → `{"parity": ("A1.5g", "A1.5f"), "qa": ("P2", "E")}`.
  - `SEEDED_BY_REMOTE`: `task` → `{"qa": ("E",)}`. These are §1.3's *"Which switch reaches which entry"* items 1–3: never `P2` from the remote line.
  - `REMOTE_SKIPPABLE: Final = ("qa",)`.
- [ ] `ledger_creation.py` — `render_ledger(engine: str, branch: str, *, phases: Mapping[str, bool | None], remote_skipped: Sequence[str], digest: str) -> str`:
  - **Substitutions.** `<branch>` becomes `branch`. Each `<name>=<true|false>` becomes `<name>=true` or `<name>=false` for every `records/config.py` → `PHASES` name, matched by name rather than by position. The remote-skipped placeholder becomes `none` when `remote_skipped` is empty, else the ids joined by `,`.
  - **The graph-hash line.** Insert `records/ledger.py` → `GRAPH_HASH_PREFIX` + `digest` as the line directly after the `- remote-skipped:` line.
  - **Seeding.** Rewrite `- [ ] <id>.` to `- [-] <id>.` for every id that a `False` phase reaches through `SEEDED_BY_PHASE`, and every id that a `remote_skipped` id reaches through `SEEDED_BY_REMOTE`. `P0` stays `- [ ] P0.`.
  - **Failures.** A phase whose value is `None` (unresolvable, per `HarnessConfig`'s docstring) raises `RecordError` with a one-line message naming `phases.<name>` and saying the ledger records only `true` or `false`; a ledger never records a guess. A `remote_skipped` id outside `REMOTE_SKIPPABLE` is a `ValueError`. A seeded id the template has no `- [ ] <id>.` line for is a `ValueError`. An engine with no `LEDGER_TEMPLATES` row is a `LookupError`.
- [ ] `ledger_creation.py` — `create_ledger(repo_root: Path, state_dir: str, branch: str, engine: str, *, phases, remote_skipped, digest) -> bool`:
  - **Checked before it acts.** It returns `False` and writes nothing when `records/ledger.py` → `ledger_path(repo_root, state_dir, branch)` already exists. A resume never rewrites a ledger (`### 1.4 Creation`).
  - **The write.** Otherwise it creates the `flow_progress` directory if absent and writes `render_ledger(...)` atomically, the way `host/screen_record.py` → `_replace` does: `tempfile.mkstemp` in the same directory with prefix `.progress.`, mode `0o644`, `os.replace`, and the temporary file removed on any `BaseException`. It returns `True`.
  - **Docstring.** The module docstring states *"The rule:"*: what is copied from §1.3 and the seeding map. Under *"Deliberately not covered"* it lists the commit (Task 3's `commit_ledger`), the user-review and docs engines' rows, and the screen's `P0` mark (`host/screen_record.py`).
- [ ] `test_ledger_creation.py` — header *"The rule this file exists to enforce"* (`.claude/context/conventions.md` → `## The testing bar`); plain typed `test_*` functions; ledgers planted under `tmp_path`. Cases:
  - **The alignment check.** Read `plugin/instructions/autonomous_pause_and_ledger.md` read-only. Take the first ```` ```markdown ```` fence after the line starting `**Task engine**`, inside `### 1.3 Templates`, and assert its lines joined by `\n` plus `\n` equal `LEDGER_TEMPLATES["task"]`. This is the static check `harness-runs/lessons.md` → `## Agent prose` asks for when one rule is stated in two places. It reads one fixed file, so it is not a tree guard.
  - **A full render.** A local all-off config renders, with a hand-written expected text, `parity=false, qa=false, docs=false`, `remote-skipped: none`, the `- graph-hash: sha256:<64 hex>` line after it, and `[-]` on exactly `P2`, `A1.5g`, `A1.5f`, `E`.
  - **The two `qa` provenances.** A `qa=true` job with `("qa",)` seeds `E` only and leaves `P2` `[ ]`.
  - **Refusals.** A `None` phase raises `RecordError` with its exact message. An unknown remote id is a `ValueError`.
  - **`create_ledger`.** It writes and returns `True` on an absent ledger, mode `0o644`. It returns `False` and leaves an existing ledger byte-identical.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger_creation.py` passes.
- The expected render is a literal written from §1.3. One way to check it by eye: it matches the shape of the ledger this branch's setup session wrote, `harness-runs/flow_progress/feat_setup_ledger_progress.md`, minus `P0`'s mark and record line.
- The module docstring names every constant above and the two *"Deliberately not covered"* items. No other module under `host/` spells a §1.3 entry text.

**Deviations from plan:**

- The last Verification bullet's *"No other module under `host/` spells a §1.3 entry text"* does not hold: `grep -rln "Untrusted input screened\|Task plan converged\|QA passed (UI-test" devscene-flow-host/src/devscene_flow_host/host` lists `host/screen_record.py` beside `host/ledger_creation.py`. Its `SCREEN_ENTRIES` already spelled the `P0` and `R0` entry texts before this task, and it lies outside this task's targets, so it was left unchanged.
- The `None`-phase `RecordError` message names the file as well as the key, as `records/errors.py` → *"The rule:"* requires: `devscene.config.json: phases.<name> is unresolvable; the ledger records only true or false`.
