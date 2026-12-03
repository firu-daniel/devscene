### Task 5 — Read the graph hash, the ledger's entries and its recorded hash

**Goal:** Give the flow host's `records` layer the three plain reads the run driver needs:
- the digest of the engine's graph files;
- the ledger's recorded `- graph-hash:` value;
- every ledger entry with its mark, in file order.

Each read returns values and decides nothing about what they mean to the run.

**The contract this task produces.** Tasks 6, 7 and 9 consume it.

- **`records/graph_hash.py` (new) → `read_graph_hash(graphs: Sequence[tuple[str, Path]]) -> str`.** `graphs` is `(flow, path)` pairs in the phase table's order.
  - **The digest:** `"sha256:"` plus 64 lowercase hex characters.
  - **What is hashed:** for each pair in order, the bytes `flow` + `"\n"` + `canonical` + `"\n"`. `canonical` is `json.dumps(json.loads(text), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")`. So a graph that is only re-indented or re-ordered hashes the same.
  - **`RecordError`, one line each:** `the graph file '<path>' does not exist`, `<path>: not UTF-8 text`, and `<path>: not JSON (<json message>)`. Any other `OSError` propagates.
  - **Constants:** `GRAPH_HASH_ALGORITHM: Final = "sha256"`.
- **`records/ledger.py` → `GRAPH_HASH_PREFIX: Final = "- graph-hash: "`** and **`read_recorded_graph_hash(repo_root, state_dir, branch) -> str | None`.**
  - **Where it reads:** inside the `## Run mode` section, using exactly `read_run_mode_entries`' section rule: a trailing CR stripped, the section opened by a line equal to `_RUN_MODE_HEADING` and closed by the next `## ` line.
  - **The value:** the last line opening with `GRAPH_HASH_PREFIX`, its value with trailing whitespace removed. `None` when there is no such line.
  - **A malformed value** (not `sha256:` plus 64 lowercase hex) is `RecordError(f"{path}: the '- graph-hash:' line under '## Run mode' is not 'sha256:<64 hex>': '{value}'")`.
  - **A missing ledger** is the module's one `_missing` message, and **non-UTF-8 text** is the module's existing `RecordError(f"{path}: not UTF-8 text")`. It never returns `None` for an absent ledger.
- **`records/ledger.py` → `LedgerMark: TypeAlias = Literal["x", "-", " "]`, `LedgerEntry(id: str, mark: LedgerMark)`** (a frozen dataclass), **and `read_ledger_entries(repo_root, state_dir, branch) -> tuple[LedgerEntry, ...]`.**
  - **Which lines are entries:** every line, trailing CR stripped, matching `^- \[( |x|-)\] ([A-Za-z0-9.]+)\.\s`. That is the entry form `devscene-flow-host/tests/core_agreement.py` → `_LEDGER_ENTRY` reads, with any mark. So `A1.5g.` reads as id `A1.5g`, and an indented `  - screened:` line is not an entry.
  - **Order and duplicates:** entries come in order of first appearance. An id listed twice keeps its first position and takes its last line's mark, as `read_planning_marks` lets the last line win.
  - **Errors:** a missing ledger is `_missing`, and non-UTF-8 text is the module's existing `RecordError(f"{path}: not UTF-8 text")`.

**What this task does not do.** It does not write the ledger line or decide what a mismatch means; that is Task 7's `host/graph_change.py`. It does not decide which entry is next; that is Task 6's `host/phases.py` and Task 9's loop. It does not apply the legacy G-before-D rule, because no table row owns `D` or `G` yet. `read_ledger_entries`' docstring says so under *"Deliberately not covered"*.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/graph_hash.py` (new).
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`.
- `devscene-flow-host/tests/test_graph_hash.py` (new).
- `devscene-flow-host/tests/test_ledger.py`.

**Work:**

- [ ] `graph_hash.py`: write the reader above.
  - **Docstring:** *"The rule:"*, stating that it has no bash reader to read as: the record is new with this branch, which is why the docstring names no `fw_*` or `pd_*` function. *"Deliberately not covered"*: whether a file is a valid flow graph, which is GraphScene's `load_graph_file`, run by the command.
  - **Imports:** the standard library and `records.errors` only. `records` never imports `graphscene`.
- [ ] `ledger.py`: add `GRAPH_HASH_PREFIX`, `read_recorded_graph_hash`, `LedgerMark`, `LedgerEntry` and `read_ledger_entries`. Extend the module docstring's *"The rule:"* with both readers.
- [ ] `test_graph_hash.py`: open with *"The rule this file exists to enforce"*. Plant graph files under `tmp_path`. Cover:
  - two files differing only in indentation and key order give the same digest;
  - changing one value changes it;
  - swapping the pair order changes it;
  - the three `RecordError` messages, exact;
  - a hand-computed digest for a two-key graph. Write it as a literal in the test, computed once by hand with `hashlib` from the exact bytes, never from the function under test.
- [ ] `test_ledger.py`:
  - `read_recorded_graph_hash` on a ledger with the line, without it, with two lines (the last wins), with the line outside `## Run mode` (`None`), and malformed (exact message);
  - `read_recorded_graph_hash`'s other `RecordError` shapes, one case each asserting the exact text: an absent ledger raises the module's `_missing` message, and a ledger holding non-UTF-8 bytes raises `<path>: not UTF-8 text`;
  - `read_ledger_entries` on the task-engine template text, with `P0`–`P3` and `A`–`D` marks planted. The ids and marks come back in order, `A1.5g` reads as one id, and a `screened:` line is skipped;
  - `read_ledger_entries`' `RecordError` shapes, one case each asserting the exact text: an absent ledger raises the module's `_missing` message, and a ledger holding non-UTF-8 bytes raises `<path>: not UTF-8 text`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_graph_hash.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ledger.py` pass.
- `records/graph_hash.py` imports nothing from `graphscene` or from `host`.
