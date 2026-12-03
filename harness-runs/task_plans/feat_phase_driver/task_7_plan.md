### Task 7 — Add the graph-change gate: record, compare, park and answer

**Goal:** At every drive start, compare the digest of the run's graph files with the one the ledger recorded. Then record it, accept an unchanged one, or park the run, so a run's graph and its ledger stay in step. A changed graph never silently drops a run's reviews or gates.

**Depends on:**
- **Task 2:** the commit kind `commit-on-branch.sh --artifact graph-hash`. It stages exactly `<stateDir>/flow_progress/<branch>_progress.md` under `chore: Record graph hash for <branch>`, takes no `--flip`, and exits `0` committed or `3` nothing to commit.
- **Task 5:**
  - `records/graph_hash.py` → `read_graph_hash(graphs: Sequence[tuple[str, Path]]) -> str`, returning `sha256:<64 hex>`;
  - `records/ledger.py` → `GRAPH_HASH_PREFIX` (`"- graph-hash: "`) and `read_recorded_graph_hash(repo_root, state_dir, branch) -> str | None`.

The ledger line's meaning is stated in `plugin/instructions/autonomous_pause_and_ledger.md` → **The `## Run mode` block** (Task 3): the driver alone writes it, and a ledger without it has not been driven.

**The contract this task produces.** Task 9 consumes it, and Task 8 reads the raiser constant.

- **Constants in `host/graph_change.py` (new):**
  - `GRAPH_CHANGE_RAISER: Final = "graph-hash"`, the park's `Raised by:` origin, so the park line reads `Raised by: graph-hash (script-driven planning)`, through `host/run_records.py` → `write_park`;
  - `GRAPH_HASH_ARTIFACT: Final = "graph-hash"`;
  - `CONTINUE_ANSWER: Final = "continue"` and `STOP_ANSWER: Final = "stop"`.
- **`GraphGate`**, a frozen dataclass: `kind: Literal["unchanged", "recorded", "accepted", "parked", "stop"]`, `digest: str`, `consumed: tuple[int, ...]`, `detail: str | None`.
- **`async def check_graphs(*, worktree: Path, state_dir: str, branch: str, graphs: Sequence[tuple[str, Path]], wrapper: Path, narrate: Callable[[str], None]) -> GraphGate`**, in this order:
  1. Compute `digest = read_graph_hash(graphs)`, and read `recorded`.
  2. **No line recorded:** write it, commit it, narrate `graph: recorded <digest>`, and return `recorded`.
  3. **Equal:** return `unchanged`. If an answered `graph-hash` park is still at the top level, for example after the person restored the old graph, return its index in `consumed`.
  4. **Different, with no answered `graph-hash` pair:** write one park and narrate `graph: changed from <recorded> to <digest>; parked`. Return `parked` with `consumed` `()`. The park's title is `The run's graphs changed since this run recorded them`. Its body:
     - quotes both digests and the graph files' repo-relative paths;
     - says nothing has run;
     - ends with one `## Q1` asking the person to answer `continue` (accept the new graphs, rebuild the walk from the ledger) or `stop` (end the run).
  5. **Different, answered:** take the latest answered pair whose `raised_by` up to its first space equals `GRAPH_CHANGE_RAISER`. The answer word is the first whitespace-delimited token of the answer text's first non-blank line, lower-cased, with one trailing `.` removed. The text is read through `records/clarifications.py` → `read_pair_text`.
     - **`continue`:** write the line, commit it, and discard the saved walk and the records the host keeps beside it, under both locks in the order `host/re_entry.py` → `start_walk` takes them:
       1. take `RefusalStore(worktree, state_dir, branch).lock()` (`host/refusals.py`);
       2. while holding it, clear each host-kept record through its own store: `RefusalStore.clear()`, `host/revision_findings.py` → `RevisionFindingsStore(worktree, state_dir, branch).clear()` and `host/printed_reads.py` → `PrintedReadsStore(worktree, state_dir, branch).clear()`. Each of these modules states that its writes and clears happen while the caller holds `RefusalStore`'s lock;
       3. then take the walk store's lock, `host/store.py` → `walk_store(worktree, state_dir, branch).lock()`, and remove `walk_state_path(worktree, state_dir, branch)` as one file with `missing_ok=True`, never recursively;
       4. release the walk store's lock, then `RefusalStore`'s.

       No record file is unlinked by path outside its store or outside these locks. Narrate `graph: changed; continuing on the new graphs, the saved walk discarded`. Return `accepted` with `consumed=(index,)`.
     - **`stop`:** return `stop` with `consumed=(index,)` and `detail = f"the run's graphs changed ({recorded} to {digest}) and the park was answered '{STOP_ANSWER}'"`. Nothing is written.
     - **Any other word:** write a new park whose body quotes the unrecognised answer and asks again. Return `parked` with `consumed=(index,)`.
- **Writing the line:** `write_graph_hash(repo_root, state_dir, branch, digest) -> None`.
  - It replaces the last `GRAPH_HASH_PREFIX` line inside `## Run mode`, or inserts `GRAPH_HASH_PREFIX + digest` after the block's last non-blank line, before the next `## ` heading.
  - It replaces the file atomically, through a temporary file in the same directory, `os.replace` and mode `0o644`, as `host/commit_points.py` → `_replace` does.
  - A ledger with no `## Run mode` heading is `RecordError` naming the ledger.
- **The commit:** `commit_points.commit_artifact(wrapper, worktree, GRAPH_HASH_ARTIFACT, push=False)`. The drive start's publish, or the engine session's next push, sends it.
  - A `landed_wrong_reason(result, flip=None)` that is not `None` raises `CommitPointError` with that reason. A `CommitPointError` from the wrapper propagates, and the command reports it as a fault.
  - A landed commit is never reverted.

**What this task does not do.** It decides nothing about phases or the walk's entry: Task 9 calls this gate before any row, and Task 8 keeps `graph-hash` pairs out of writer prompts. It writes no pause and acts on no exit. An unanswered `graph-hash` park is never re-raised by a drive: the watcher does not run the driver while a top-level question is unanswered. So this module does not look for one, and says so under *"Deliberately not covered"*.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/graph_change.py` (new).
- `devscene-flow-host/tests/test_graph_change.py` (new).

**Work:**

- [ ] `graph_change.py`: implement the gate, the line writer and the constants above in the `host` layer, importing `records`, `host.commit_points`, `host.run_records`, `host.store` (`walk_store`, `walk_state_path`), `host.refusals` (`RefusalStore`), `host.revision_findings` (`RevisionFindingsStore`) and `host.printed_reads` (`PrintedReadsStore`). The `continue` arm clears the host-kept records through those stores' own `clear()` under `RefusalStore.lock()`, then removes the walk-state file under the walk store's lock, exactly as the contract above orders it; it never unlinks a record file by its path function.
  - **Docstring:** *"The rule:"* with the five arms in order. *"Deliberately not covered"*: the unanswered park above, and the run-mode skips. Every graph of the table is hashed, whichever the run mode skips.
- [ ] Park texts: module-level `Final` constants for the title and both bodies. Every body ends in exactly one `## Q1 — …` section, so `write_park` adds no second one.
- [ ] `test_graph_change.py`: open with *"The rule this file exists to enforce"*. Plant a ledger carrying the task-engine `## Run mode` block, and graph files, under `tmp_path`. Use a planted fake commit wrapper: a bash script under `tmp_path` that records its argv and prints a return block. Drive with `asyncio.run(…)`. Cover each arm:
  - no line, then the line inserted as the block's last line and the wrapper called with `--artifact graph-hash` and no `--push`;
  - equal;
  - different with no answer, then a `question_<n>.md` whose `Raised by:` line is `Raised by: graph-hash (script-driven planning)` and no commit;
  - `continue`, with a saved walk, a refusals file and a revision-findings file planted at their path functions' paths: the line rewritten, the saved walk file gone, no refusals file and no revision-findings file left, and `consumed` the index;
  - `Stop.`, then `stop` and the exact `detail`;
  - `maybe`, then a new park and `consumed` the old index;
  - a wrapper exiting `2`, then `CommitPointError`.

  Every expected text is a literal written from the contract above.
- [ ] `write_graph_hash` cases in the same file: replace in place, insert before the next `## `, and a ledger with no `## Run mode` (exact `RecordError`).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_graph_change.py` passes.
- The `stop` arm writes nothing and the `parked` arms commit nothing. Assert both on the planted tree's bytes.
