### Task 7 — A loop row with a review generator: `commit_review`, `flip_review_entry` and the absent-index rule

**Goal:** `host/entry_loop.py` learns the generating half of a review row. A `LoopRow` may carry a `ReviewGenerator` — the reviewer that writes the row's readiness index — and the function host gains the two functions its graph calls after that reviewer: `commit_review` on `FAIL` (the index committed with the generating entry's tick) and `flip_review_entry` on `PASS` (the generating entry ticked alone). A clean pass writes no index, so every reader of the row's index here treats an absent index as **no open entry** — but only once the generating entry is resolved.

**Depends on:**
- Task 4: `records/ledger.py` → `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES` (for the tests), `read_ledger_entries`, `RESOLVED_VALUES`.
- Task 5: `commit_points.commit_review_file(wrapper, worktree, *, plan: str, flip: str) -> CommitResult` (`--unit review_plan_file --plan <plan> --flip <flip>`, no push), and `flip_ledger_entry` accepting `A1.5g`, `A1.5f`, `A2g`, `A2f`.

**Story-wide constraints this task acts on.** One dispatch per node; the work and its tick land in one commit. A clean PASS resolves both entries with no artifact behind them: this task ticks `*g`; the existing `flip_row_entry` then ticks `*f`. The run stops only at a clean boundary, so the reviewer's dispatch is a boundary as `pick` is.

**Where this task stops.** The graph shape is Task 1's data and Task 11's generator; the node ids `commit_review`, `review_push` and `pass_flip` are graph-only. The reviewer's prompt and narration are Task 8's; where a drive enters is Task 9's; the exits are Task 10's; the two rows' values are Task 12's. This task declares the names those tasks import.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/tests/test_entry_loop.py`

**Work:**

- [ ] Declare `@dataclass(frozen=True) class ReviewGenerator` with `agent: str` (the reviewer, e.g. `architecture-reviewer`), `step: str` (the heartbeat's step, e.g. `arch-review`), `label: str` (how a park names the review, e.g. `the architecture review`), `review_entry: str` (the generating ledger entry, e.g. `A2g`) and `tokens: tuple[tuple[str, str], ...]` (each core `## Setup` path placeholder the reviewer's dispatch block names, without its angle brackets, paired with its `loop_path` template). `LoopRow` gains a last field `generator: ReviewGenerator | None = None`. Add `GENERATE_NODE: Final = "generate"`, `COMMIT_REVIEW: Final = "commit_review"`, `FLIP_REVIEW_ENTRY: Final = "flip_review_entry"`; `FUNCTIONS` gains `COMMIT_REVIEW: COMMITTED_OUTCOME` and `FLIP_REVIEW_ENTRY: COMMITTED_OUTCOME`.
- [ ] Add `def open_unit(row: LoopRow, *, repo_root: Path, state_dir: str, branch: str) -> ReadinessEntry | None`: when `row.generator` is set, the rendered index is not a file, and the ledger's mark for `generator.review_entry` (`read_ledger_entries`) is in `RESOLVED_VALUES`, `None`; otherwise `first_open_unit(read_readiness(<rendered index>))`, its `RecordError` unchanged. Use it everywhere this module reads the index today — `pick_entry`, `advance_layer` / `commit_entry`'s entry, `flip_row_entry`'s open-entry refusal and `UnitBoundary.seconds` — so a clean pass's `pick` answers `done` and `close` ticks `*f`.
- [ ] `commit_review`: `Failed("agent", "<COMMIT_REVIEW> at '<node>': row <row> has no review generator")` without a generator; `Failed("agent", "<COMMIT_REVIEW> at '<node>': the reviewer's FAIL wrote no <index>")` when the rendered index is not a file; else `commit_review_file(wrapper, repo_root, plan=<index>, flip=generator.review_entry)` mapped by `commit_outcome(landed_wrong_reason(result, flip=generator.review_entry))`. On `committed` it calls `on_committed(generator.label)` and narrates `<row>: <label> committed with <review_entry> ticked: <sha> <subject>`, `<sha>` `not reported` when absent.
- [ ] `flip_review_entry`: the same no-generator refusal; `Failed("agent", "<FLIP_REVIEW_ENTRY> at '<node>': the reviewer passed yet left <index> on disk")` when the index exists; else `flip_ledger_entry(…, generator.review_entry)` then the `ledger-flip` `commit_artifact` call with `--entry <review_entry>` and no push, mapped as `flip_row_entry`'s is. On `committed` it calls `on_committed(generator.label)` and narrates `<row>: ledger entry <review_entry> ticked: <sha> <subject>`. `UnitBoundary.seconds`: a pending set of exactly one `Dispatch` at `GENERATE_NODE` is a stopping point needing `DISPATCH_SECONDS + CALL_SECONDS`. Update the docstring's rule for all of the above in its existing style.
- [ ] `tests/test_entry_loop.py`, in the suite's style (its planted index, ledger, wrapper and `Call` helpers): a generator row with no index and `A2g` `[x]` — `pick` answers `done`, `flip_row_entry` ticks `A2f`; the same with `A2g` `[ ]` — `pick` is `Failed` with the readiness `RecordError`'s message; `commit_review` with the index present passes `--unit review_plan_file --plan <index> --flip A2g` and narrates its line; `commit_review` with no index and `flip_review_entry` with an index present are each `Failed` with the exact text; `flip_review_entry` ticks `A2g` and calls `on_committed("the architecture review")`; `UnitBoundary.seconds` on one `Dispatch` at `generate` is `DISPATCH_SECONDS + CALL_SECONDS`; every row-`A` case passes unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop.py` passes.
- A row whose `generator` is `None` behaves byte-for-byte as before: `open_unit` is `first_open_unit(read_readiness(…))` for it.
